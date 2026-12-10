import streamlit as st
from app_model.session import require_admin
from app_model.db import connect_database
from app_model.records import table_exists, get_columns, add_record, update_record, delete_record
from app_model.records import   NUMBER_COLUMNS


st.set_page_config(page_title="Manage", page_icon="✏️", layout="wide")
require_admin()
st.title("Manage website")

conn = connect_database()
if not table_exists(conn):
    st.info("No data yet. Run python load_data.py first.")
    conn.close()
    st.stop()
columns = get_columns(conn)

add_tab, edit_tab, delete_tab = st.tabs(["Add", "Edit", "Delete"])
with add_tab:
    with st.form("add_form"):
        values = {}
        for column in columns:
            if column in NUMBER_COLUMNS:
                values[column] = st.number_input(column, min_value=0, step=1)
            else:
                values[column] = st.text_input(column)
        added = st.form_submit_button("Add repo")
    if added:
        try:
            add_record(conn, values)
            st.success("Repo added.")
        except ValueError as error:
            st.error(error)

with edit_tab:
    row_id = st.number_input("row_id (from the Data page)", min_value=1, step=1)
    column = st.selectbox("Column to change", columns)
    if column in NUMBER_COLUMNS:
        new_value = st.number_input("New value", min_value=0, step=1)
    else:
        new_value = st.text_input("New value")
    if st.button("Save changes"):
        try:
            changed = update_record(conn, int(row_id), column, new_value)
            if changed == 0:
                st.error("No repo has that row_id.")
            else:
                st.success("Updated.")
            
        except ValueError as error:
            st.error(error)

with delete_tab:
    row_id = st.number_input("row_id of the repo to delete", min_value=1, step=1)
    sure = st.checkbox("Yes, delete it for good")
    if st.button("Delete repo", disabled=not sure):
        deleted = delete_record(conn, int(row_id))
        if deleted == 0:
            st.error("No repo has that row_id.")
        else:
            st.success("Repo deleted.")
        
conn.close()

