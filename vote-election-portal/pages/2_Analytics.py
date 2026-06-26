"""
pages/2_Analytics.py
Interactive Plotly analytics dashboard: vote share, party-wise seats,
state/district breakdowns, margins, closest contests, heat map, treemap,
sunburst, donut, line/area trend, and a radar comparison.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import database as db
import utils
import auth
from config import CURRENT_ELECTION_YEAR, PARTY_COLORS

st.set_page_config(page_title="Analytics | VOTE", page_icon="📊", layout="wide")
utils.load_css()
auth.init_session_state()
utils.sidebar_brand()
auth.render_login_widget()

utils.header_banner("Interactive Analytics — vote share, seats, margins & trends")

df = db.get_results_df(CURRENT_ELECTION_YEAR)
winners = db.get_constituency_summary_df(CURRENT_ELECTION_YEAR)

if df.empty:
    st.warning("No data available yet.")
    st.stop()

tabs = st.tabs([
    "🥧 Vote Share", "🏛️ Party Seats", "🗺️ State/District", "🌳 Treemap & Sunburst",
    "📈 Trends", "🎯 Margins", "🕸️ Radar",
])

# ---------------------------------------------------------------- Vote Share
with tabs[0]:
    c1, c2 = st.columns(2)
    party_votes = df.groupby("party")["votes"].sum().reset_index().sort_values("votes", ascending=False)
    with c1:
        fig = px.pie(
            party_votes, names="party", values="votes", title="Overall Vote Share by Party",
            color="party", color_discrete_map=PARTY_COLORS, hole=0.0,
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig2 = px.pie(
            party_votes, names="party", values="votes", title="Vote Share (Donut View)",
            color="party", color_discrete_map=PARTY_COLORS, hole=0.55,
        )
        st.plotly_chart(fig2, use_container_width=True)

# ---------------------------------------------------------------- Party Seats
with tabs[1]:
    seat_counts = winners["party"].value_counts().reset_index()
    seat_counts.columns = ["party", "seats"]
    seat_counts = seat_counts.sort_values("seats", ascending=False)
    fig = px.bar(
        seat_counts, x="party", y="seats", color="party", text="seats",
        title="Party-wise Seats Won / Leading", color_discrete_map=PARTY_COLORS,
    )
    fig.update_traces(textposition="outside")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("##### Candidate performance — average vote share by party")
    perf = df.groupby("party")["winning_pct"].mean().reset_index().sort_values("winning_pct", ascending=False)
    fig_perf = px.bar(
        perf, x="party", y="winning_pct", color="party", color_discrete_map=PARTY_COLORS,
        labels={"winning_pct": "Avg. Vote Share %"}, title="Average Vote Share by Party",
    )
    st.plotly_chart(fig_perf, use_container_width=True)

# ---------------------------------------------------------------- State/District
with tabs[2]:
    state_seats = winners.groupby(["state", "party"]).size().reset_index(name="seats")
    fig = px.bar(
        state_seats, x="state", y="seats", color="party", barmode="stack",
        color_discrete_map=PARTY_COLORS, title="State-wise Seats by Party",
    )
    st.plotly_chart(fig, use_container_width=True)

    district_votes = df.groupby("district")["votes"].sum().reset_index().sort_values("votes", ascending=False)
    fig_heat = px.bar(
        district_votes, x="district", y="votes", color="votes",
        color_continuous_scale="Reds", title="District-wise Total Votes (Heat Map Style)",
    )
    st.plotly_chart(fig_heat, use_container_width=True)

# ---------------------------------------------------------------- Treemap & Sunburst
with tabs[3]:
    c1, c2 = st.columns(2)
    with c1:
        fig_tree = px.treemap(
            winners, path=["state", "district", "constituency_name"], values="votes",
            color="party", color_discrete_map=PARTY_COLORS, title="Winning Votes Treemap",
        )
        st.plotly_chart(fig_tree, use_container_width=True)
    with c2:
        fig_sun = px.sunburst(
            winners, path=["party", "state"], values="votes",
            color="party", color_discrete_map=PARTY_COLORS, title="Party → State Sunburst",
        )
        st.plotly_chart(fig_sun, use_container_width=True)

# ---------------------------------------------------------------- Trends
with tabs[4]:
    rounds = df.groupby(["round_number", "party"])["votes"].sum().reset_index()
    fig_line = px.line(
        rounds, x="round_number", y="votes", color="party", markers=True,
        color_discrete_map=PARTY_COLORS, title="Vote Trend by Counting Round",
    )
    st.plotly_chart(fig_line, use_container_width=True)

    fig_area = px.area(
        rounds, x="round_number", y="votes", color="party",
        color_discrete_map=PARTY_COLORS, title="Cumulative Vote Trend (Area Chart)",
    )
    st.plotly_chart(fig_area, use_container_width=True)

# ---------------------------------------------------------------- Margins
with tabs[5]:
    c1, c2 = st.columns(2)
    with c1:
        top_margins = winners.sort_values("lead_margin", ascending=False).head(10)
        fig_margin = px.bar(
            top_margins, x="lead_margin", y="constituency_name", orientation="h",
            color="party", color_discrete_map=PARTY_COLORS, title="Top 10 Winning Margins",
        )
        fig_margin.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_margin, use_container_width=True)
    with c2:
        closest = winners[winners["lead_margin"] > 0].sort_values("lead_margin", ascending=True).head(10)
        fig_close = px.bar(
            closest, x="lead_margin", y="constituency_name", orientation="h",
            color="party", color_discrete_map=PARTY_COLORS, title="10 Closest Contests",
        )
        fig_close.update_layout(yaxis={"categoryorder": "total descending"})
        st.plotly_chart(fig_close, use_container_width=True)

# ---------------------------------------------------------------- Radar
with tabs[6]:
    st.markdown("##### Party comparison radar — seats, avg vote share, avg margin (normalised)")
    radar_df = winners.groupby("party").agg(
        seats=("party", "count"),
        avg_share=("winning_pct", "mean"),
        avg_margin=("lead_margin", "mean"),
    ).reset_index()

    for col in ["seats", "avg_share", "avg_margin"]:
        max_val = radar_df[col].max() or 1
        radar_df[f"{col}_norm"] = radar_df[col] / max_val * 100

    fig_radar = go.Figure()
    for _, row in radar_df.iterrows():
        fig_radar.add_trace(go.Scatterpolar(
            r=[row["seats_norm"], row["avg_share_norm"], row["avg_margin_norm"], row["seats_norm"]],
            theta=["Seats", "Avg Vote Share", "Avg Margin", "Seats"],
            fill="toself", name=row["party"],
            line_color=PARTY_COLORS.get(row["party"], "#64748B"),
        ))
    fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])), showlegend=True)
    st.plotly_chart(fig_radar, use_container_width=True)
