"""Login and sign-up for the whole app.

Purpose: makes sure a page is only shown to a logged-in user. It connects the forms
of the interface to the accounts stored in db.py.

Main function: require_login()
Call it at the top of a page, right after setup():
    user = require_login()
It returns a dictionary with the keys id, username and email.

How it works:
- If a user is already in st.session_state, it shows "Logged in as ..." and a
  Log out button in the sidebar, then returns the user.
- Otherwise it shows the tabs "Log in" and "Sign up" (db.check_login and
  db.create_user) and stops the page with st.stop() until someone is logged in.

Used by: every page that needs to know who the user is (Folder, and the pages that
save personal data). The id is what pages pass to db.add_file, db.get_user_data, etc.

Limits: the login only lasts for the browser session. There is no password reset and
no limit on login attempts yet.
"""


import db
import streamlit as st


def require_login():
    """Show the login / sign-up form until the user is connected, then return the user.

    Usage at the top of any page, right after setup():
        user = require_login()
        user["id"], user["username"], user["email"]
    """
    if "user" in st.session_state:
        user = st.session_state.user
        st.sidebar.caption(f"Logged in as {user['username']}")
        if st.sidebar.button("Log out"):
            st.session_state.clear()
            st.rerun()
        return user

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
