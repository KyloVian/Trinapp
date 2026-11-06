"""Shared page setup and sidebar menu.

Purpose: what every page needs at the start, in one place.

How it works:
- NAV is the list of menu entries (label, page file). Add a line to add a page.
- page_exists(page) checks that the file exists, so an unfinished page never breaks
  the menu.
- setup(title) sets the page title and wide layout, builds the sidebar menu and adds
  the "Demo data" toggle, saved in st.session_state["demo"]. Demo data fills in the
  semester dates and today's events (see data.py).

Used by: every page calls setup(...) first, before displaying anything.
If a page is renamed, update its path in NAV.
"""




from pathlib import Path

import streamlit as st

ROOT = Path(__file__).parent

# Pages are shown in the menu when their files exist.
CALENDAR_PAGE = "pages/1_Calendar.py"
SETTINGS_PAGE = "pages/5_Settings.py"
NAV = [
    ("Home", "app.py"),
    ("Calendar", CALENDAR_PAGE),
    ("Folder", "pages/2_Folder.py"),
    ("Grades", "pages/3_Grades.py"),
    ("About Trinational Mechatronics", "pages/5_About_Trinational_Mecatronics.py"),
    ("Settings", SETTINGS_PAGE),
]


def page_exists(page):
    """Return whether a page file exists relative to the application root."""
    return (ROOT / page).is_file()


def setup(title):
    """Configure the page and render links to the pages available in this build."""
    st.set_page_config(page_title=title, layout="wide")
    with st.sidebar:
        st.title("Menu")
        for label, page in NAV:
            if page_exists(page):
                st.page_link(page, label=label)
        st.divider()
        st.session_state["demo"] = st.toggle(
            "Demo data",
            value=st.session_state.get("demo", False),
            help="Fills in semester dates and today's events, so that Home can be shown "
            "without the Calendar and Settings blocks.",
        )
