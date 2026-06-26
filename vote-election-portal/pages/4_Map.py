"""
pages/4_Map.py
Interactive state-level map. Built with Plotly scatter_geo using approximate
state-capital coordinates (no external geojson required, so it works fully
offline). Clicking/selecting a state in the dropdown drills into its
districts, constituencies, candidates, winning party, margin and vote %.
"""

import plotly.express as px
import streamlit as st

import database as db
import utils
import auth
from config import CURRENT_ELECTION_YEAR, STATES, PARTY_COLORS

st.set_page_config(page_title="Interactive Map | VOTE", page_icon="🗺️", layout="wide")
utils.load_css()
auth.init_session_state()
utils.sidebar_brand()
auth.render_login_widget()

utils.header_banner("Interactive Map — explore results state by state")

winners = db.get_constituency_summary_df(CURRENT_ELECTION_YEAR)
if winners.empty:
    st.warning("No data available yet.")
    st.stop()

state_summary = winners.groupby("state").agg(
    seats=("party", "count"),
    total_votes=("votes", "sum"),
    leading_party=("party", lambda s: s.value_counts().idxmax()),
).reset_index()

state_summary["lat"] = state_summary["state"].map(lambda s: STATES[s]["lat"])
state_summary["lon"] = state_summary["state"].map(lambda s: STATES[s]["lon"])

fig = px.scatter_geo(
    state_summary,
    lat="lat", lon="lon", size="total_votes", color="leading_party",
    color_discrete_map=PARTY_COLORS, hover_name="state",
    hover_data={"seats": True, "total_votes": ":,", "lat": False, "lon": False},
    projection="natural earth", title="Leading Party & Vote Volume by State",
)
fig.update_geos(
    scope="asia", center={"lat": 22.5, "lon": 80},
    lataxis_range=[6, 36], lonaxis_range=[68, 92],
    showcountries=True, showland=True, landcolor="#F1F5F9",
)
fig.update_layout(height=560, margin=dict(l=0, r=0, t=50, b=0))
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.markdown("### 🔎 Drill into a state")
selected_state = st.selectbox("Select a state", sorted(state_summary["state"].unique()))

state_df = winners[winners["state"] == selected_state]
districts = sorted(state_df["district"].unique())

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Districts", len(districts))
with col2:
    st.metric("Constituencies", len(state_df))
with col3:
    st.metric("Total Votes", f"{int(state_df['votes'].sum()):,}")
with col4:
    leading = state_df["party"].value_counts().idxmax()
    st.metric("Leading Party", leading)

display = state_df[[
    "district", "constituency_name", "candidate_name", "party", "votes", "lead_margin", "winning_pct",
]].rename(columns={
    "district": "District", "constituency_name": "Constituency", "candidate_name": "Winning/Leading Candidate",
    "party": "Party", "votes": "Votes", "lead_margin": "Margin", "winning_pct": "Vote %",
}).sort_values("Votes", ascending=False)

st.dataframe(
    display, use_container_width=True, hide_index=True,
    column_config={"Vote %": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f%%")},
)

fig_district = px.bar(
    state_df.groupby(["district", "party"]).size().reset_index(name="seats"),
    x="district", y="seats", color="party", barmode="stack",
    color_discrete_map=PARTY_COLORS, title=f"District-wise Seats — {selected_state}",
)
st.plotly_chart(fig_district, use_container_width=True)
