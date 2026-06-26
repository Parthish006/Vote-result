"""
auth.py
Lightweight, session-based authentication and role-based access control.

NOTE: This uses a hardcoded demo user table from config.py for the purposes
of this sample project. Swap in a real identity provider / hashed password
store before deploying anywhere outside a local demo.
"""

import streamlit as st
from config import DEMO_USERS, ROLE_PERMISSIONS
import database as db


def init_session_state():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "username" not in st.session_state:
        st.session_state.username = None
    if "role" not in st.session_state:
        st.session_state.role = "Public User"


def login(username, password):
    user = DEMO_USERS.get(username)
    if user and user["password"] == password:
        st.session_state.authenticated = True
        st.session_state.username = username
        st.session_state.role = user["role"]
        db.add_log(username, "Logged in")
        return True
    return False


def logout():
    if st.session_state.get("username"):
        db.add_log(st.session_state.username, "Logged out")
    st.session_state.authenticated = False
    st.session_state.username = None
    st.session_state.role = "Public User"


def continue_as_guest():
    st.session_state.authenticated = True
    st.session_state.username = "guest"
    st.session_state.role = "Public User"


def current_role():
    init_session_state()
    return st.session_state.role


def has_permission(permission_key):
    role = current_role()
    return ROLE_PERMISSIONS.get(role, {}).get(permission_key, False)


def render_login_widget():
    """Renders a compact login form in the sidebar. Returns nothing; mutates session state."""
    init_session_state()

    if st.session_state.authenticated:
        st.sidebar.success(f"Signed in as **{st.session_state.username}** ({st.session_state.role})")
        if st.sidebar.button("Logout", use_container_width=True):
            logout()
            st.rerun()
        return

    with st.sidebar.expander("🔐 Login", expanded=False):
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Sign in", use_container_width=True):
                if login(username, password):
                    st.success("Welcome back!")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
        with col2:
            if st.button("Guest", use_container_width=True):
                continue_as_guest()
                st.rerun()

        st.caption(
            "Demo accounts — admin/admin123 · officer/officer123 · "
            "observer/observer123 · public/public123"
        )
        st.caption("Forgot password? Contact your system administrator (demo: not implemented).")
