import db
import streamlit as st
import user_state


def current_user():
    """The logged-in user (dict with id, username, email). Only valid after setup()."""
    return st.session_state.user


def require_login():
    """Show the login / sign-up form until the user is connected, then return the user.

    Called once per page run by setup() in utils.py, so pages do not call it themselves.
    It also loads the user's saved data (notes, grades, events...) into session_state and
    saves any change, see user_state.py.
    """
    if "user" in st.session_state:
        user = st.session_state.user
        user_state.restore(user)  # first run after login: load the saved data
        user_state.sync(user)  # then: save what changed during the previous run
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