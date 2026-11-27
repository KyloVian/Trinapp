"""Storage layer of the Folder page: folders and file contents.

Purpose: stores and retrieves the real files. The page only talks to the Storage
interface, so files can be on the local disk (development) or in any S3-compatible
bucket (Supabase in production). The choice is a setting (see config.py), not a
code change. Who uploaded which file is kept in the database (db.py), not here.

How it works:
- Paths are lists of folder names, for example ["Semester 3", "Maths"].
- LocalStorage uses a folder on disk and refuses paths that leave its root.
- S3Storage uses a bucket through boto3. S3 has no real folders, so creating a
  folder writes an empty hidden .keep file in it. Hidden names are ignored by the app.
- get_storage() picks the backend from TRINAPP_STORAGE and caches it.

Functions used by other modules:
- get_storage(): returns the configured backend.
- list_dirs(path), mkdir(path, name), save(path, name, data), read(path, name),
  delete_file(path, name).
- delete_folder(path): refuses if any file is inside, and refuses the root folder.
- download_url(path, name): temporary link (1 hour) on S3, None on local storage.
- clean_name(name): keeps a plain name only (no path parts, no hidden or relative names).
"""

import shutil
from pathlib import Path
from urllib.parse import quote

import streamlit as st
from config import cfg

ROOT_NAME = "Folder"  # name of the root folder, also shown in the breadcrumb
PLACEHOLDER = ".keep"  # keeps an empty folder alive in S3 (which has no real folders)


def clean_name(name):
    """Keep a plain name only: no path parts, no hidden or relative names."""
    name = Path(name).name.strip()
    return "" if name in ("", ".", "..") or name.startswith(".") else name


# --------------------------------------------------------------------------
# Interface
# --------------------------------------------------------------------------


class Storage:
    """Paths are lists of folder names, e.g. ["Lagrange (2025-2029)", "Semester 3", "Maths"].

    A backend only implements the primitives below (keys use "/" as separator).
    """

    def _list_dirs(self, prefix):
        raise NotImplementedError

    def _read(self, key):
        """Bytes of a file, or None if it does not exist."""
        raise NotImplementedError

    def _write(self, key, data):
        raise NotImplementedError

    def _delete(self, key):
        raise NotImplementedError

    def _mkdir(self, prefix):
        raise NotImplementedError

    def _has_files(self, prefix):
        """True if there is a (non-hidden) file anywhere below this folder."""
        raise NotImplementedError

    def _rmdir(self, prefix):
        """Remove a folder with everything left in it."""
        raise NotImplementedError

    def download_url(self, path, name):
        """Direct download link if the backend has one, else None."""
        return None

    # -- what the page uses ------------------------------------------------

    @staticmethod
    def _key(path, name=""):
        return "/".join([*path, name] if name else path)

    def list_dirs(self, path):
        return sorted(d for d in self._list_dirs(self._key(path)) if not d.startswith("."))

    def mkdir(self, path, name):
        self._mkdir(self._key([*path, name]))

    def delete_folder(self, path):
        """Delete an empty folder (sub-folders included). Refuses if any file is inside."""
        if not path:
            raise ValueError("Cannot delete the root folder.")
        key = self._key(path)
        if self._has_files(key):
            raise ValueError("The folder is not empty.")
        self._rmdir(key)

    def save(self, path, name, data):
        self._write(self._key(path, name), data)

    def read(self, path, name):
        return self._read(self._key(path, name))

    def delete_file(self, path, name):
        self._delete(self._key(path, name))


# --------------------------------------------------------------------------
# Local disk
# --------------------------------------------------------------------------


class LocalStorage(Storage):
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, key):
        p = (self.root / key).resolve()
        if p != self.root and self.root not in p.parents:
            raise ValueError("Invalid path")
        return p

    def _list_dirs(self, prefix):
        p = self._path(prefix)
        return [e.name for e in p.iterdir() if e.is_dir()] if p.is_dir() else []

    def _read(self, key):
        p = self._path(key)
        return p.read_bytes() if p.is_file() else None

    def _write(self, key, data):
        p = self._path(key)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    def _delete(self, key):
        self._path(key).unlink(missing_ok=True)

    def _mkdir(self, prefix):
        self._path(prefix).mkdir(parents=True, exist_ok=True)

    def _has_files(self, prefix):
        p = self._path(prefix)
        return p.is_dir() and any(
            e.is_file() and not e.name.startswith(".") for e in p.rglob("*")
        )

    def _rmdir(self, prefix):
        p = self._path(prefix)
        if p == self.root:
            raise ValueError("Cannot delete the root folder.")
        if p.is_dir():
            shutil.rmtree(p)


# --------------------------------------------------------------------------
# S3-compatible bucket
# --------------------------------------------------------------------------


class S3Storage(Storage):
    def __init__(self, bucket, endpoint_url=None, access_key=None, secret_key=None, region=None):
        import boto3  # only needed for this backend
        from botocore.config import Config
        from botocore.exceptions import ClientError

        self._client_error = ClientError
        self.bucket = bucket
        self.s3 = boto3.client(
            "s3",
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region,
            config=Config(signature_version="s3v4"),
        )

    def _pages(self, prefix, delimiter=None):
        kwargs = {"Bucket": self.bucket, "Prefix": f"{prefix}/" if prefix else ""}
        if delimiter:
            kwargs["Delimiter"] = delimiter
        return self.s3.get_paginator("list_objects_v2").paginate(**kwargs)

    def _list_dirs(self, prefix):
        cut = len(prefix) + 1 if prefix else 0
        return [
            cp["Prefix"][cut:].rstrip("/")
            for page in self._pages(prefix, "/")
            for cp in page.get("CommonPrefixes", [])
        ]

    def _read(self, key):
        try:
            return self.s3.get_object(Bucket=self.bucket, Key=key)["Body"].read()
        except self._client_error as e:
            if e.response["Error"]["Code"] in ("NoSuchKey", "404"):
                return None
            raise

    def _write(self, key, data):
        self.s3.put_object(Bucket=self.bucket, Key=key, Body=data)

    def _delete(self, key):
        self.s3.delete_object(Bucket=self.bucket, Key=key)

    def _mkdir(self, prefix):
        self._write(f"{prefix}/{PLACEHOLDER}", b"")

    def _has_files(self, prefix):
        return any(
            not obj["Key"].rsplit("/", 1)[-1].startswith(".")
            for page in self._pages(prefix)
            for obj in page.get("Contents", [])
        )

    def _rmdir(self, prefix):
        if not prefix:
            raise ValueError("Cannot delete the root folder.")
        for page in self._pages(prefix):  # at most 1000 keys per page, the limit of delete_objects
            keys = [{"Key": obj["Key"]} for obj in page.get("Contents", [])]
            if keys:
                self.s3.delete_objects(Bucket=self.bucket, Delete={"Objects": keys})

    def download_url(self, path, name):
        """Temporary link (1 h) that downloads the file under its real name."""
        return self.s3.generate_presigned_url(
            "get_object",
            Params={
                "Bucket": self.bucket,
                "Key": self._key(path, name),
                "ResponseContentDisposition": f"attachment; filename*=UTF-8''{quote(name)}",
            },
            ExpiresIn=3600,
        )


# --------------------------------------------------------------------------
# Choose the backend from the settings
# --------------------------------------------------------------------------


@st.cache_resource
def get_storage():
    if str(cfg("TRINAPP_STORAGE", "local")).lower() == "s3":
        return S3Storage(
            bucket=cfg("S3_BUCKET"),
            endpoint_url=cfg("S3_ENDPOINT_URL"),
            access_key=cfg("S3_ACCESS_KEY"),
            secret_key=cfg("S3_SECRET_KEY"),
            region=cfg("S3_REGION"),
        )
    return LocalStorage(cfg("TRINAPP_FOLDER_DIR") or Path(__file__).resolve().parent / ROOT_NAME)
