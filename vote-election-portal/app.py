"""
app.py
Entry point for the VOTE Election Results Publishing Portal.

Run with:  streamlit run app.py
"""

import streamlit as st

from config import APP_NAME, APP_TAGLINE, APP_ICON, CURRENT_ELECTION_YEAR
import database as db
import auth
import utils

# ----------------------------------------------------------------------------
# Page configuration (must be the first Streamlit call)
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title=f"{APP_NAME} | {APP_TAGLINE}",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# Bootstrap: database + sample data (idempotent — only runs once)
# ----------------------------------------------------------------------------
db.init_db()
db.generate_sample_data()

auth.init_session_state()
utils.load_css()

# ----------------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------------
utils.sidebar_brand()

theme_choice = st.sidebar.radio("Theme", ["☀️ Light", "🌙 Dark"], horizontal=True, label_visibility="collapsed")
if theme_choice == "🌙 Dark":
    st.markdown(
        """<style>
            .stApp { background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%) !important; }
            .vote-glass-card, .vote-kpi-card, .vote-banner { background: rgba(30,41,59,0.75) !important; color: #F1F5F9 !important; }
            .vote-kpi-value, .vote-kpi-label { color: #F1F5F9 !important; }
            [data-testid="stSidebar"] { background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%) !important; }
        </style>""",
        unsafe_allow_html=True,
    )

auth.render_login_widget()

st.sidebar.markdown("---")
st.sidebar.caption(f"📅 Election Year: **{CURRENT_ELECTION_YEAR}**")
st.sidebar.caption("Use the page list above to navigate the portal.")
st.sidebar.markdown("---")
st.sidebar.caption("⚠️ Demo project with fictional sample data — for evaluation only.")

# ----------------------------------------------------------------------------
# Main landing content
# ----------------------------------------------------------------------------
utils.header_banner("Live election dashboard — fictional sample data for demonstration")

news_df = db.get_news_df()
utils.news_ticker(news_df["headline"].tolist()[:6] if not news_df.empty else [])

kpis = db.get_kpis(CURRENT_ELECTION_YEAR)

st.markdown("### 🏛️ Election Snapshot")
utils.kpi_row([
    {"label": "Total Constituencies", "value": kpis["total_constituencies"], "icon": "🏛️", "color": "#0B3D91"},
    {"label": "Counting Completed", "value": f"{kpis['counting_completed']} ({kpis['counting_pct']}%)", "icon": "✅", "color": "#16A34A"},
    {"label": "Counting Ongoing", "value": kpis["counting_ongoing"], "icon": "⏳", "color": "#FFC107"},
    {"label": "Total Candidates", "value": kpis["total_candidates"], "icon": "👤", "color": "#D71920"},
])

utils.kpi_row([
    {"label": "Total Votes Polled", "value": f"{kpis['total_votes_polled']:,}", "icon": "🗳️", "color": "#0B3D91"},
    {"label": "Voter Turnout", "value": f"{kpis['voter_turnout_pct']}%", "icon": "📊", "color": "#D71920"},
    {"label": "NOTA Votes", "value": f"{kpis['nota_votes']:,}", "icon": "🚫", "color": "#64748B"},
    {"label": "Rejected Votes", "value": f"{kpis['rejected_votes']:,}", "icon": "❌", "color": "#DC2626"},
])

st.markdown("")
col1, col2 = st.columns([2, 1])
with col1:
    st.markdown(
        """
        <div class="vote-glass-card">
            <h4>👋 Welcome to the VOTE Portal</h4>
            <p>This dashboard gives you a real-time view of election results across every state,
            district, and constituency in the sample dataset. Use the navigation pages on the left to:</p>
            <ul>
                <li>📍 Track <b>live results</b> with auto-refresh, search, filters and exports</li>
                <li>📊 Explore <b>interactive analytics</b> — vote share, margins, treemaps, and more</li>
                <li>🗺️ Browse the <b>interactive state map</b></li>
                <li>🏆 Look up <b>candidate profiles</b></li>
                <li>📈 Compare this election against the <b>previous election</b></li>
                <li>📂 Download <b>CSV / Excel / PDF reports</b></li>
                <li>👨‍💼 Sign in as <b>Admin</b> to manage data</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col2:
    st.markdown("#### 📰 Latest Updates")
    if news_df.empty:
        st.info("No news yet.")
    else:
        for _, row in news_df.head(4).iterrows():
            utils.notification_banner(f"**{row['news_type']}** — {row['headline']}", kind="info")

st.markdown("---")
st.caption(
    "All data shown in this application — states, districts, constituencies, parties, "
    "candidates and votes — is synthetically generated sample data and does not represent "
    "any real election, organisation, or individual."
)
