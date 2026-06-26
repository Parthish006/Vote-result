"""
pages/3_Historical.py
Compares the current election against the previous election: seat gain/loss,
vote swing, turnout comparison, winning margin comparison, and trend charts.
"""

import pandas as pd
import plotly.express as px
import streamlit as st

import database as db
import utils
import auth
from config import CURRENT_ELECTION_YEAR, PREVIOUS_ELECTION_YEAR, PARTY_COLORS

st.set_page_config(page_title="Historical Comparison | VOTE", page_icon="📈", layout="wide")
utils.load_css()
auth.init_session_state()
utils.sidebar_brand()
auth.render_login_widget()

utils.header_banner(f"Historical Comparison — {CURRENT_ELECTION_YEAR} vs {PREVIOUS_ELECTION_YEAR}")

current, previous = db.get_historical_df()

if current.empty or previous.empty:
    st.warning("Historical data not available yet.")
    st.stop()

# ---------------------------------------------------------------- Seat gain/loss
cur_seats = current["party"].value_counts().rename("current_seats")
prev_seats = previous["party"].value_counts().rename("previous_seats")
seat_compare = pd.concat([cur_seats, prev_seats], axis=1).fillna(0).astype(int).reset_index()
seat_compare.columns = ["party", "current_seats", "previous_seats"]
seat_compare["change"] = seat_compare["current_seats"] - seat_compare["previous_seats"]

st.markdown("### 🪑 Seat Gain / Loss")
utils.kpi_row([
    {
        "label": party,
        "value": f"{int(row.current_seats)} ({'+' if row.change >= 0 else ''}{int(row.change)})",
        "icon": "📈" if row.change > 0 else ("📉" if row.change < 0 else "➖"),
        "color": PARTY_COLORS.get(party, "#64748B"),
    }
    for party, row in seat_compare.set_index("party").iterrows()
][:6])

fig_seats = px.bar(
    seat_compare.melt(id_vars="party", value_vars=["previous_seats", "current_seats"],
                       var_name="election", value_name="seats"),
    x="party", y="seats", color="election", barmode="group",
    title=f"Seats Won: {PREVIOUS_ELECTION_YEAR} vs {CURRENT_ELECTION_YEAR}",
)
st.plotly_chart(fig_seats, use_container_width=True)

# ---------------------------------------------------------------- Vote swing
st.markdown("### 🔁 Vote Swing by Party")
cur_votes = current.groupby("party")["votes"].sum().rename("current_votes")
prev_votes = previous.groupby("party")["votes"].sum().rename("previous_votes")
swing = pd.concat([cur_votes, prev_votes], axis=1).fillna(0).reset_index()
swing.columns = ["party", "current_votes", "previous_votes"]
swing["swing_pct"] = ((swing["current_votes"] - swing["previous_votes"]) / swing["previous_votes"].replace(0, 1) * 100).round(2)

fig_swing = px.bar(
    swing.sort_values("swing_pct"), x="swing_pct", y="party", orientation="h",
    color="swing_pct", color_continuous_scale="RdBu", title="Vote Swing % (Current vs Previous)",
)
st.plotly_chart(fig_swing, use_container_width=True)

# ---------------------------------------------------------------- Turnout comparison
st.markdown("### 🗳️ Turnout Comparison")
def turnout_by_state(frame):
    g = frame.groupby("state").agg(votes=("total_votes_polled", "sum"), electors=("total_electors", "sum"))
    g["turnout_pct"] = (g["votes"] / g["electors"] * 100).round(2)
    return g.reset_index()

cur_turnout = turnout_by_state(current).rename(columns={"turnout_pct": f"{CURRENT_ELECTION_YEAR}"})
prev_turnout = turnout_by_state(previous).rename(columns={"turnout_pct": f"{PREVIOUS_ELECTION_YEAR}"})
turnout_compare = cur_turnout[["state", f"{CURRENT_ELECTION_YEAR}"]].merge(
    prev_turnout[["state", f"{PREVIOUS_ELECTION_YEAR}"]], on="state"
)
fig_turnout = px.line(
    turnout_compare.melt(id_vars="state", var_name="year", value_name="turnout_pct"),
    x="state", y="turnout_pct", color="year", markers=True, title="Voter Turnout % by State",
)
st.plotly_chart(fig_turnout, use_container_width=True)

# ---------------------------------------------------------------- Winning margin comparison
st.markdown("### 🎯 Winning Margin Comparison")
margin_compare = pd.DataFrame({
    "election": [str(PREVIOUS_ELECTION_YEAR), str(CURRENT_ELECTION_YEAR)],
    "avg_margin": [previous["lead_margin"].mean(), current["lead_margin"].mean()],
})
fig_margin = px.bar(margin_compare, x="election", y="avg_margin", color="election",
                     title="Average Winning Margin by Election")
st.plotly_chart(fig_margin, use_container_width=True)

st.markdown("### 🧭 Party Performance Timeline")
timeline = pd.concat([
    previous.assign(year=PREVIOUS_ELECTION_YEAR),
    current.assign(year=CURRENT_ELECTION_YEAR),
])
timeline_party = timeline.groupby(["year", "party"]).size().reset_index(name="seats")
fig_timeline = px.line(
    timeline_party, x="year", y="seats", color="party", markers=True,
    color_discrete_map=PARTY_COLORS, title="Party Seats Over Time",
)
st.plotly_chart(fig_timeline, use_container_width=True)
