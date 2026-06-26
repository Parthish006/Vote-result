"""
pages/6_Reports.py
Report generation centre: overall, state-wise, district-wise, and party-wise
reports, downloadable as CSV, Excel, and PDF.
"""

import streamlit as st

import database as db
import utils
import auth
from config import CURRENT_ELECTION_YEAR

st.set_page_config(page_title="Reports | VOTE", page_icon="📂", layout="wide")
utils.load_css()
auth.init_session_state()
utils.sidebar_brand()
auth.render_login_widget()

utils.header_banner("Reports — generate and download election reports")

df = db.get_results_df(CURRENT_ELECTION_YEAR)
if df.empty:
    st.warning("No data available yet.")
    st.stop()

report_type = st.selectbox(
    "Report scope",
    ["Overall Election Report", "State Report", "District Report", "Party Report"],
)

scoped_df = df
title = "Overall Election Report"

if report_type == "State Report":
    state = st.selectbox("Select state", sorted(df["state"].unique()))
    scoped_df = df[df["state"] == state]
    title = f"State Report — {state}"
elif report_type == "District Report":
    district = st.selectbox("Select district", sorted(df["district"].unique()))
    scoped_df = df[df["district"] == district]
    title = f"District Report — {district}"
elif report_type == "Party Report":
    party = st.selectbox("Select party", sorted(df["party"].unique()))
    scoped_df = df[df["party"] == party]
    title = f"Party Report — {party}"

st.markdown(f"### 📄 {title}")
display_cols = [
    "state", "district", "constituency_name", "candidate_name", "party", "votes",
    "lead_margin", "winning_pct", "rank", "result_status",
]
scoped_display = scoped_df[display_cols].sort_values("votes", ascending=False)
st.dataframe(scoped_display, use_container_width=True, hide_index=True)

st.markdown("#### ⬇️ Download this report")
utils.export_buttons(scoped_display, title.lower().replace(" ", "_"), pdf_title=title)

st.markdown("---")
st.markdown("### 🤖 AI-Generated Highlights for this Scope")
winners_scope = scoped_df[scoped_df["rank"] == 1]
if not winners_scope.empty:
    insights = utils.generate_insights(scoped_df, winners_scope)
    for insight in insights:
        st.markdown(f"- {insight}")
else:
    st.info("Not enough data in this scope to generate highlights.")
