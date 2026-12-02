"""Unit tests for storage.py: the Storage interface, LocalStorage and S3Storage.

S3Storage is tested with a fake S3 client (no network, no account): the fake keeps the
objects in a dict and answers like boto3 does for the calls storage.py makes.
"""

import io
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

import support  # noqa: F401

import storage


class CleanNameTest(unittest.TestCase):
    def test_plain_names_are_kept(self):
        self.assertEqual(storage.clean_name("notes.pdf"), "notes.pdf")
        self.assertEqual(storage.clean_name("  report.docx "), "report.docx")

    def test_path_parts_are_removed(self):
        self.assertEqual(storage.clean_name("../../secret.txt"), "secret.txt")
        self.assertEqual(storage.clean_name("folder/sub/file.txt"), "file.txt")

    def test_hidden_and_relative_names_are_refused(self):
        for name in (".env", ".keep", "..", ".", "", "   "):
            self.assertEqual(storage.clean_name(name), "", repr(name))

    def test_key_joins_folders(self):
        self.assertEqual(storage.Storage._key(["Euler (1998-2002)", "Semester 3"], "a.pdf"),
                         "Euler (1998-2002)/Semester 3/a.pdf")
        self.assertEqual(storage.Storage._key(["A", "B"]), "A/B")


class LocalStorageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = storage.LocalStorage(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_save_and_read(self):
        self.store.save(["Euler", "Semester 1"], "a.txt", b"hello")
        self.assertEqual(self.store.read(["Euler", "Semester 1"], "a.txt"), b"hello")
        self.assertIsNone(self.store.read(["Euler", "Semester 1"], "missing.txt"))

    def test_folders_are_sorted_and_hidden_ones_left_out(self):
        for name in ("Maths", "Algo", ".git"):
            self.store.mkdir(["Euler"], name)
        self.assertEqual(self.store.list_dirs(["Euler"]), ["Algo", "Maths"])
        self.assertEqual(self.store.list_dirs(["Nowhere"]), [])

    def test_delete_file(self):
        self.store.save(["Euler"], "a.txt", b"x")
        self.store.delete_file(["Euler"], "a.txt")
        self.assertIsNone(self.store.read(["Euler"], "a.txt"))
        self.store.delete_file(["Euler"], "a.txt")  # deleting twice is not an error

    def test_folder_with_files_cannot_be_deleted(self):
        self.store.save(["Euler", "Maths", "Week 1"], "a.txt", b"x")
        with self.assertRaisesRegex(ValueError, "The folder is not empty."):
            self.store.delete_folder(["Euler", "Maths"])

    def test_empty_folder_tree_is_deleted(self):
        self.store.mkdir(["Euler", "Maths"], "Week 1")
        Path(self.tmp.name, "Euler", "Maths", ".DS_Store").write_bytes(b"")  # hidden files do not count
        self.store.delete_folder(["Euler", "Maths"])
        self.assertEqual(self.store.list_dirs(["Euler"]), [])

    def test_root_cannot_be_deleted(self):
        with self.assertRaisesRegex(ValueError, "Cannot delete the root folder."):
            self.store.delete_folder([])

    def test_paths_cannot_leave_the_root(self):
        with self.assertRaisesRegex(ValueError, "Invalid path"):
            self.store.save(["..", ".."], "x.txt", b"x")
        with self.assertRaisesRegex(ValueError, "Invalid path"):
            self.store.read(["..", "etc"], "passwd")

    def test_no_download_link_on_local_disk(self):
        self.assertIsNone(self.store.download_url(["Euler"], "a.txt"))


class GetStorageTest(unittest.TestCase):
    def tearDown(self):
        getattr(storage.get_storage, "clear", lambda: None)()

    def test_local_storage_by_default(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(storage, "cfg", side_effect=lambda name, default=None: {
                "TRINAPP_FOLDER_DIR": folder}.get(name, default)):
            getattr(storage.get_storage, "clear", lambda: None)()
            backend = storage.get_storage()
            self.assertIsInstance(backend, storage.LocalStorage)
            self.assertEqual(backend.root, Path(folder).resolve())


# ---------------------------------------------------------------------------- fake S3

class FakeClientError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.response = {"Error": {"Code": code}}


class FakeS3Client:
    def __init__(self):
        self.objects = {}

    def get_paginator(self, operation):
        assert operation == "list_objects_v2"
        client = self

        class Paginator:
            def paginate(self, Bucket, Prefix="", Delimiter=None):
                keys = sorted(k for k in client.objects if k.startswith(Prefix))
                page = {"Contents": [{"Key": k} for k in keys]}
                if Delimiter:
                    subfolders = sorted({Prefix + k[len(Prefix):].split(Delimiter)[0] + Delimiter
                                         for k in keys if Delimiter in k[len(Prefix):]})
                    page["CommonPrefixes"] = [{"Prefix": p} for p in subfolders]
                yield page

        return Paginator()

    def get_object(self, Bucket, Key):
        if Key not in self.objects:
            raise FakeClientError("NoSuchKey")
        return {"Body": io.BytesIO(self.objects[Key])}

    def put_object(self, Bucket, Key, Body):
        self.objects[Key] = Body

    def delete_object(self, Bucket, Key):
        self.objects.pop(Key, None)

    def delete_objects(self, Bucket, Delete):
        for item in Delete["Objects"]:
            self.objects.pop(item["Key"], None)

    def generate_presigned_url(self, operation, Params, ExpiresIn):
        return f"https://bucket.example/{Params['Key']}?expires={ExpiresIn}&cd={Params['ResponseContentDisposition']}"


def fake_boto_modules(client):
    boto3 = types.ModuleType("boto3")
    boto3.client = lambda *args, **kwargs: client
    botocore = types.ModuleType("botocore")
    botocore_config = types.ModuleType("botocore.config")
    botocore_config.Config = lambda **kwargs: kwargs
    botocore_exceptions = types.ModuleType("botocore.exceptions")
    botocore_exceptions.ClientError = FakeClientError
    return {"boto3": boto3, "botocore": botocore, "botocore.config": botocore_config,
            "botocore.exceptions": botocore_exceptions}


class S3StorageTest(unittest.TestCase):
    def setUp(self):
        self.client = FakeS3Client()
        with mock.patch.dict(sys.modules, fake_boto_modules(self.client)):
            self.store = storage.S3Storage("trinapp-files", endpoint_url="https://s3.example", region="eu-west-3")

    def test_folders_exist_through_a_hidden_placeholder(self):
        self.store.mkdir(["Euler"], "Maths")
        self.assertIn("Euler/Maths/.keep", self.client.objects)
        self.assertEqual(self.store.list_dirs(["Euler"]), ["Maths"])

    def test_save_read_and_missing_file(self):
        self.store.save(["Euler", "Maths"], "a.pdf", b"%PDF")
        self.assertEqual(self.store.read(["Euler", "Maths"], "a.pdf"), b"%PDF")
        self.assertIsNone(self.store.read(["Euler", "Maths"], "missing.pdf"))

    def test_folder_with_only_placeholders_can_be_deleted(self):
        self.store.mkdir(["Euler", "Maths"], "Week 1")
        self.store.delete_folder(["Euler", "Maths"])
        self.assertEqual(self.client.objects, {})

    def test_folder_with_a_file_cannot_be_deleted(self):
        self.store.save(["Euler", "Maths"], "a.pdf", b"%PDF")
        with self.assertRaisesRegex(ValueError, "The folder is not empty."):
            self.store.delete_folder(["Euler", "Maths"])

    def test_download_link_is_temporary_and_keeps_the_name(self):
        url = self.store.download_url(["Euler"], "Übung 1.pdf")
        self.assertIn("expires=3600", url)
        self.assertIn("filename*=UTF-8''%C3%9Cbung%201.pdf", url)

    def test_other_s3_errors_are_raised(self):
        with mock.patch.object(self.client, "get_object", side_effect=FakeClientError("AccessDenied")):
            with self.assertRaises(FakeClientError):
                self.store.read(["Euler"], "a.pdf")


if __name__ == "__main__":
    unittest.main()
