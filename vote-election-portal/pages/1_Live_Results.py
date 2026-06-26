"""
pages/1_Live_Results.py
Real-time-style results table with search, filters, sorting, pagination,
auto-refresh simulation, and CSV/Excel/PDF export.
"""

import time

import streamlit as st

import database as db
import utils
import auth
from config import CURRENT_ELECTION_YEAR, AUTO_REFRESH_SECONDS, PARTY_COLORS

st.set_page_config(page_title="Live Results | VOTE", page_icon="📍", layout="wide")
utils.load_css()
auth.init_session_state()
utils.sidebar_brand()
auth.render_login_widget()

utils.header_banner("Live Results — search, filter, sort and export")

col_a, col_b = st.columns([3, 1])
with col_a:
    auto_refresh = st.toggle(f"🔄 Auto-refresh every {AUTO_REFRESH_SECONDS}s (simulated live counting)", value=False)
with col_b:
    if st.button("⚡ Simulate vote update now", use_container_width=True):
        db.simulate_live_update(CURRENT_ELECTION_YEAR)
        st.toast("Vote counts updated!", icon="⚡")

df = db.get_results_df(CURRENT_ELECTION_YEAR)

if df.empty:
    st.warning("No results available yet.")
    st.stop()

# ----------------------------------------------------------------------------
# Filters
# ----------------------------------------------------------------------------
with st.expander("🔍 Search & Filters", expanded=True):
    f1, f2, f3, f4 = st.columns(4)
    with f1:
        state_filter = st.multiselect("State", sorted(df["state"].unique()))
    with f2:
        party_filter = st.multiselect("Party", sorted(df["party"].unique()))
    with f3:
        status_filter = st.multiselect("Result Status", sorted(df["result_status"].unique()))
    with f4:
        search_term = st.text_input("Search candidate / constituency")

filtered = df.copy()
if state_filter:
    filtered = filtered[filtered["state"].isin(state_filter)]
if party_filter:
    filtered = filtered[filtered["party"].isin(party_filter)]
if status_filter:
    filtered = filtered[filtered["result_status"].isin(status_filter)]
if search_term:
    mask = (
        filtered["candidate_name"].str.contains(search_term, case=False, na=False)
        | filtered["constituency_name"].str.contains(search_term, case=False, na=False)
    )
    filtered = filtered[mask]

st.caption(f"Showing **{len(filtered):,}** of **{len(df):,}** candidate-level rows")

# ----------------------------------------------------------------------------
# Sorting + pagination
# ----------------------------------------------------------------------------
sort_col, page_col = st.columns([2, 1])
with sort_col:
    sort_by = st.selectbox(
        "Sort by", ["votes", "lead_margin", "winning_pct", "state", "constituency_name"], index=0
    )
with page_col:
    page_size = st.selectbox("Rows per page", [10, 25, 50, 100], index=1)

sorted_df = filtered.sort_values(sort_by, ascending=False)
total_pages = max(1, -(-len(sorted_df) // page_size))
page = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1)
start, end = (page - 1) * page_size, (page - 1) * page_size + page_size

display_cols = [
    "state", "district", "constituency_name", "candidate_name", "party", "votes",
    "lead_margin", "round_number", "result_status", "winning_pct", "rank",
]
page_df = sorted_df.iloc[start:end][display_cols].rename(columns={
    "constituency_name": "Constituency", "candidate_name": "Candidate", "party": "Party",
    "votes": "Votes", "lead_margin": "Lead Margin", "round_number": "Round",
    "result_status": "Status", "winning_pct": "Winning %", "rank": "Rank",
    "state": "State", "district": "District",
})

st.dataframe(
    page_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Votes": st.column_config.NumberColumn(format="%d"),
        "Lead Margin": st.column_config.NumberColumn(format="%d"),
        "Winning %": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f%%"),
    },
)

st.caption(f"Page {page} of {total_pages}")

st.markdown("#### 📤 Export current filtered view")
utils.export_buttons(sorted_df[display_cols], "vote_live_results", pdf_title="Live Election Results")

if auto_refresh:
    db.simulate_live_update(CURRENT_ELECTION_YEAR, n_updates=8)
    time.sleep(AUTO_REFRESH_SECONDS)
    st.rerun()
