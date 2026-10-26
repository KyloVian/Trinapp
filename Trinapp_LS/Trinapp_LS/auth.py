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
