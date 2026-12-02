"""Antarmuka pencarian Streamlit."""
from __future__ import annotations

import base64
import html
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from src.config import FIGURES_DIR, INDEX_CUSTOM_BM25, REPORTS_DIR
from src.index_es import get_client
from src.search import CONFIGS, available_artists, rocchio_feedback, search

st.set_page_config(
    page_title="LirikSearch",
    page_icon="♫",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ARROW_UP_RIGHT_SVG = (
    '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<line x1="7" y1="17" x2="17" y2="7"></line>'
    '<polyline points="7 7 17 7 17 17"></polyline>'
    "</svg>"
)

TABS = ("Pencarian", "Evaluasi", "Tentang")

SAMPLE_QUERIES = [
    "rindu kepada ibu",
    "cinta tak sampai",
    "hujan malam",
    "pergi meninggalkanmu",
]

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --bg: #FFFFFF;
    --surface: #FFFFFF;
    --yellow: #FFFF64;
    --black: #000000;
    --pink: #FF7EB6;
    --pink-soft: #FFE5F0;
    --text-muted: #404040;
    --border-light: #D4D4D4;
    --radius-outer: 10px;
    --radius-inner: 6px;
    --font-sans: "Outfit", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    --primary-color: #000000;
}

/* Global white canvas + Outfit typography */
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], .stApp {
    background-color: var(--bg) !important;
    color: var(--black) !important;
    font-family: var(--font-sans) !important;
    accent-color: var(--black) !important;
}

/* Hide unused sidebar & keep top bar non-overlapping */
[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
}

[data-testid="stHeader"] {
    display: none !important;
}

[data-testid="stMainBlockContainer"],
.block-container {
    max-width: 100% !important;
    width: 100% !important;
    padding: 0 !important;
    margin: 0 !important;
}

.st-key-page_body {
    max-width: 980px !important;
    width: 100% !important;
    margin: 0 auto !important;
    padding: 2.25rem 1.5rem 4.5rem 1.5rem !important;
}

h1, h2, h3, h4, p, li, label, input, button {
    font-family: var(--font-sans) !important;
    color: var(--black);
}

[data-testid="stIconMaterial"],
.material-symbols-rounded,
.material-icons {
    font-family: "Material Symbols Rounded", "Material Symbols Outlined", "Material Icons" !important;
    color: var(--black) !important;
}

h1, h2, h3 {
    letter-spacing: -0.025em;
    line-height: 1.15;
    text-wrap: balance;
    font-style: normal !important;
}

/* Full-width Yellow Navbar */
.st-key-navbar {
    width: 100% !important;
    background-color: var(--yellow) !important;
    border: none !important;
    border-bottom: 2px solid var(--black) !important;
    border-radius: 0 !important;
    padding: 20px clamp(24px, 5vw, 64px) !important;
    margin: 0 !important;
}

.st-key-navbar > [data-testid="stHorizontalBlock"] {
    max-width: 1160px;
    margin: 0 auto;
    width: 100%;
    align-items: center;
}

.nav-brand {
    display: flex;
    align-items: center;
    gap: 18px;
    flex-wrap: wrap;
}

.brand-word {
    font-size: 1.65rem;
    font-weight: 900;
    letter-spacing: -0.03em;
    line-height: 1;
    color: var(--black);
}

.corpus-pill {
    display: inline-flex;
    align-items: center;
    font-size: 0.84rem;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    background-color: var(--pink);
    color: var(--black);
    padding: 5px 12px;
    border: 1.5px solid var(--black);
    border-radius: var(--radius-inner);
}

.st-key-nav_links {
    gap: 12px !important;
}

.about-intro {
    font-size: 0.98rem;
    line-height: 1.55;
    color: var(--text-muted);
    margin: 0 0 1.15rem 0;
    max-width: 68ch;
}

/* Hero search title */
.search-headline {
    font-size: 1.75rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: var(--black);
    margin: 0 0 0.85rem 0;
    text-wrap: balance;
}

/* Fix BaseWeb text input double-border & height cleanly */
[data-baseweb="input"] {
    background-color: var(--bg) !important;
    border: 2px solid var(--black) !important;
    border-radius: var(--radius-inner) !important;
    min-height: 52px !important;
    box-shadow: none !important;
    transition: box-shadow 140ms ease;
}

[data-baseweb="input"] > div,
[data-baseweb="base-input"] {
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    min-height: 48px !important;
}

[data-baseweb="input"] input {
    color: var(--black) !important;
    font-family: var(--font-sans) !important;
    font-size: 1.02rem !important;
    font-weight: 500 !important;
    padding: 10px 14px !important;
}

[data-baseweb="input"] input::placeholder {
    color: #595959 !important;
    opacity: 1 !important;
}

[data-baseweb="input"]:focus-within {
    box-shadow: 0 0 0 3px var(--yellow) !important;
}

[data-testid="InputInstructions"] {
    display: none !important;
}

/* Selectbox & Popover dropdowns */
[data-baseweb="select"] > div {
    background-color: var(--bg) !important;
    border: 1.5px solid var(--black) !important;
    border-radius: var(--radius-inner) !important;
    color: var(--black) !important;
    min-height: 42px !important;
}

[data-baseweb="popover"],
[role="listbox"] {
    background-color: var(--bg) !important;
    border: 1.5px solid var(--black) !important;
    border-radius: var(--radius-inner) !important;
}

[role="option"] {
    background-color: var(--bg) !important;
    color: var(--black) !important;
}

[role="option"]:hover,
[role="option"][aria-selected="true"] {
    background-color: var(--yellow) !important;
    color: var(--black) !important;
}

/* Eliminate ALL Streamlit orange/red (#FF4B4B) from sliders, toggles, checkboxes */
[data-testid="stSlider"] [data-baseweb="slider"] > div > div {
    background: #D4D4D4 !important;
    height: 4px !important;
    border-radius: 2px !important;
}

[data-testid="stSlider"] [data-baseweb="slider"] > div > div > div:not([role="slider"]) {
    background: transparent !important;
}

[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {
    background-color: var(--pink) !important;
    border: 2px solid var(--black) !important;
    width: 18px !important;
    height: 18px !important;
    box-shadow: none !important;
    transition: transform 120ms ease, background-color 120ms ease;
}

[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"]:hover,
[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"]:focus {
    background-color: var(--yellow) !important;
    transform: scale(1.1);
}

[data-testid="stSliderThumbValue"],
[data-testid="stSliderTickBarMin"],
[data-testid="stSliderTickBarMax"] {
    color: var(--black) !important;
    font-weight: 700 !important;
    font-variant-numeric: tabular-nums !important;
    background: transparent !important;
}

/* Toggle & Checkbox overrides (no red/orange, separate ToggleTrack from Label) */
[data-baseweb="checkbox"] > span:first-of-type {
    border: 1.5px solid var(--black) !important;
    background-color: var(--bg) !important;
    border-radius: 3px !important;
    box-shadow: none !important;
}

[data-baseweb="checkbox"]:has(input:checked) > span:first-of-type {
    background-color: var(--yellow) !important;
    border-color: var(--black) !important;
    background-image: url("data:image/svg+xml,%3Csvg width='17' height='13' viewBox='0 0 17 13' fill='none' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M6.50002 12.6L0.400024 6.60002L2.60002 4.40002L6.50002 8.40002L13.9 0.900024L16.1 3.10002L6.50002 12.6Z' fill='%23000000'/%3E%3C/svg%3E") !important;
}

[data-baseweb="checkbox"] > div:not(:has([data-testid="stWidgetLabel"])) {
    border: 1.5px solid var(--black) !important;
    background-color: var(--bg) !important;
    box-shadow: none !important;
}

[data-baseweb="checkbox"]:has(input:checked) > div:not(:has([data-testid="stWidgetLabel"])) {
    background-color: var(--yellow) !important;
    border-color: var(--black) !important;
}

[data-baseweb="checkbox"] > div:not(:has([data-testid="stWidgetLabel"])) > div {
    background-color: var(--black) !important;
}

[data-testid="stWidgetLabel"] p {
    font-size: 0.85rem !important;
    font-weight: 700 !important;
    color: var(--black) !important;
}

/* Primary & Secondary CTA buttons */
button[kind="primary"],
[data-testid="stBaseButton-primary"],
[data-testid="stFormSubmitButton"] button {
    background-color: var(--yellow) !important;
    color: var(--black) !important;
    border: 2px solid var(--black) !important;
    border-radius: var(--radius-inner) !important;
    font-weight: 800 !important;
    font-size: 0.98rem !important;
    min-height: 44px !important;
    padding: 0 20px !important;
    box-shadow: none !important;
    transition: transform 120ms ease, box-shadow 140ms ease !important;
}

[data-testid="stFormSubmitButton"] button {
    min-height: 52px !important;
}

button[kind="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stFormSubmitButton"] button:hover {
    background-color: var(--yellow) !important;
    border-color: var(--black) !important;
    box-shadow: 3px 3px 0 var(--black) !important;
    transform: translate(-1px, -1px);
}

button[kind="primary"]:active,
[data-testid="stBaseButton-primary"]:active,
[data-testid="stFormSubmitButton"] button:active {
    transform: translate(0, 0);
    box-shadow: none !important;
}

button[kind="secondary"],
[data-testid="stBaseButton-secondary"] {
    background-color: var(--bg) !important;
    color: var(--black) !important;
    border: 1.5px solid var(--black) !important;
    border-radius: var(--radius-inner) !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    transition: background-color 140ms ease, box-shadow 140ms ease !important;
}

button[kind="secondary"]:hover,
[data-testid="stBaseButton-secondary"]:hover {
    background-color: var(--pink) !important;
    border-color: var(--black) !important;
    box-shadow: 2px 2px 0 var(--black) !important;
}

/* Navbar navigation buttons (placed after global button rules so size stays compact) */
.st-key-nav_links [data-testid="stBaseButton-primary"],
.st-key-nav_links [data-testid="stBaseButton-secondary"],
.st-key-nav_links button {
    min-height: 34px !important;
    height: 34px !important;
    padding: 0 14px !important;
    border-radius: var(--radius-inner) !important;
    font-size: 0.9rem !important;
    line-height: 1 !important;
    box-shadow: none !important;
}

.st-key-nav_links [data-testid="stBaseButton-primary"],
.st-key-nav_links button[kind="primary"] {
    background-color: var(--black) !important;
    border: 1.5px solid var(--black) !important;
    color: var(--yellow) !important;
    font-weight: 700 !important;
}

.st-key-nav_links [data-testid="stBaseButton-primary"] *,
.st-key-nav_links button[kind="primary"] * {
    color: var(--yellow) !important;
}

.st-key-nav_links [data-testid="stBaseButton-primary"]:hover,
.st-key-nav_links button[kind="primary"]:hover {
    background-color: var(--black) !important;
    box-shadow: none !important;
    transform: none !important;
}

.st-key-nav_links [data-testid="stBaseButton-secondary"],
.st-key-nav_links button[kind="secondary"] {
    background-color: transparent !important;
    border: 1.5px solid transparent !important;
    color: var(--black) !important;
    font-weight: 700 !important;
}

.st-key-nav_links [data-testid="stBaseButton-secondary"]:hover,
.st-key-nav_links button[kind="secondary"]:hover {
    background-color: var(--pink) !important;
    border-color: var(--black) !important;
    box-shadow: 2px 2px 0 var(--black) !important;
}

/* Search suggestion dropdown */
[data-testid="stElementContainer"]:has(iframe[height="0"]) {
    display: none !important;
    margin: 0 !important;
    padding: 0 !important;
}

.lirik-suggest-menu {
    position: fixed;
    z-index: 999999;
    background-color: var(--bg);
    border: 2px solid var(--black);
    border-radius: var(--radius-inner);
    box-shadow: 4px 4px 0 var(--black);
    padding: 6px 0;
    display: none;
    font-family: var(--font-sans);
}

.lirik-suggest-header {
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--text-muted);
    padding: 6px 14px 4px 14px;
}

.lirik-suggest-item {
    display: flex;
    align-items: center;
    gap: 10px;
    width: 100%;
    padding: 9px 14px;
    border: none;
    background: transparent;
    text-align: left;
    font-family: var(--font-sans);
    font-size: 0.95rem;
    font-weight: 600;
    color: var(--black);
    cursor: pointer;
    transition: background-color 110ms ease;
}

.lirik-suggest-item:hover,
.lirik-suggest-item.is-active {
    background-color: var(--yellow);
    box-shadow: inset 4px 0 0 var(--pink);
}

.lirik-suggest-icon {
    display: inline-flex;
    color: var(--text-muted);
    flex-shrink: 0;
}

/* Results summary bar */
.results-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    padding: 0.9rem 0 0.75rem 0;
    border-top: 1.5px solid var(--black);
    border-bottom: 1.5px solid var(--black);
    margin: 1rem 0 1rem 0;
    font-variant-numeric: tabular-nums;
}

.results-count {
    font-size: 1rem;
    font-weight: 800;
    color: var(--black);
}

.results-query-chip {
    font-family: var(--font-mono) !important;
    font-size: 0.85rem;
    background-color: var(--yellow);
    border: 1.5px solid var(--black);
    padding: 2px 8px;
}

.results-badges {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
}

.model-tag {
    font-size: 0.82rem;
    font-weight: 700;
    color: var(--black);
    padding: 3px 10px;
    border: 1.5px solid var(--black);
    border-radius: 4px;
    background-color: var(--bg);
}

.pink-tag {
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--black);
    padding: 3px 10px;
    border: 1.5px solid var(--black);
    border-radius: 4px;
    background-color: var(--pink);
}

/* Result Cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--surface) !important;
    border: 2px solid var(--black) !important;
    border-radius: var(--radius-outer) !important;
    padding: 16px 20px !important;
    margin-bottom: 0.85rem !important;
    transition: box-shadow 140ms ease, transform 140ms ease !important;
}

[data-testid="stVerticalBlockBorderWrapper"]:hover {
    box-shadow: 4px 4px 0 var(--pink) !important;
}

.card-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
    margin-bottom: 10px;
}

.card-identity {
    display: flex;
    align-items: flex-start;
    gap: 14px;
    min-width: 0;
}

.rank-box {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 36px;
    height: 36px;
    flex-shrink: 0;
    font-weight: 800;
    font-size: 0.95rem;
    font-variant-numeric: tabular-nums;
    border: 1.5px solid var(--black);
    border-radius: 0px;
    background-color: var(--bg);
    color: var(--black);
}

.rank-box.is-top {
    background-color: var(--yellow);
}

.result-title {
    font-size: 1.18rem;
    font-weight: 800;
    line-height: 1.25;
    letter-spacing: -0.015em;
    color: var(--black);
    text-wrap: balance;
    margin: 0 0 6px 0;
}

.result-meta {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
}

.artist-tag {
    display: inline-block;
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--black);
    background-color: var(--pink);
    border: 1.5px solid var(--black);
    padding: 1px 8px;
    border-radius: 0px;
}

.result-doc-id {
    font-family: var(--font-mono) !important;
    font-size: 0.78rem;
    color: var(--text-muted);
}

.score-cell {
    text-align: right;
    flex-shrink: 0;
    font-variant-numeric: tabular-nums;
}

.score-value {
    font-family: var(--font-mono) !important;
    font-size: 0.95rem;
    font-weight: 600;
    color: var(--black);
    display: block;
}

.score-caption {
    font-size: 0.7rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--text-muted);
}

.result-snippet {
    font-size: 0.96rem;
    line-height: 1.65;
    color: var(--black);
    margin: 6px 0 8px 0;
    padding-left: 50px;
}

.result-snippet mark {
    background-color: var(--yellow);
    color: var(--black);
    font-weight: 700;
    padding: 1px 4px;
    border-radius: 0px;
}

.card-link-wrap {
    display: flex;
    justify-content: flex-end;
    align-items: center;
    height: 100%;
}

.result-link {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 0.85rem;
    font-weight: 700;
    color: var(--black) !important;
    text-decoration: underline;
    text-decoration-color: var(--pink);
    text-decoration-thickness: 2px;
    text-underline-offset: 3px;
    padding: 2px 4px;
    transition: background-color 140ms ease;
}

.result-link:hover {
    background-color: var(--pink-soft);
}

/* Rocchio Panel */
.rocchio-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    padding: 12px 16px;
    border: 2px solid var(--black);
    border-top: 5px solid var(--pink);
    border-radius: var(--radius-outer);
    margin: 1.5rem 0 0.75rem 0;
    background-color: var(--bg);
}

.rocchio-title {
    font-size: 1.1rem;
    font-weight: 800;
    color: var(--black);
    margin: 0;
}

.rocchio-count {
    font-size: 0.82rem;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    background-color: var(--yellow);
    border: 1.5px solid var(--black);
    padding: 3px 10px;
    border-radius: 4px;
}

/* Expanders */
[data-testid="stExpander"] {
    border: 1.5px solid var(--black) !important;
    border-radius: var(--radius-outer) !important;
    background-color: var(--bg) !important;
    margin-top: 0.75rem !important;
}

[data-testid="stExpander"] summary {
    font-weight: 700 !important;
    color: var(--black) !important;
}

[data-testid="stExpander"] summary:hover {
    background-color: var(--pink-soft) !important;
}

.mono-token {
    font-family: var(--font-mono) !important;
    font-size: 0.84rem;
    background-color: var(--pink-soft);
    border: 1px solid var(--black);
    color: var(--black);
    padding: 1px 6px;
}

.section-heading {
    font-size: 1.25rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 1.25rem 0 0.85rem 0;
    padding-bottom: 0.35rem;
    border-bottom: 3px solid var(--yellow);
    display: inline-block;
}

/* Evaluasi KPI cards */
.eval-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 12px;
    margin-bottom: 1.25rem;
}

.eval-card {
    border: 2px solid var(--black);
    border-radius: var(--radius-outer);
    padding: 16px;
    background-color: var(--bg);
}

.eval-card.is-best {
    background-color: var(--yellow);
}

.eval-model-name {
    font-size: 0.85rem;
    font-weight: 800;
    margin-bottom: 10px;
    color: var(--black);
}

.eval-metric-row {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    font-variant-numeric: tabular-nums;
    margin-top: 4px;
}

.eval-metric-label {
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--text-muted);
}

.eval-metric-val {
    font-family: var(--font-mono) !important;
    font-size: 1.05rem;
    font-weight: 700;
    color: var(--black);
}

/* Dataframes & Images */
[data-testid="stDataFrame"] {
    border: 1.5px solid var(--black) !important;
    border-radius: var(--radius-outer) !important;
    font-variant-numeric: tabular-nums;
}

[data-testid="stImage"] img {
    border: 2px solid var(--black);
    border-radius: var(--radius-outer);
}

.eval-chart-wrap {
    border: 2px solid var(--black);
    border-radius: var(--radius-outer);
    padding: 14px;
    background-color: var(--bg);
    margin: 1rem 0 0.5rem 0;
}

.eval-chart {
    width: 100%;
    height: auto;
    display: block;
}

/* About metadata grid */
.about-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 12px;
    margin-bottom: 1.25rem;
}

.about-cell {
    border: 2px solid var(--black);
    border-top: 5px solid var(--yellow);
    border-radius: var(--radius-outer);
    padding: 14px 16px;
    background-color: var(--bg);
}

.about-cell.accent-pink {
    border-top-color: var(--pink);
}

.about-label {
    font-size: 0.75rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--text-muted);
    margin-bottom: 4px;
}

.about-value {
    font-size: 0.98rem;
    font-weight: 700;
    color: var(--black);
}

@media (max-width: 640px) {
    .result-snippet {
        padding-left: 0;
    }
}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_resource(show_spinner=False)
def es_client():
    return get_client()


def load_corpus_count() -> int:
    try:
        return int(es_client().count(index=INDEX_CUSTOM_BM25)["count"])
    except Exception:
        return 0


def run_search(query_text: str, *, config: str, top_k: int, use_expansion: bool, artist_filter: str | None, client) -> None:
    """Execute search and persist result state."""
    with st.spinner("Mencari lirik..."):
        try:
            response = search(
                query_text,
                config=config,
                top_k=top_k,
                use_expansion=use_expansion,
                artist=artist_filter,
                client=client,
            )
            st.session_state["search_response"] = response
            st.session_state["search_query"] = query_text
            st.session_state["rocchio"] = None
        except Exception as exc:
            st.error(f"Pencarian gagal: {exc}")


def attach_search_dropdown(suggestions: list[str]) -> None:
    """Attach a standard autocomplete dropdown to the search input on focus/click."""
    payload = json.dumps(suggestions)
    components.html(
        f"""
<script>
(() => {{
    const parentWin = window.parent;
    const parentDoc = parentWin.document;
    const SUGGESTIONS = {payload};
    const MENU_ID = "lirik-suggest-menu";
    const SEARCH_SVG = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>';

    let activeIndex = -1;
    let visibleItems = [];

    function getInput() {{
        return parentDoc.querySelector(".st-key-query_input input");
    }}

    function ensureMenu() {{
        let menu = parentDoc.getElementById(MENU_ID);
        if (!menu) {{
            menu = parentDoc.createElement("div");
            menu.id = MENU_ID;
            menu.className = "lirik-suggest-menu";
            parentDoc.body.appendChild(menu);
        }}
        return menu;
    }}

    function hideMenu() {{
        const menu = parentDoc.getElementById(MENU_ID);
        if (menu) menu.style.display = "none";
        activeIndex = -1;
    }}

    function positionMenu(menu, input) {{
        const box = input.closest('[data-baseweb="input"]') || input;
        const rect = box.getBoundingClientRect();
        menu.style.top = (rect.bottom + 6) + "px";
        menu.style.left = rect.left + "px";
        menu.style.width = rect.width + "px";
    }}

    function selectValue(val) {{
        const input = getInput();
        if (!input) return;
        const setter = Object.getOwnPropertyDescriptor(
            parentWin.HTMLInputElement.prototype,
            "value"
        ).set;
        setter.call(input, val);
        input.dispatchEvent(new parentWin.Event("input", {{ bubbles: true }}));
        input.dispatchEvent(new parentWin.Event("change", {{ bubbles: true }}));
        hideMenu();
        parentWin.setTimeout(() => {{
            const btn = parentDoc.querySelector('[data-testid="stFormSubmitButton"] button');
            if (btn) btn.click();
        }}, 60);
    }}

    function renderMenu() {{
        const input = getInput();
        if (!input) {{
            hideMenu();
            return;
        }}
        const raw = (input.value || "").trim().toLowerCase();
        const exactMatch = SUGGESTIONS.some((s) => s.toLowerCase() === raw);
        visibleItems = !raw || exactMatch
            ? SUGGESTIONS.slice()
            : SUGGESTIONS.filter((s) => s.toLowerCase().includes(raw));

        const menu = ensureMenu();
        if (!visibleItems.length) {{
            hideMenu();
            return;
        }}

        menu.innerHTML = "";
        const header = parentDoc.createElement("div");
        header.className = "lirik-suggest-header";
        header.textContent = "Rekomendasi Pencarian";
        menu.appendChild(header);

        visibleItems.forEach((text, idx) => {{
            const btn = parentDoc.createElement("button");
            btn.type = "button";
            btn.className = "lirik-suggest-item" + (idx === activeIndex ? " is-active" : "");
            btn.innerHTML = '<span class="lirik-suggest-icon">' + SEARCH_SVG + '</span><span></span>';
            btn.querySelector("span:last-child").textContent = text;
            btn.addEventListener("mousedown", (e) => {{
                e.preventDefault();
                selectValue(text);
            }});
            menu.appendChild(btn);
        }});

        positionMenu(menu, input);
        menu.style.display = "block";
    }}

    function bindInput() {{
        const input = getInput();
        if (!input || input.dataset.lirikSuggestBound === "1") return;
        input.dataset.lirikSuggestBound = "1";
        input.setAttribute("autocomplete", "off");

        input.addEventListener("focus", () => {{
            activeIndex = -1;
            renderMenu();
        }});
        input.addEventListener("click", () => {{
            renderMenu();
        }});
        input.addEventListener("input", () => {{
            activeIndex = -1;
            renderMenu();
        }});
        input.addEventListener("blur", () => {{
            parentWin.setTimeout(hideMenu, 140);
        }});
        input.addEventListener("keydown", (e) => {{
            const menu = parentDoc.getElementById(MENU_ID);
            const isOpen = menu && menu.style.display === "block";
            if (!isOpen) return;
            if (e.key === "ArrowDown") {{
                e.preventDefault();
                activeIndex = (activeIndex + 1) % visibleItems.length;
                renderMenu();
            }} else if (e.key === "ArrowUp") {{
                e.preventDefault();
                activeIndex = (activeIndex - 1 + visibleItems.length) % visibleItems.length;
                renderMenu();
            }} else if (e.key === "Enter" && activeIndex >= 0 && visibleItems[activeIndex]) {{
                e.preventDefault();
                e.stopPropagation();
                selectValue(visibleItems[activeIndex]);
            }} else if (e.key === "Enter" || e.key === "Escape") {{
                hideMenu();
            }}
        }});
    }}

    if (!parentWin.__lirikSuggestInit) {{
        parentWin.__lirikSuggestInit = true;
        const observer = new MutationObserver(() => {{
            bindInput();
            if (!getInput()) hideMenu();
        }});
        observer.observe(parentDoc.body, {{ childList: true, subtree: true }});
        parentWin.addEventListener("resize", () => {{
            const menu = parentDoc.getElementById(MENU_ID);
            const input = getInput();
            if (menu && menu.style.display === "block" && input) {{
                positionMenu(menu, input);
            }}
        }});
        parentWin.addEventListener("scroll", () => {{
            const menu = parentDoc.getElementById(MENU_ID);
            const input = getInput();
            if (menu && menu.style.display === "block" && input) {{
                positionMenu(menu, input);
            }}
        }}, true);
    }}

    bindInput();
}})();
</script>
""",
        height=0,
    )


def render_result(item: dict, rank: int, *, feedback: bool = False, prefix: str = "") -> None:
    title = html.escape(str(item.get("title", "")))
    artist = html.escape(str(item.get("artist", "")))
    doc_id = html.escape(str(item.get("doc_id", "")))
    url = html.escape(str(item.get("url", "")), quote=True)
    snippet = item.get("snippet", "")
    score = float(item.get("score", 0.0))
    rank_class = "rank-box is-top" if rank == 1 else "rank-box"

    with st.container(border=True):
        st.markdown(
            f'<div class="card-top">'
            f'<div class="card-identity">'
            f'<div class="{rank_class}">{rank:02d}</div>'
            f'<div>'
            f'<div class="result-title">{title}</div>'
            f'<div class="result-meta">'
            f'<span class="artist-tag">{artist}</span>'
            f'<span class="result-doc-id">{doc_id}</span>'
            f'</div>'
            f'</div>'
            f'</div>'
            f'<div class="score-cell">'
            f'<span class="score-value">{score:.4f}</span>'
            f'<span class="score-caption">Skor</span>'
            f'</div>'
            f'</div>'
            f'<div class="result-snippet">{snippet}</div>',
            unsafe_allow_html=True,
        )

        left_col, right_col = st.columns([0.7, 0.3], vertical_alignment="center")
        with left_col:
            if feedback:
                st.checkbox("Tandai relevan untuk Rocchio", key=f"{prefix}_rel_{item['doc_id']}")
        with right_col:
            if url:
                st.markdown(
                    f'<div class="card-link-wrap">'
                    f'<a class="result-link" href="{url}" target="_blank" rel="noopener noreferrer">'
                    f"Buka sumber {ARROW_UP_RIGHT_SVG}</a>"
                    f"</div>",
                    unsafe_allow_html=True,
                )


try:
    client = es_client()
    corpus_count = load_corpus_count()
except Exception as exc:
    st.error(f"Elasticsearch belum siap: {exc}")
    st.stop()

st.session_state.setdefault("active_tab", TABS[0])
st.session_state.setdefault("saved_query", "")
st.session_state.setdefault("saved_config", next(iter(CONFIGS)))
st.session_state.setdefault("saved_artist", "Semua artis")
st.session_state.setdefault("saved_top_k", 10)
st.session_state.setdefault("saved_use_expansion", False)

with st.container(key="navbar"):
    nav_left, nav_right = st.columns([0.52, 0.48], vertical_alignment="center")
    with nav_left:
        st.markdown(
            f'<div class="nav-brand">'
            f'<span class="brand-word">LIRIKSEARCH</span>'
            f'<span class="corpus-pill">{corpus_count:,} Lagu Terindeks</span>'
            f"</div>",
            unsafe_allow_html=True,
        )
    with nav_right:
        with st.container(
            key="nav_links",
            horizontal=True,
            horizontal_alignment="right",
            vertical_alignment="center",
            gap="medium",
        ):
            for tab_name in TABS:
                is_active = st.session_state["active_tab"] == tab_name
                if st.button(
                    tab_name,
                    key=f"nav_{tab_name}",
                    type="primary" if is_active else "secondary",
                ):
                    st.session_state["active_tab"] = tab_name
                    st.rerun()

active_tab = st.session_state["active_tab"]

with st.container(key="page_body"):
    if active_tab == "Pencarian":
        st.markdown('<h1 class="search-headline">Temukan lagu dari potongan lirik.</h1>', unsafe_allow_html=True)

        if "query_input" not in st.session_state and st.session_state.get("saved_query"):
            st.session_state["query_input"] = st.session_state["saved_query"]

        with st.form("search_form", clear_on_submit=False, border=False):
            input_col, cta_col = st.columns([0.81, 0.19], vertical_alignment="center")
            with input_col:
                query = st.text_input(
                    "Query pencarian",
                    key="query_input",
                    placeholder="Ketik potongan lirik atau judul lagu: rindu kepada ibu, cinta tak sampai",
                    label_visibility="collapsed",
                )
            with cta_col:
                submitted = st.form_submit_button("Cari Lirik", type="primary", width="stretch")

        attach_search_dropdown(SAMPLE_QUERIES)
        st.session_state["saved_query"] = query

        artists = ["Semua artis"]
        try:
            artists += available_artists(client)
        except Exception:
            pass

        config_keys = list(CONFIGS.keys())
        saved_config = st.session_state["saved_config"]
        config_idx = config_keys.index(saved_config) if saved_config in config_keys else 0
        saved_artist = st.session_state["saved_artist"]
        artist_idx = artists.index(saved_artist) if saved_artist in artists else 0

        ctrl_model, ctrl_artist, ctrl_topk, ctrl_exp = st.columns([0.34, 0.28, 0.20, 0.18], vertical_alignment="center")
        with ctrl_model:
            config = st.selectbox(
                "Model retrieval",
                options=config_keys,
                index=config_idx,
                format_func=lambda k: CONFIGS[k]["label"],
            )
        with ctrl_artist:
            artist = st.selectbox("Filter artis", options=artists, index=artist_idx)
        with ctrl_topk:
            top_k = st.slider("Jumlah hasil", 5, 30, int(st.session_state["saved_top_k"]))
        with ctrl_exp:
            use_expansion = st.toggle("Sinonim", value=bool(st.session_state["saved_use_expansion"]))

        st.session_state["saved_config"] = config
        st.session_state["saved_artist"] = artist
        st.session_state["saved_top_k"] = top_k
        st.session_state["saved_use_expansion"] = use_expansion

        artist_filter = None if artist == "Semua artis" else artist

        if submitted:
            cleaned_query = query.strip()
            if not cleaned_query:
                st.warning("Masukkan potongan lirik atau kata kunci terlebih dahulu.")
            else:
                st.session_state["saved_query"] = cleaned_query
                run_search(
                    cleaned_query,
                    config=config,
                    top_k=top_k,
                    use_expansion=use_expansion,
                    artist_filter=artist_filter,
                    client=client,
                )

        response = st.session_state.get("search_response")
        if response:
            active_query = html.escape(st.session_state.get("search_query", ""))
            model_label = html.escape(CONFIGS[response["config"]]["label"])
            expansion_badge = '<span class="pink-tag">Sinonim Aktif</span>' if response.get("expansion") else ""

            st.markdown(
                f'<div class="results-header">'
                f'<div class="results-count">{len(response["results"])} hasil untuk '
                f'<span class="results-query-chip">{active_query}</span></div>'
                f'<div class="results-badges">'
                f"{expansion_badge}"
                f'<span class="model-tag">{model_label}</span>'
                f"</div>"
                f"</div>",
                unsafe_allow_html=True,
            )

            if response.get("expansion"):
                with st.expander("Detail ekspansi sinonim"):
                    st.markdown(
                        f"Query akhir: <span class='mono-token'>{html.escape(response['query_used'])}</span>",
                        unsafe_allow_html=True,
                    )
                    for detail in response["expansion"]:
                        added_tokens = " ".join(
                            f"<span class='mono-token'>{html.escape(term)}</span>"
                            for term in detail["added"]
                        )
                        st.markdown(
                            f"<span class='mono-token'>{html.escape(detail['term'])}</span> → {added_tokens}",
                            unsafe_allow_html=True,
                        )

            if not response["results"]:
                st.info("Tidak ada lirik yang cocok dengan query dan filter saat ini.")
            else:
                for rank, item in enumerate(response["results"], start=1):
                    render_result(item, rank, feedback=True, prefix="initial")

                if config != "bm25_baseline":
                    selected_ids = [
                        it["doc_id"]
                        for it in response["results"]
                        if st.session_state.get(f"initial_rel_{it['doc_id']}", False)
                    ]
                    st.markdown(
                        f'<div class="rocchio-header">'
                        f'<div class="rocchio-title">Umpan Balik Relevansi Rocchio</div>'
                        f'<div class="rocchio-count">{len(selected_ids)} dokumen relevan dipilih</div>'
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                    c1, c2, c3, c4 = st.columns([0.24, 0.24, 0.24, 0.28], vertical_alignment="bottom")
                    alpha = c1.slider("α (query awal)", 0.0, 2.0, 1.0, 0.05)
                    beta = c2.slider("β (relevan)", 0.0, 2.0, 0.75, 0.05)
                    gamma = c3.slider("γ (non-relevan)", 0.0, 1.0, 0.15, 0.05)
                    apply_rocchio = c4.button("Perbarui Peringkat", type="primary", width="stretch")

                    if apply_rocchio:
                        if not selected_ids:
                            st.warning("Centang minimal satu dokumen relevan di atas.")
                        else:
                            non_relevant_ids = [
                                it["doc_id"]
                                for it in response["results"]
                                if it["doc_id"] not in selected_ids
                            ][:5]
                            with st.spinner("Menghitung ulang peringkat Rocchio..."):
                                try:
                                    st.session_state["rocchio"] = rocchio_feedback(
                                        st.session_state.get("search_query", ""),
                                        selected_ids,
                                        non_relevant_ids,
                                        config=config,
                                        alpha=alpha,
                                        beta=beta,
                                        gamma=gamma,
                                        top_k=top_k,
                                        client=client,
                                    )
                                except Exception as exc:
                                    st.error(f"Gagal menerapkan Rocchio: {exc}")

                    rocchio = st.session_state.get("rocchio")
                    if rocchio:
                        st.markdown('<div class="section-heading">Hasil Setelah Rocchio</div>', unsafe_allow_html=True)
                        st.dataframe(
                            pd.DataFrame(rocchio["query_terms"]),
                            width="stretch",
                            hide_index=True,
                            column_config={
                                "term": "Term",
                                "weight": st.column_config.NumberColumn("Bobot", format="%.4f"),
                            },
                        )
                        for rank, item in enumerate(rocchio["results"], start=1):
                            render_result(item, rank, prefix="rocchio")

    elif active_tab == "Evaluasi":
        st.markdown('<div class="section-heading">Evaluasi Model Retrieval</div>', unsafe_allow_html=True)
        summary_path = REPORTS_DIR / "evaluation_summary.csv"
        table_path = REPORTS_DIR / "evaluation_table.md"
        chart_path = FIGURES_DIR / "metrics_bar.png"
        if summary_path.exists():
            summary_df = pd.read_csv(summary_path)
            if "MAP@10" in summary_df.columns and "config_label" in summary_df.columns and not summary_df.empty:
                best_idx = summary_df["MAP@10"].idxmax()
                cards_html = ['<div class="eval-grid">']
                for idx, row in summary_df.iterrows():
                    card_cls = "eval-card is-best" if idx == best_idx else "eval-card"
                    label = html.escape(str(row["config_label"]))
                    map10 = float(row.get("MAP@10", 0.0))
                    p10 = float(row.get("P@10", 0.0))
                    f1 = float(row.get("F1@10", 0.0))
                    cards_html.append(
                        f'<div class="{card_cls}">'
                        f'<div class="eval-model-name">{label}</div>'
                        f'<div class="eval-metric-row"><span class="eval-metric-label">MAP@10</span><span class="eval-metric-val">{map10:.4f}</span></div>'
                        f'<div class="eval-metric-row"><span class="eval-metric-label">P@10</span><span class="eval-metric-val">{p10:.4f}</span></div>'
                        f'<div class="eval-metric-row"><span class="eval-metric-label">F1@10</span><span class="eval-metric-val">{f1:.4f}</span></div>'
                        f"</div>"
                    )
                cards_html.append("</div>")
                st.markdown("".join(cards_html), unsafe_allow_html=True)

            numeric_cols = summary_df.select_dtypes(include="number").columns
            eval_column_config = {
                col: st.column_config.NumberColumn(col, format="%.4f")
                for col in numeric_cols
            }
            st.dataframe(
                summary_df,
                width="stretch",
                hide_index=True,
                column_config=eval_column_config,
            )
            if chart_path.exists():
                chart_b64 = base64.b64encode(chart_path.read_bytes()).decode("ascii")
                st.markdown(
                    f'<div class="eval-chart-wrap">'
                    f'<img class="eval-chart" src="data:image/png;base64,{chart_b64}" '
                    f'alt="Perbandingan Kinerja Retrieval" />'
                    f"</div>",
                    unsafe_allow_html=True,
                )
            if table_path.exists():
                with st.expander("Tabel evaluasi lengkap"):
                    st.markdown(table_path.read_text(encoding="utf-8"))
        else:
            st.info("Belum ada hasil evaluasi. Jalankan `python -m src.evaluate`.")

    else:
        st.markdown('<div class="section-heading">Tentang Korpus & Sistem</div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="about-intro">Pencarian lirik lagu Indonesia berbasis BM25, LM Dirichlet, ekspansi sinonim, dan umpan balik relevansi Rocchio.</p>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div class="about-grid">'
            f'<div class="about-cell"><div class="about-label">Korpus</div><div class="about-value">Lirik Lagu Indonesia ({corpus_count:,})</div></div>'
            f'<div class="about-cell accent-pink"><div class="about-label">Sumber Data</div><div class="about-value">lirik.kapanlagi.com</div></div>'
            f'<div class="about-cell"><div class="about-label">Mesin Indeks</div><div class="about-value">Elasticsearch 8 (Lucene)</div></div>'
            f'<div class="about-cell accent-pink"><div class="about-label">Model Retrieval</div><div class="about-value">BM25, LM Dirichlet, Baseline</div></div>'
            f"</div>",
            unsafe_allow_html=True,
        )
        for name in ["preprocessing_examples.md", "posting_list_demo.md", "query_expansion_demo.md", "rocchio_demo.md"]:
            p = REPORTS_DIR / name
            if p.exists():
                with st.expander(name):
                    st.markdown(p.read_text(encoding="utf-8"))
