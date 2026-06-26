"""
pages/8_Admin.py
Password-protected admin dashboard: upload CSV/Excel/JSON, edit results,
add/delete candidates, manage parties & constituencies, reset database,
and view activity logs.
"""

import json

import pandas as pd
import streamlit as st

import database as db
import utils
import auth
from config import CURRENT_ELECTION_YEAR, PARTIES

st.set_page_config(page_title="Admin | VOTE", page_icon="👨‍💼", layout="wide")
utils.load_css()
auth.init_session_state()
utils.sidebar_brand()
auth.render_login_widget()

utils.header_banner("Admin Dashboard — restricted access")

if not st.session_state.authenticated or st.session_state.role not in ("Admin", "Returning Officer"):
    st.warning("🔒 This page is restricted. Please sign in with an Admin or Returning Officer account.")
    st.caption("Demo accounts — admin/admin123 · officer/officer123")
    st.stop()

st.success(f"Signed in as **{st.session_state.username}** ({st.session_state.role})")

tabs = st.tabs([
    "📤 Upload Data", "✏️ Edit Results", "➕ Add / Delete Candidate",
    "🏛️ Manage Constituencies", "🗑️ Reset Database", "📜 Logs",
])

# ---------------------------------------------------------------- Upload
with tabs[0]:
    st.markdown("#### Upload results (CSV, Excel, or JSON)")
    st.caption(
        "Required columns: state, district, constituency_name, candidate_name, party, votes"
    )
    uploaded = st.file_uploader("Choose a file", type=["csv", "xlsx", "xls", "json"])
    if uploaded and st.button("Import into database"):
        try:
            if uploaded.name.endswith(".csv"):
                new_df = pd.read_csv(uploaded)
            elif uploaded.name.endswith(".json"):
                new_df = pd.DataFrame(json.load(uploaded))
            else:
                new_df = pd.read_excel(uploaded)
            db.import_results_dataframe(new_df, year=CURRENT_ELECTION_YEAR)
            db.add_log(st.session_state.username, f"Imported {len(new_df)} rows from {uploaded.name}")
            st.success(f"Imported {len(new_df)} rows successfully.")
        except Exception as e:
            st.error(f"Import failed: {e}")

# ---------------------------------------------------------------- Edit results
with tabs[1]:
    st.markdown("#### Edit candidate vote counts")
    df = db.get_results_df(CURRENT_ELECTION_YEAR)
    if df.empty:
        st.info("No data to edit yet.")
    else:
        constituency = st.selectbox("Constituency", sorted(df["constituency_name"].unique()), key="edit_const")
        sub = df[df["constituency_name"] == constituency]
        for _, row in sub.iterrows():
            c1, c2, c3 = st.columns([2, 1, 1])
            with c1:
                st.write(f"**{row['candidate_name']}** ({row['party']})")
            with c2:
                new_votes = st.number_input(
                    "Votes", value=int(row["votes"]), key=f"votes_{row['candidate_id']}", step=100,
                )
            with c3:
                if st.button("Save", key=f"save_{row['candidate_id']}"):
                    db.update_candidate_votes(int(row["candidate_id"]), int(new_votes))
                    db.add_log(st.session_state.username, f"Updated votes for {row['candidate_name']}")
                    st.success("Updated.")
                    st.rerun()

# ---------------------------------------------------------------- Add/Delete candidate
with tabs[2]:
    st.markdown("#### Add a new candidate")
    constituencies_df = db.get_all_constituencies_df(CURRENT_ELECTION_YEAR)
    if constituencies_df.empty:
        st.info("No constituencies available yet.")
    else:
        with st.form("add_candidate_form"):
            c_name = st.selectbox(
                "Constituency", constituencies_df["constituency_name"] + " (" + constituencies_df["district"] + ")"
            )
            name = st.text_input("Candidate name")
            party = st.selectbox("Party", PARTIES)
            age = st.number_input("Age", min_value=25, max_value=90, value=45)
            education = st.text_input("Education", value="Graduate")
            assets = st.number_input("Assets (₹ Lakhs)", min_value=0.0, value=50.0)
            liabilities = st.number_input("Liabilities (₹ Lakhs)", min_value=0.0, value=5.0)
            criminal_cases = st.number_input("Criminal cases", min_value=0, value=0)
            votes = st.number_input("Initial votes", min_value=0, value=0)
            submitted = st.form_submit_button("Add candidate")
            if submitted and name:
                row = constituencies_df.iloc[
                    (constituencies_df["constituency_name"] + " (" + constituencies_df["district"] + ")" == c_name).idxmax()
                ]
                db.add_candidate(
                    int(row["id"]), name, party, int(age), education, float(assets),
                    float(liabilities), int(criminal_cases), int(votes), CURRENT_ELECTION_YEAR,
                )
                db.add_log(st.session_state.username, f"Added candidate {name}")
                st.success(f"Candidate {name} added.")
                st.rerun()

    st.markdown("---")
    st.markdown("#### Delete a candidate")
    df2 = db.get_results_df(CURRENT_ELECTION_YEAR)
    if not df2.empty:
        options = (df2["candidate_name"] + " — " + df2["constituency_name"]).tolist()
        ids = df2["candidate_id"].tolist()
        choice = st.selectbox("Select candidate to delete", options)
        if st.button("Delete candidate", type="primary"):
            idx = options.index(choice)
            db.delete_candidate(int(ids[idx]))
            db.add_log(st.session_state.username, f"Deleted candidate {choice}")
            st.success("Candidate deleted.")
            st.rerun()

# ---------------------------------------------------------------- Manage constituencies
with tabs[3]:
    st.markdown("#### Constituencies overview")
    cdf = db.get_all_constituencies_df(CURRENT_ELECTION_YEAR)
    st.dataframe(cdf, use_container_width=True, hide_index=True)
    st.caption("Edit candidate-level data via the 'Edit Results' tab. Bulk edits are supported via CSV/Excel upload.")

# ---------------------------------------------------------------- Reset
with tabs[4]:
    st.markdown("#### ⚠️ Danger zone")
    st.warning("This will wipe and regenerate the entire sample database. This cannot be undone.")
    confirm = st.checkbox("I understand this will reset all data")
    if st.button("Reset database", type="primary", disabled=not confirm):
        db.reset_database()
        db.add_log(st.session_state.username, "Reset database")
        st.success("Database has been reset and repopulated with fresh sample data.")
        st.rerun()

# ---------------------------------------------------------------- Logs
with tabs[5]:
    st.markdown("#### Activity logs")
    logs = db.get_logs_df()
    st.dataframe(logs, use_container_width=True, hide_index=True)
