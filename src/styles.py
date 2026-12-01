"""
styles.py — The visual layer: CSS and small reusable HTML components.

Streamlit lets us inject CSS with st.markdown(..., unsafe_allow_html=True).
All visual helpers live here so every page looks the same.
"""

import html

import streamlit as st

from src.config import COLORS as C, APP_NAME, APP_SUBTITLE


def inject_css() -> None:
    """Apply the PeoplePulse design system. Call once at the top of app.py."""
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"], .stMarkdown, .stText, button, input, textarea, select {{
    font-family: 'Inter', -apple-system, 'Segoe UI', Roboto, sans-serif;
}}
.block-container {{ padding-top: 2rem; padding-bottom: 3rem; max-width: 1280px; }}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {{ background: {C['navy']}; }}
[data-testid="stSidebar"] * {{ color: #D9E2F2; }}
[data-testid="stSidebar"] [data-testid="stPageLink"] a {{ border-radius: 8px; padding: 0.35rem 0.6rem; }}
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {{ background: {C['navy_light']}; }}
[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"],
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"][aria-current="page"] {{
    background: {C['navy_light']}; box-shadow: inset 3px 0 0 {C['teal']};
}}
[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"] * {{ color: #FFFFFF; font-weight: 600; }}
.pp-side-section {{ font-size: 0.7rem; font-weight: 600; letter-spacing: 0.09em; text-transform: uppercase;
                   color: #7F93B5 !important; margin: 1rem 0 0.2rem 0.6rem; }}

.pp-brand {{ padding: 0.25rem 0 1rem 0; border-bottom: 1px solid {C['navy_light']}; margin-bottom: 0.75rem; }}
.pp-brand-name {{ font-size: 1.35rem; font-weight: 700; color: #FFFFFF !important; letter-spacing: -0.01em; }}
.pp-brand-name span {{ color: {C['teal']} !important; }}
.pp-brand-sub {{ font-size: 0.78rem; color: #9FB0CC !important; margin-top: 2px; }}
.pp-side-note {{ font-size: 0.75rem; color: #8FA1C0 !important; line-height: 1.45; margin-top: 1rem; }}

/* ---------- Page header ---------- */
.pp-header {{ margin-bottom: 1.5rem; }}
.pp-eyebrow {{ font-size: 0.75rem; font-weight: 600; letter-spacing: 0.08em;
              text-transform: uppercase; color: {C['teal']}; }}
.pp-title {{ font-size: 1.9rem; font-weight: 700; color: {C['text']}; margin: 0.15rem 0 0.35rem 0;
            letter-spacing: -0.02em; }}
.pp-subtitle {{ font-size: 0.98rem; color: {C['muted']}; max-width: 820px; line-height: 1.55; }}

/* ---------- KPI cards ---------- */
.pp-kpi {{ background: {C['white']}; border: 1px solid {C['border']}; border-radius: 12px;
          padding: 1rem 1.15rem; height: 100%; border-top: 3px solid {C['teal']}; }}
.pp-kpi-label {{ font-size: 0.8rem; font-weight: 500; color: {C['muted']}; }}
.pp-kpi-value {{ font-size: 1.7rem; font-weight: 700; color: {C['text']}; margin-top: 0.2rem;
                letter-spacing: -0.02em; }}
.pp-kpi-note {{ font-size: 0.78rem; color: {C['muted']}; margin-top: 0.15rem; }}

/* ---------- Section titles ---------- */
.pp-section {{ font-size: 1.1rem; font-weight: 600; color: {C['text']}; margin: 1.6rem 0 0.2rem 0; }}
.pp-section-sub {{ font-size: 0.88rem; color: {C['muted']}; margin-bottom: 0.6rem; }}

/* ---------- Cards ---------- */
.pp-card {{ background: {C['white']}; border: 1px solid {C['border']}; border-radius: 12px;
           padding: 1.1rem 1.25rem; margin-bottom: 0.9rem; }}
.pp-card h4 {{ margin: 0 0 0.4rem 0; font-size: 1rem; color: {C['text']}; }}
.pp-card p, .pp-card li {{ font-size: 0.9rem; color: {C['text']}; line-height: 1.55; }}
.pp-card-accent {{ border-left: 4px solid {C['teal']}; }}
.pp-card-green  {{ border-left: 4px solid {C['green']}; }}
.pp-card-amber  {{ border-left: 4px solid {C['amber']}; }}
.pp-card-red    {{ border-left: 4px solid {C['red']}; }}
.pp-muted {{ color: {C['muted']} !important; font-size: 0.85rem; }}

/* ---------- Badges ---------- */
.pp-badge {{ display: inline-block; padding: 0.3rem 0.75rem; border-radius: 999px;
            font-size: 0.82rem; font-weight: 600; }}
.pp-badge-green {{ background: #E3F4EA; color: #1E7A44; }}
.pp-badge-amber {{ background: #FDF3D7; color: #8A6400; }}
.pp-badge-red   {{ background: #FBE4E4; color: #A62F2F; }}
.pp-badge-teal  {{ background: #DDF3F2; color: #0B6E6C; }}

/* ---------- Streamlit widgets ---------- */
[data-testid="stPlotlyChart"] {{ background: {C['white']}; border: 1px solid {C['border']};
                                border-radius: 12px; padding: 0.5rem; }}
[data-testid="stExpander"] {{ background: {C['white']}; border-radius: 12px; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 0.25rem; }}
.stTabs [data-baseweb="tab"] {{ font-weight: 500; }}
div[data-testid="stForm"] {{ background: {C['white']}; border: 1px solid {C['border']};
                            border-radius: 12px; }}
</style>
""",
        unsafe_allow_html=True,
    )


def sidebar_brand() -> None:
    st.markdown(
        f"""
<div class="pp-brand">
  <div class="pp-brand-name">People<span>Pulse</span></div>
  <div class="pp-brand-sub">{APP_SUBTITLE}</div>
</div>
""",
        unsafe_allow_html=True,
    )


def sidebar_section(name: str) -> None:
    st.markdown(f'<div class="pp-side-section">{html.escape(name)}</div>', unsafe_allow_html=True)


def sidebar_note() -> None:
    st.markdown(
        """
<div class="pp-side-note">
Academic decision-support prototype built on the public IBM HR Analytics
sample dataset (Kaggle). Not real employee records. Model estimates are
not certainties.
</div>
""",
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str, eyebrow: str = APP_NAME) -> None:
    st.markdown(
        f"""
<div class="pp-header">
  <div class="pp-eyebrow">{html.escape(eyebrow)}</div>
  <div class="pp-title">{html.escape(title)}</div>
  <div class="pp-subtitle">{html.escape(subtitle)}</div>
</div>
""",
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, note: str = "", accent: str = "teal") -> None:
    st.markdown(
        f"""
<div class="pp-kpi" style="border-top-color:{C.get(accent, C['teal'])}">
  <div class="pp-kpi-label">{html.escape(label)}</div>
  <div class="pp-kpi-value">{html.escape(value)}</div>
  <div class="pp-kpi-note">{html.escape(note)}</div>
</div>
""",
        unsafe_allow_html=True,
    )


def section(title: str, subtitle: str = "") -> None:
    sub = f'<div class="pp-section-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(f'<div class="pp-section">{html.escape(title)}</div>{sub}',
                unsafe_allow_html=True)


def card(title: str, body_html: str, tone: str = "accent") -> None:
    """A white card. body_html may contain simple HTML (<p>, <ul>, <b>)."""
    st.markdown(
        f'<div class="pp-card pp-card-{tone}"><h4>{html.escape(title)}</h4>{body_html}</div>',
        unsafe_allow_html=True,
    )


def badge(text: str, tone: str = "teal") -> str:
    return f'<span class="pp-badge pp-badge-{tone}">{html.escape(text)}</span>'
