import streamlit as st 
from app_model.session import init_session, login_session, logout_session
from app_model.schema import create_user_table
from app_model.db import connect_database
from app_model.users import login_user, get_user, register_user



st.set_page_config(page_title="Python Repo Explorer", page_icon="🐍")
init_session()
conn = connect_database()
create_user_table(conn)
if st.session_state.logged_in:
    st.title(f"Welcome back {st.session_state.username}!")
    st.write(f"Your role: {st.session_state.role}")
    if st.button("Log out"):
        logout_session()
        st.rerun()
else:
    st.title("Python Repo Explorer 🐍")
    login_tab, register_tab = st.tabs(["Log in", "Register"])
    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                username = username.strip()
                user = get_user(conn, username)
                if user is not None:
                    login_session(user.username, user.role)
                    st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            new_username = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password", type="password")
            confirmed_password = st.text_input("Confirm the password", type="password")
            registered = st.form_submit_button("Register")
        if registered:
            if new_password != confirmed_password:
                st.error("The two passwords don't match.")
            else:
                ok, message = register_user(conn, new_username, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()

