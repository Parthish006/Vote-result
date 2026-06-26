"""
pages/7_News_and_Insights.py
Live news ticker, breaking-news banner, press releases, EC-style notifications,
and rule-based AI insights generated from the current results.
"""

import streamlit as st

import database as db
import utils
import auth
from config import CURRENT_ELECTION_YEAR

st.set_page_config(page_title="News & Insights | VOTE", page_icon="📰", layout="wide")
utils.load_css()
auth.init_session_state()
utils.sidebar_brand()
auth.render_login_widget()

utils.header_banner("News & AI Insights")

news_df = db.get_news_df()
utils.news_ticker(news_df["headline"].tolist()[:8] if not news_df.empty else [])

col1, col2 = st.columns([1.4, 1])

with col1:
    st.markdown("### 📰 Press Releases & Notifications")
    if news_df.empty:
        st.info("No news yet.")
    else:
        for _, row in news_df.iterrows():
            kind = "warning" if row["news_type"] == "Notification" else (
                "success" if row["news_type"] == "Press Release" else "info"
            )
            utils.notification_banner(
                f"**{row['news_type']}** — {row['headline']}<br><span style='font-size:12.5px;color:#64748B;'>{row['created_at'][:16].replace('T',' ')}</span>",
                kind=kind,
            )

with col2:
    st.markdown("### 🤖 AI Insights")
    results_df = db.get_results_df(CURRENT_ELECTION_YEAR)
    winners_df = db.get_constituency_summary_df(CURRENT_ELECTION_YEAR)
    if not winners_df.empty:
        for insight in utils.generate_insights(results_df, winners_df):
            st.markdown(f"- {insight}")
    else:
        st.info("Not enough data to generate insights yet.")

st.markdown("---")
if auth.has_permission("can_edit"):
    st.markdown("### ✍️ Publish a News Update")
    with st.form("news_form"):
        headline = st.text_input("Headline")
        body = st.text_area("Body")
        news_type = st.selectbox("Type", ["Update", "Press Release", "Notification"])
        submitted = st.form_submit_button("Publish")
        if submitted and headline:
            db.add_news(headline, body, news_type)
            db.add_log(st.session_state.username, f"Published news: {headline}")
            st.success("News item published.")
            st.rerun()
else:
    st.caption("Sign in as Admin or Returning Officer to publish news updates.")
