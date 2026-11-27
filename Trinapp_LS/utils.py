"""Shared page setup, login gate and sidebar menu.

Purpose: what every page needs at the start, in one place. Because every page calls
setup() first, the login is asked once for the whole app: nothing below setup() is
displayed until someone is logged in.

How it works:
- NAV is the list of menu entries (label, page file). Add a line to add a page.
- page_exists(page) checks that the file exists, so an unfinished page never breaks
  the menu.
- setup(title) does, in this order:
  1. sets the page title and wide layout (must stay the first Streamlit command),
  2. calls require_login() (auth.py): shows the "Log in / Sign up" form and stops the
     page if nobody is logged in; otherwise loads and saves the user's data
     (user_state.py),
  3. builds the sidebar: menu, logged-in account with a Log out button, and the
     "Demo data" toggle saved in st.session_state["demo"] (fake semester dates and
     events, see data.py),
  4. returns the logged-in user (a dict with id, username and email).

Used by: every page calls setup(...) first, before displaying anything.
If a page is renamed, update its path in NAV.
"""

from pathlib import Path

import streamlit as st
from auth import require_login, sidebar_account

ROOT = Path(__file__).parent

# Pages are shown in the menu when their files exist.
CALENDAR_PAGE = "pages/1_Calendar.py"
SETTINGS_PAGE = "pages/4_Set_Semester.py"
NAV = [
    ("Home", "app.py"),
    ("Calendar", CALENDAR_PAGE),
    ("Folder", "pages/2_Folder.py"),
    ("Grades", "pages/3_Grades.py"),
    ("About Trinational Mechatronics", "pages/5_About_Trinational_Mecatronics.py"),
    ("Settings", SETTINGS_PAGE),
]


def page_exists(page):
    return (ROOT / page).is_file()


def setup(title):
    st.set_page_config(page_title=title, layout="wide")
    user = require_login()  # stops here, with the login form, until someone is logged in
    with st.sidebar:
        st.title("Menu")
        for label, page in NAV:
            if page_exists(page):
                st.page_link(page, label=label)
        st.divider()
        sidebar_account(user)
        st.session_state["demo"] = st.toggle(
            "Demo data",
            value=st.session_state.get("demo", False),
            help="Fills in semester dates and today's events, so that Home can be shown "
            "without the Calendar and Settings blocks.",
        )
    return user
