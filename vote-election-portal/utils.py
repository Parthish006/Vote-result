"""
utils.py
Shared helpers: CSV/Excel/PDF export, styled KPI cards, simple AI-style insights,
and small UI utilities reused across pages.
"""

import io
import base64

import pandas as pd
import streamlit as st

from config import (
    COLOR_PRIMARY, COLOR_SECONDARY, COLOR_ACCENT, COLOR_SUCCESS,
    COLOR_TEXT_MUTED, LOGO_PATH, APP_NAME, APP_TAGLINE,
)


# ----------------------------------------------------------------------------
# Export helpers
# ----------------------------------------------------------------------------

def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def to_excel_bytes(df: pd.DataFrame, sheet_name="Results") -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name)
    return buffer.getvalue()


def to_pdf_bytes(df: pd.DataFrame, title="Election Report") -> bytes:
    """Builds a simple tabular PDF report. Falls back gracefully if fpdf2 is missing."""
    try:
        from fpdf import FPDF
    except ImportError:
        # Minimal fallback: a plain-text "PDF-like" byte stream is not a real PDF,
        # so we raise a clear error the UI can catch and explain to the user.
        raise RuntimeError("The 'fpdf2' package is required for PDF export. Install it via requirements.txt.")

    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, title, ln=True)
    pdf.set_font("Helvetica", "", 8)

    cols = list(df.columns)[:8]  # keep wide tables printable
    col_width = (pdf.w - 20) / max(len(cols), 1)

    pdf.set_font("Helvetica", "B", 8)
    for col in cols:
        pdf.cell(col_width, 7, str(col)[:18], border=1)
    pdf.ln()

    pdf.set_font("Helvetica", "", 7)
    max_rows = min(len(df), 500)  # cap for a reasonably sized PDF
    for _, row in df.head(max_rows).iterrows():
        for col in cols:
            pdf.cell(col_width, 6, str(row[col])[:18], border=1)
        pdf.ln()

    return bytes(pdf.output(dest="S"))


def export_buttons(df: pd.DataFrame, filename_prefix: str, pdf_title="Election Report"):
    """Renders CSV / Excel / PDF download buttons for a dataframe."""
    col1, col2, col3 = st.columns(3)
    with col1:
        st.download_button(
            "⬇️ CSV", data=to_csv_bytes(df),
            file_name=f"{filename_prefix}.csv", mime="text/csv",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            "⬇️ Excel", data=to_excel_bytes(df),
            file_name=f"{filename_prefix}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with col3:
        try:
            pdf_bytes = to_pdf_bytes(df, title=pdf_title)
            st.download_button(
                "⬇️ PDF", data=pdf_bytes,
                file_name=f"{filename_prefix}.pdf", mime="application/pdf",
                use_container_width=True,
            )
        except RuntimeError as e:
            st.caption(f"PDF export unavailable: {e}")


# ----------------------------------------------------------------------------
# Styled UI components
# ----------------------------------------------------------------------------

def load_css():
    from config import CSS_PATH
    try:
        with open(CSS_PATH) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass


def render_logo_b64():
    try:
        with open(LOGO_PATH, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except FileNotFoundError:
        return None


def sidebar_brand():
    b64 = render_logo_b64()
    if b64:
        st.sidebar.markdown(
            f"""<div style="text-align:center; padding: 8px 0 4px 0;">
                  <img src="data:image/png;base64,{b64}" width="84"/>
               </div>""",
            unsafe_allow_html=True,
        )
    st.sidebar.markdown(
        f"""<div style="text-align:center; line-height:1.1; margin-bottom: 10px;">
              <div style="font-size:22px; font-weight:800; color:{COLOR_PRIMARY};">{APP_NAME}</div>
              <div style="font-size:12px; color:{COLOR_TEXT_MUTED};">{APP_TAGLINE}</div>
           </div>""",
        unsafe_allow_html=True,
    )


def header_banner(subtitle=""):
    b64 = render_logo_b64()
    logo_html = f'<img src="data:image/png;base64,{b64}" width="56" style="margin-right:14px;"/>' if b64 else ""
    st.markdown(
        f"""
        <div class="vote-header-banner">
            {logo_html}
            <div>
                <div class="vote-header-title">{APP_NAME} — {APP_TAGLINE}</div>
                <div class="vote-header-subtitle">{subtitle}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label, value, delta=None, icon="📊", color=COLOR_PRIMARY):
    delta_html = ""
    if delta is not None:
        delta_html = f'<div class="vote-kpi-delta">{delta}</div>'
    st.markdown(
        f"""
        <div class="vote-kpi-card" style="border-top: 4px solid {color};">
            <div class="vote-kpi-icon">{icon}</div>
            <div class="vote-kpi-value">{value}</div>
            <div class="vote-kpi-label">{label}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_row(items):
    """items: list of dicts with label, value, icon, color, delta(optional)"""
    cols = st.columns(len(items))
    for col, item in zip(cols, items):
        with col:
            kpi_card(
                item["label"], item["value"],
                delta=item.get("delta"), icon=item.get("icon", "📊"),
                color=item.get("color", COLOR_PRIMARY),
            )


def notification_banner(message, kind="info"):
    kind_map = {
        "success": ("✅", COLOR_SUCCESS),
        "info": ("ℹ️", COLOR_SECONDARY),
        "warning": ("⚠️", COLOR_ACCENT),
        "danger": ("🚨", COLOR_PRIMARY),
    }
    icon, color = kind_map.get(kind, kind_map["info"])
    st.markdown(
        f"""<div class="vote-banner" style="border-left: 5px solid {color};">
              <span style="font-size:18px; margin-right:8px;">{icon}</span>{message}
           </div>""",
        unsafe_allow_html=True,
    )


def news_ticker(headlines):
    if not headlines:
        return
    ticker_text = "   •   ".join(headlines)
    st.markdown(
        f"""
        <div class="vote-ticker-wrap">
          <div class="vote-ticker-label">BREAKING</div>
          <div class="vote-ticker-track"><span>{ticker_text}</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------------
# Simple AI-style insights (rule-based, deterministic — no external API calls)
# ----------------------------------------------------------------------------

def generate_insights(results_df: pd.DataFrame, constituency_summary_df: pd.DataFrame):
    insights = []
    if constituency_summary_df.empty:
        return ["No results are available yet to generate insights."]

    top_margin_row = constituency_summary_df.sort_values("lead_margin", ascending=False).iloc[0]
    insights.append(
        f"🏆 Highest winning margin: **{top_margin_row['candidate_name']}** "
        f"({top_margin_row['party']}) in **{top_margin_row['constituency_name']}**, "
        f"leading by **{int(top_margin_row['lead_margin']):,}** votes."
    )

    closest_row = constituency_summary_df[constituency_summary_df["lead_margin"] > 0] \
        .sort_values("lead_margin", ascending=True).iloc[0]
    insights.append(
        f"🔥 Closest contest: **{closest_row['constituency_name']}** decided by just "
        f"**{int(closest_row['lead_margin']):,}** votes."
    )

    party_counts = constituency_summary_df["party"].value_counts()
    if not party_counts.empty:
        top_party = party_counts.index[0]
        insights.append(
            f"📈 Most successful party so far: **{top_party}** with "
            f"**{int(party_counts.iloc[0])}** constituencies leading or won."
        )

    turnout = (constituency_summary_df["total_votes_polled"] / constituency_summary_df["total_electors"])
    constituency_summary_df = constituency_summary_df.assign(turnout_pct=turnout * 100)
    highest_turnout = constituency_summary_df.sort_values("turnout_pct", ascending=False).iloc[0]
    lowest_turnout = constituency_summary_df.sort_values("turnout_pct", ascending=True).iloc[0]
    insights.append(
        f"🗳️ Highest turnout: **{highest_turnout['district']}** "
        f"({highest_turnout['turnout_pct']:.1f}%)."
    )
    insights.append(
        f"📉 Lowest turnout: **{lowest_turnout['district']}** "
        f"({lowest_turnout['turnout_pct']:.1f}%)."
    )

    independents = constituency_summary_df[constituency_summary_df["party"] == "Independent"]
    if not independents.empty:
        insights.append(
            f"🌟 Unexpected result: independent candidate **{independents.iloc[0]['candidate_name']}** "
            f"won **{independents.iloc[0]['constituency_name']}**."
        )

    return insights
