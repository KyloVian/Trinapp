"""Unit tests for user_state.py (save session data per account) and auth.py (login form).

Both modules import db, which needs a database. Here they are imported with a fake db
module that keeps everything in a dict, so the tests check their own logic only.
"""

import types
import unittest
from datetime import date, datetime

import support  # noqa: F401
from support import RerunCalled, StopCalled, fake_streamlit, fresh_import


def make_fake_db(users=None):
    db = types.ModuleType("db")
    db.saved = {}            # (user_id, key) -> value
    db.writes = []           # every set_user_data call
    db.users = dict(users or {})

    def get_user_data(user_id, key, default=None):
        return db.saved.get((user_id, key), default)

    def set_user_data(user_id, key, value):
        db.writes.append((user_id, key))
        db.saved[(user_id, key)] = value

    def check_login(email, password):
        user = db.users.get(email.strip().lower())
        return {k: v for k, v in user.items() if k != "password"} if user and user["password"] == password else None

    def create_user(email, username, password):
        if len(password) < 8:
            raise ValueError("Password must have at least 8 characters.")
        return {"id": 99, "email": email, "username": username}

    db.get_user_data, db.set_user_data = get_user_data, set_user_data
    db.check_login, db.create_user = check_login, create_user
    return db


USER = {"id": 7, "username": "lucas", "email": "lucas@example.com"}


class EncodingTest(unittest.TestCase):
    def setUp(self):
        self.us = fresh_import("user_state", db=make_fake_db())

    def test_dates_survive_a_round_trip_through_json(self):
        value = {"semester_start": date(2026, 9, 1), "when": datetime(2026, 12, 2, 8, 15),
                 "list": [date(2026, 1, 31), 3, "x"]}
        dumped = self.us._dump(value)
        import json
        self.assertEqual(self.us._decode(json.loads(dumped)), value)

    def test_dump_is_stable(self):
        self.assertEqual(self.us._dump({"b": 1, "a": 2}), self.us._dump({"a": 2, "b": 1}))


class RestoreSyncTest(unittest.TestCase):
    def setUp(self):
        self.db = make_fake_db()
        self.us = fresh_import("user_state", db=self.db)

    def test_restore_loads_saved_keys_once_per_login(self):
        self.db.saved[(7, "settings")] = {"semester_start": {"__date__": "2026-09-01"}}
        with fake_streamlit(self.us) as st:
            self.us.restore(USER)
            self.assertEqual(st.session_state["settings"], {"semester_start": date(2026, 9, 1)})
            st.session_state["settings"] = {"changed": True}
            self.us.restore(USER)  # second call in the same login: nothing reloaded
            self.assertEqual(st.session_state["settings"], {"changed": True})

    def test_sync_saves_only_changed_keys(self):
        with fake_streamlit(self.us) as st:
            self.us.restore(USER)
            st.session_state["grades"] = [{"course": "Physik", "grade": 14.0, "weight": 1.0, "semester": 1}]
            self.us.sync(USER)
            self.us.sync(USER)  # nothing changed since the last run
            st.session_state["demo"] = True  # not a persisted key
            self.us.sync(USER)
        self.assertEqual(self.db.writes, [(7, "grades")])

    def test_failed_save_is_retried_on_the_next_run(self):
        calls = []

        def failing_then_ok(user_id, key, value):
            calls.append(key)
            if len(calls) == 1:
                raise ConnectionError("database down")
            self.db.saved[(user_id, key)] = value

        self.db.set_user_data = failing_then_ok
        with fake_streamlit(self.us) as st:
            st.session_state["events"] = []
            with self.assertLogs("user_state", level="ERROR"):
                self.us.sync(USER)  # fails, shows a toast, does not crash the page
            self.assertEqual(st.texts("toast"), ["Your changes could not be saved."])
            self.us.sync(USER)  # retried
        self.assertEqual(calls, ["events", "events"])
        self.assertEqual(self.db.saved[(7, "events")], [])


class LoginTest(unittest.TestCase):
    def setUp(self):
        self.db = make_fake_db({"lucas@example.com": {**USER, "password": "correct-horse"}})
        self.auth = fresh_import("auth", db=self.db)

    def test_logged_in_user_is_returned(self):
        with fake_streamlit(self.auth, session={"user": USER}) as st:
            self.assertEqual(self.auth.require_login(), USER)
        self.assertEqual(st.texts("caption"), ["Logged in as lucas"])

    def test_log_out_clears_the_session(self):
        with fake_streamlit(self.auth, session={"user": USER, "grades": [1]}, clicked={"Log out"}) as st:
            with self.assertRaises(RerunCalled):
                self.auth.require_login()
        self.assertEqual(st.session_state, {})

    def test_wrong_password_is_refused(self):
        inputs = {"E-mail": "Lucas@Example.com ", "Password": "wrong"}
        with fake_streamlit(self.auth, inputs=inputs, clicked={"login:Log in"}) as st:
            with self.assertRaises(StopCalled):
                self.auth.require_login()
        self.assertEqual(st.texts("error"), ["Wrong e-mail or password."])
        self.assertNotIn("user", st.session_state)

    def test_right_password_logs_in(self):
        inputs = {"E-mail": "Lucas@Example.com ", "Password": "correct-horse"}
        with fake_streamlit(self.auth, inputs=inputs, clicked={"login:Log in"}) as st:
            with self.assertRaises(RerunCalled):
                self.auth.require_login()
        self.assertEqual(st.session_state["user"], USER)

    def test_sign_up_error_is_shown(self):
        inputs = {"Username": "new", "su_email": "new@example.com", "su_pw": "short"}
        with fake_streamlit(self.auth, inputs=inputs, clicked={"signup:Create account"}) as st:
            with self.assertRaises(StopCalled):
                self.auth.require_login()
        self.assertEqual(st.texts("error"), ["Password must have at least 8 characters."])

    def test_page_stops_until_someone_logs_in(self):
        with fake_streamlit(self.auth) as st:
            with self.assertRaises(StopCalled):
                self.auth.require_login()
        self.assertEqual(st.called("tabs")[0][0][0], ["Log in", "Sign up"])


if __name__ == "__main__":
    unittest.main()
