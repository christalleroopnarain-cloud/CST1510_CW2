import streamlit as st

def init_session():
    """Set up the login memory (logged_in, username, role) with default values.
    Only sets a key if it doesn't exist yet so it doesn't log the user out after reruns."""
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "username" not in st.session_state:
        st.session_state.username = None
    if "role" not in st.session_state:
        st.session_state.role = None

def login_session(username, role):
    """Updating the login memory (logged_in, username, role) as logged in"""
    st.session_state.logged_in = True
    st.session_state.username = username
    st.session_state.role = role

def logout_session():
    """Updating the login memory (logged_in, username, role) as logged out"""
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.role = None

def require_login():
    """Checks login status and shows a message then stops if user is not logged in"""
    init_session()
    if not st.session_state.logged_in:
        st.warning("Please login first and try again.")
        st.stop()

def require_admin():
    """Checks if user is admin, checks if they are logged in then checks their role"""
    require_login()
    if st.session_state.role != "admin":
        st.error("You are not an admin.")
        st.stop()
