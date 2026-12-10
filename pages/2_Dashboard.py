import streamlit as st
from app_model.session import require_login
from app_model.db import connect_database
from app_model.records import table_exists, get_all_records


st.set_page_config(page_title="Dashboard", page_icon="🔍", layout="wide")
require_login()
st.title("Repo Insights")

conn = connect_database()
if not table_exists(conn):
    st.info("No data yet. Run python load_data.py first.")
    conn.close()
    st.stop()

df = get_all_records(conn)
conn.close()

max_stars = int(df["stargazers_count"].max())
languages = sorted(df["language"].unique())
chosen_languages = st.sidebar.multiselect("Languages", languages, default=languages)

df = df[df["language"].isin(chosen_languages)]

min_stars = st.sidebar.slider("Minimum Stars", 0, max_stars, 0)
df = df[df["stargazers_count"] >= min_stars]
if df.empty:
    st.warning("No repos match these filters.")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Repos", len(df))
col2.metric("Average Stars", round(df["stargazers_count"].mean()))
col3.metric("Most Stars", df["stargazers_count"].max())

left, right = st.columns(2)
left.subheader("Repos per language")
left.bar_chart(df["language"].value_counts())

right.subheader("Repos per year created")
right.bar_chart(df["created_year"].value_counts().sort_index())