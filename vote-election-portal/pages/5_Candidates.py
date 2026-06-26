"""
pages/5_Candidates.py
Candidate search and profile view: party, age, education, assets, liabilities,
criminal cases, votes, rank, previous election result, and a performance chart.
"""

import plotly.express as px
import streamlit as st

import database as db
import utils
import auth
from config import CURRENT_ELECTION_YEAR, PREVIOUS_ELECTION_YEAR, PARTY_COLORS

st.set_page_config(page_title="Candidates | VOTE", page_icon="🏆", layout="wide")
utils.load_css()
auth.init_session_state()
utils.sidebar_brand()
auth.render_login_widget()

utils.header_banner("Candidate Profiles — search and explore")

df = db.get_results_df(CURRENT_ELECTION_YEAR)
prev_df = db.get_results_df(PREVIOUS_ELECTION_YEAR)

if df.empty:
    st.warning("No candidate data available yet.")
    st.stop()

search = st.text_input("🔍 Search candidate by name, party, or constituency", "")
filtered = df
if search:
    mask = (
        df["candidate_name"].str.contains(search, case=False, na=False)
        | df["party"].str.contains(search, case=False, na=False)
        | df["constituency_name"].str.contains(search, case=False, na=False)
    )
    filtered = df[mask]

st.caption(f"{len(filtered):,} candidates match your search")

options = filtered.sort_values("votes", ascending=False)["candidate_name"] + " — " + filtered["constituency_name"]
if options.empty:
    st.info("No candidates match your search.")
    st.stop()

choice = st.selectbox("Select a candidate", options.tolist())
selected_name = choice.split(" — ")[0]
row = filtered[filtered["candidate_name"] == selected_name].iloc[0]

st.markdown("---")
profile_col, stats_col = st.columns([1, 2])

with profile_col:
    st.markdown(
        f"""
        <div class="vote-glass-card" style="text-align:center;">
            <div style="font-size:64px;">🧑‍💼</div>
            <h3 style="margin-bottom:0;">{row['candidate_name']}</h3>
            <span class="vote-pill" style="background:{PARTY_COLORS.get(row['party'], '#64748B')};">{row['party']}</span>
            <p style="margin-top:14px; color:#64748B;">{row['constituency_name']}, {row['district']}, {row['state']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with stats_col:
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Votes", f"{int(row['votes']):,}")
        st.metric("Rank", f"#{int(row['rank'])}")
    with c2:
        st.metric("Age", int(row["age"]))
        st.metric("Education", row["education"])
    with c3:
        st.metric("Assets (₹ Lakhs)", f"{row['assets_lakhs']:,}")
        st.metric("Liabilities (₹ Lakhs)", f"{row['liabilities_lakhs']:,}")

    cases = int(row["criminal_cases"])
    if cases > 0:
        utils.notification_banner(f"⚖️ Declared criminal cases: **{cases}**", kind="warning")
    else:
        utils.notification_banner("⚖️ No declared criminal cases", kind="success")

st.markdown("### 📊 Performance — vote share within constituency")
constituency_rows = df[df["constituency_name"] == row["constituency_name"]]
fig = px.bar(
    constituency_rows.sort_values("votes", ascending=False),
    x="candidate_name", y="votes", color="party", color_discrete_map=PARTY_COLORS,
    title=f"All Candidates in {row['constituency_name']}",
)
st.plotly_chart(fig, use_container_width=True)

st.markdown(f"### 🕰️ Previous Election ({PREVIOUS_ELECTION_YEAR}) — Same Constituency")
prev_rows = prev_df[prev_df["constituency_name"] == row["constituency_name"]] if not prev_df.empty else prev_df
if prev_rows is not None and not prev_rows.empty:
    prev_winner = prev_rows[prev_rows["rank"] == 1].iloc[0]
    st.write(
        f"**{prev_winner['candidate_name']}** ({prev_winner['party']}) won with "
        f"**{int(prev_winner['votes']):,}** votes, a margin of **{int(prev_winner['lead_margin']):,}**."
    )
else:
    st.info("No previous-election record found for this constituency in the sample data.")
