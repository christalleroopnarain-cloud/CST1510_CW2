import streamlit as st
from app_model.db import connect_database
from app_model.session import require_login
from app_model.records import table_exists, get_all_records, get_columns, search_records, count_records

st.set_page_config(page_title="Data", page_icon="📊", layout="wide")
require_login()
st.title("Explore the Repos")
conn = connect_database()
if not table_exists(conn):
    st.info("No data yet. Run python load_data.py first.")
    conn.close()
    st.stop()
df = get_all_records(conn)

search_column = st.selectbox("Search in column", get_columns(conn))
search_text = st.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending = not largest_first)

st.dataframe(df, hide_index=True)
st.caption(f"Showing {len(df)} of {count_records(conn)} repos")

st.download_button("Download CSV", df.to_csv(index=False), file_name="repos.csv")
conn.close()