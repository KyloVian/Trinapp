"""Unit tests for utils.py (page setup and menu) and config.py (settings)."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import support  # noqa: F401
from support import fake_streamlit

import config
import utils


class MenuTest(unittest.TestCase):
    def test_every_menu_entry_points_to_an_existing_file(self):
        for label, page in utils.NAV:
            self.assertTrue(utils.page_exists(page), f"{label}: {page} is missing")

    def test_missing_page_is_reported_as_missing(self):
        self.assertFalse(utils.page_exists("pages/9_Notes.py"))

    def test_setup_builds_the_menu_and_the_demo_switch(self):
        with fake_streamlit(utils, inputs={"Demo data": True}) as st:
            utils.setup("Home")
        self.assertEqual(st.called("set_page_config")[0][1], {"page_title": "Home", "layout": "wide"})
        self.assertEqual([args[0] for args, _ in st.called("page_link")], [page for _, page in utils.NAV])
        self.assertTrue(st.session_state["demo"])

    def test_unfinished_pages_are_left_out_of_the_menu(self):
        with tempfile.TemporaryDirectory() as root:
            Path(root, "app.py").write_text("")
            with fake_streamlit(utils) as st, mock.patch.object(utils, "ROOT", Path(root)):
                utils.setup("Home")
        self.assertEqual([args[0] for args, _ in st.called("page_link")], ["app.py"])
        self.assertFalse(st.session_state["demo"])

    def test_demo_switch_keeps_its_value_between_pages(self):
        with fake_streamlit(utils, session={"demo": True}) as st:
            utils.setup("Calendar")
        toggle = st.called("toggle")[0]
        self.assertTrue(toggle[1]["value"])
        self.assertTrue(st.session_state["demo"])


class ConfigTest(unittest.TestCase):
    def test_environment_variable_wins(self):
        with fake_streamlit(config, secrets={"TRINAPP_STORAGE": "s3"}), \
                mock.patch.dict(os.environ, {"TRINAPP_STORAGE": "local"}):
            self.assertEqual(config.cfg("TRINAPP_STORAGE"), "local")

    def test_secrets_file_is_used_next(self):
        with fake_streamlit(config, secrets={"TRINAPP_STORAGE": "s3"}), mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(config.cfg("TRINAPP_STORAGE"), "s3")

    def test_default_without_secrets_file(self):
        class NoSecrets:
            def get(self, *args):
                raise FileNotFoundError("no secrets.toml")

        with fake_streamlit(config, secrets=NoSecrets()), mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(config.cfg("DATABASE_URL", "sqlite"), "sqlite")


if __name__ == "__main__":
    unittest.main()
