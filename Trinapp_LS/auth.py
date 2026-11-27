"""Login and sign-up for the whole app.

Purpose: makes sure a page is only shown to a logged-in user. It connects the forms
of the interface to the accounts stored in db.py, and to the saving of each user's
data (user_state.py).

The login is asked once for the whole app: utils.setup(), which every page calls first,
calls require_login(). A page does not need to call it again, but it can: calling it
twice is harmless.

Functions:
- require_login(): returns the logged-in user (a dict with id, username and email).
  If nobody is logged in, it shows the "Log in" and "Sign up" tabs and stops the page
  with st.stop(). When someone is logged in, it loads that user's saved data once per
  login and saves any change made since the last run.
- current_user(): the logged-in user, for pages that only need to read it. Only valid
  after setup().
- sidebar_account(user): shows "Logged in as ..." and the Log out button in the
  sidebar. Called once by utils.setup().

Used by: utils.py (every page), and any page that needs the user id (Folder passes it
to db.add_file, db.delete_file, etc.).

Limits: the login only lasts for the browser session (a page reload asks for the
password again). There is no password reset and no limit on login attempts yet.
"""

import db
import streamlit as st
import user_state


def current_user():
    """The logged-in user (dict with id, username, email). Only valid after setup()."""
    return st.session_state.user


def require_login():
    """Show the login / sign-up form until the user is connected, then return the user."""
    if "user" in st.session_state:
        user = st.session_state.user
        user_state.restore(user)  # load this user's saved data (once per login)
        user_state.sync(user)  # save what changed since the last run
        return user

    st.title("Trinapp")
    st.caption("Log in or create an account to continue.")
    tab_in, tab_up = st.tabs(["Log in", "Sign up"])

    with tab_in:
        with st.form("login"):
            email = st.text_input("E-mail")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Log in"):
                user = db.check_login(email, password)
                if user:
                    st.session_state.user = user
                    st.rerun()
                else:
                    st.error("Wrong e-mail or password.")

    with tab_up:
        with st.form("signup"):
            username = st.text_input("Username", help="3–20 characters: letters, digits, . _ -")
            email = st.text_input("E-mail", key="su_email")
            password = st.text_input("Password", type="password", key="su_pw",
                                     help="At least 8 characters")
            if st.form_submit_button("Create account"):
                try:
                    st.session_state.user = db.create_user(email, username, password)
                except ValueError as e:
                    st.error(str(e))
                else:
                    st.rerun()

    st.stop()


def sidebar_account(user):
    """Show who is logged in and a Log out button (called once by utils.setup())."""
    st.sidebar.caption(f"Logged in as {user['username']}")
    if st.sidebar.button("Log out", key="logout"):
        user_state.sync(user)  # make sure nothing is lost before the session is emptied
        st.session_state.clear()
        st.rerun()
