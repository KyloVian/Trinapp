"""Integration tests for db.py with a temporary SQLite database.

They need SQLAlchemy (installed with requirements.txt) and are skipped without it.
"""

import importlib.util
import os
import tempfile
import unittest
from unittest import mock

import support  # noqa: F401

HAS_SQLALCHEMY = importlib.util.find_spec("sqlalchemy") is not None


@unittest.skipUnless(HAS_SQLALCHEMY, "needs SQLAlchemy: python -m pip install -r requirements.txt")
class DatabaseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import db

        cls.db = db
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.env = mock.patch.dict(os.environ, {"DATABASE_URL": f"sqlite:///{cls.tmp.name}/test.db"})
        cls.env.start()
        getattr(db.get_engine, "clear", lambda: None)()
        cls.alice = db.create_user("alice@example.com", "alice", "password-1")
        cls.bob = db.create_user("bob@example.com", "bob", "password-2")

    @classmethod
    def tearDownClass(cls):
        cls.db.get_engine().dispose()  # release the SQLite file (Windows keeps it locked otherwise)
        getattr(cls.db.get_engine, "clear", lambda: None)()
        cls.env.stop()
        cls.tmp.cleanup()

    def test_e_mail_and_username_are_unique(self):
        for email, username in (("alice@example.com", "other"), ("other@example.com", "alice")):
            with self.assertRaisesRegex(ValueError, "This e-mail or username is already taken."):
                self.db.create_user(email, username, "password-3")

    def test_login(self):
        user = self.db.check_login(" Alice@Example.com ", "password-1")
        self.assertEqual(user, {"id": self.alice["id"], "email": "alice@example.com", "username": "alice"})
        self.assertIsNone(self.db.check_login("alice@example.com", "password-2"))
        self.assertIsNone(self.db.check_login("nobody@example.com", "password-1"))

    def test_only_the_uploader_can_delete_a_file(self):
        folder = "Euler (1998-2002)/Semester 1"
        self.db.add_file(folder, "a.pdf", 10, self.alice["id"])
        self.assertTrue(self.db.file_exists(folder, "a.pdf"))
        with self.assertRaisesRegex(ValueError, "A file with this name already exists here."):
            self.db.add_file(folder, "a.pdf", 12, self.bob["id"])
        listed = self.db.list_files(folder)
        self.assertEqual([(f["name"], f["uploader"]) for f in listed], [("a.pdf", "alice")])
        self.assertIsNotNone(listed[0]["created_at"].tzinfo)
        self.assertFalse(self.db.delete_file(folder, "a.pdf", self.bob["id"]))
        self.assertTrue(self.db.file_exists(folder, "a.pdf"))
        self.assertTrue(self.db.delete_file(folder, "a.pdf", self.alice["id"]))
        self.assertFalse(self.db.file_exists(folder, "a.pdf"))

    def test_count_files_under_includes_sub_folders_only(self):
        for folder, name in (("Euler/Semester 2", "a.pdf"), ("Euler/Semester 2/Maths", "b.pdf"),
                             ("Euler/Semester 20", "c.pdf")):
            self.db.add_file(folder, name, 1, self.alice["id"])
        self.assertEqual(self.db.count_files_under("Euler/Semester 2"), 2)

    def test_user_data_is_saved_per_user(self):
        self.db.set_user_data(self.alice["id"], "grades", [{"course": "Physik", "grade": 14.0}])
        self.db.set_user_data(self.alice["id"], "grades", [{"course": "Physik", "grade": 15.0}])
        self.assertEqual(self.db.get_user_data(self.alice["id"], "grades"), [{"course": "Physik", "grade": 15.0}])
        self.assertIsNone(self.db.get_user_data(self.bob["id"], "grades"))
        self.assertEqual(self.db.get_user_data(self.bob["id"], "grades", []), [])


if __name__ == "__main__":
    unittest.main()
