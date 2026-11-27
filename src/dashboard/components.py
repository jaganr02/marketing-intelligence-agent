
import html
import math

import streamlit as st


# ==========================================================
# 1. DESIGN SYSTEM COLORS
# ==========================================================

COLORS = {
    "navy": "#101B35",
    "blue": "#2563EB",
    "blue_light": "#EFF6FF",
    "background": "#F4F7FB",
    "white": "#FFFFFF",
    "text": "#172033",
    "muted": "#718096",
    "border": "#E5EAF2",
    "green": "#15966A",
    "red": "#DC5252",
    "orange": "#D97706",
}


# ==========================================================
# 2. GLOBAL CSS
# ==========================================================

def load_custom_css():
    """
    Apply common professional dashboard styling.
    """

    st.markdown(
        f"""
        <style>

        @import url(
            'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
        );

        /* ==========================================
           GLOBAL
        ========================================== */

        html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
        }}

        .stApp {{
            background-color: {COLORS["background"]};
        }}

        .block-container {{
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1500px;
        }}

        /* ==========================================
           SIDEBAR
        ========================================== */

        [data-testid="stSidebar"] {{
            background-color: {COLORS["navy"]};
        }}

        [data-testid="stSidebar"] * {{
            color: #E7ECF5;
        }}

        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
            color: #E7ECF5;
        }}

        .dashboard-brand {{
            font-size: 17px;
            font-weight: 800;
            color: #FFFFFF;
            letter-spacing: -0.4px;
            padding: 12px 0 3px 0;
        }}

        .dashboard-subtitle {{
            color: #AAB7CC;
            font-size: 12px;
            margin-bottom: 25px;
        }}

        /* ==========================================
           PAGE HEADER
        ========================================== */

        .page-title {{
            font-size: 30px;
            font-weight: 800;
            color: {COLORS["text"]};
            letter-spacing: -0.9px;
            margin-bottom: 3px;
        }}

        .page-description {{
            font-size: 13px;
            color: {COLORS["muted"]};
            margin-bottom: 24px;
        }}

        .section-title {{
            font-size: 17px;
            font-weight: 700;
            color: {COLORS["text"]};
            margin-top: 18px;
            margin-bottom: 12px;
        }}

        /* ==========================================
           KPI CARDS
        ========================================== */

        .kpi-card {{
            background: {COLORS["white"]};
            border: 1px solid {COLORS["border"]};
            border-radius: 12px;
            padding: 19px 20px;
            min-height: 125px;
            box-shadow: 0 2px 8px rgba(16, 27, 53, 0.035);
            overflow-wrap: anywhere;
        }}

        .kpi-label {{
            font-size: 12px;
            color: {COLORS["muted"]};
            font-weight: 600;
            margin-bottom: 12px;
        }}

        .kpi-value {{
            font-size: 27px;
            font-weight: 800;
            color: {COLORS["text"]};
            letter-spacing: -0.8px;
        }}

        .kpi-caption {{
            font-size: 11px;
            color: {COLORS["muted"]};
            margin-top: 7px;
        }}

        /* ==========================================
           INFORMATION CARDS
        ========================================== */

        .info-card {{
            background: {COLORS["white"]};
            border: 1px solid {COLORS["border"]};
            border-radius: 12px;
            padding: 18px;
            box-shadow: 0 2px 8px rgba(16, 27, 53, 0.025);
        }}

        /* ==========================================
           DATA TABLE
        ========================================== */

        div[data-testid="stDataFrame"] {{
            border: 1px solid {COLORS["border"]};
            border-radius: 10px;
        }}

        /* ==========================================
           BUTTONS
        ========================================== */

        div[data-testid="stButton"] button,
        div[data-testid="stDownloadButton"] button {{
            border-radius: 8px;
            font-weight: 600;
        }}

        /* ==========================================
           WEEKLY / MONTHLY SELECTOR
        ========================================== */

        div[data-testid="stSegmentedControl"] {{
            background-color: #FFFFFF;
            border: 1px solid #E5EAF2;
            border-radius: 10px;
            padding: 5px;
        }}

        div[data-testid="stSegmentedControl"] button {{
            color: #172033 !important;
            font-weight: 600 !important;
            border-radius: 7px !important;
        }}

        div[data-testid="stSegmentedControl"] button[aria-pressed="true"] {{
            background-color: #2563EB !important;
            color: #FFFFFF !important;
        }}

        /* ==========================================
           MAIN AREA WIDGET LABELS
        ========================================== */

        [data-testid="stMain"] [data-testid="stWidgetLabel"],
        [data-testid="stMain"] [data-testid="stWidgetLabel"] p,
        [data-testid="stMain"] [data-testid="stWidgetLabel"] label,
        [data-testid="stMain"] label,
        [data-testid="stMain"] .stSelectbox label,
        [data-testid="stMain"] .stMultiSelect label,
        [data-testid="stMain"] .stDateInput label {{
            color: #172033 !important;
            font-weight: 600 !important;
            opacity: 1 !important;
        }}

        /* ==========================================
           INPUTS
        ========================================== */

        [data-testid="stMain"] input,
        [data-testid="stMain"] textarea {{
            color: #172033 !important;
        }}

        /* ==========================================
           AI REPORT - MAIN TEXT FIX
        ========================================== */

        [data-testid="stMain"] .stMarkdown,
        [data-testid="stMain"] .stMarkdownContainer {{
            color: #1F2937 !important;
        }}

        [data-testid="stMain"] .stMarkdown p,
        [data-testid="stMain"] .stMarkdown li,
        [data-testid="stMain"] .stMarkdown span,
        [data-testid="stMain"] .stMarkdown strong,
        [data-testid="stMain"] .stMarkdown em,
        [data-testid="stMain"] .stMarkdown blockquote,
        [data-testid="stMain"] .stMarkdown td,
        [data-testid="stMain"] .stMarkdown th {{
            color: #1F2937 !important;
        }}

        /* REPORT HEADINGS */

        [data-testid="stMain"] .stMarkdown h1,
        [data-testid="stMain"] .stMarkdown h2,
        [data-testid="stMain"] .stMarkdown h3,
        [data-testid="stMain"] .stMarkdown h4,
        [data-testid="stMain"] .stMarkdown h5 {{
            color: #101B35 !important;
            font-weight: 700 !important;
        }}

        /* REPORT LINKS */

        [data-testid="stMain"] .stMarkdown a {{
            color: #2563EB !important;
            text-decoration: none;
        }}

        [data-testid="stMain"] .stMarkdown a:hover {{
            text-decoration: underline;
        }}

        /* REPORT TABLES */

        [data-testid="stMain"] .stMarkdown table {{
            color: #1F2937 !important;
            border-collapse: collapse;
            width: 100%;
        }}

        [data-testid="stMain"] .stMarkdown th {{
            background-color: #EFF6FF !important;
            color: #101B35 !important;
            font-weight: 700 !important;
            padding: 10px;
        }}

        [data-testid="stMain"] .stMarkdown td {{
            padding: 10px;
            border-bottom: 1px solid #E5EAF2;
        }}

        /* REPORT CODE */

        [data-testid="stMain"] .stMarkdown code {{
            background-color: #EFF2F7 !important;
            color: #172033 !important;
            border-radius: 4px;
            padding: 2px 5px;
        }}

        [data-testid="stMain"] .stMarkdown pre {{
            background-color: #101B35 !important;
            border-radius: 8px;
        }}

        [data-testid="stMain"] .stMarkdown pre code {{
            background-color: transparent !important;
            color: #FFFFFF !important;
        }}

        /* ==========================================
           PLOTLY CHARTS
        ========================================== */

        [data-testid="stPlotlyChart"] {{
            background-color: #FFFFFF;
            border: 1px solid #E5EAF2;
            border-radius: 10px;
            padding: 4px;
        }}

        /* ==========================================
           HIDE STREAMLIT FOOTER
        ========================================== */

        footer {{
            visibility: hidden;
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )


# ==========================================================
# 3. BRANDING
# ==========================================================

def render_brand():

    brand_html = (
        '<div class="dashboard-brand">'
        'MARKETING INTELLIGENCE PLATFORM'
        '</div>'
    )

    st.sidebar.markdown(
        brand_html,
        unsafe_allow_html=True,
    )


# ==========================================================
# 4. PAGE HEADER
# ==========================================================

def render_page_header(title, description):

    safe_title = html.escape(str(title))
    safe_description = html.escape(str(description))

    page_html = (
        '<div class="page-title">'
        f'{safe_title}'
        '</div>'
        '<div class="page-description">'
        f'{safe_description}'
        '</div>'
    )

    st.markdown(
        page_html,
        unsafe_allow_html=True,
    )


# ==========================================================
# 5. KPI CARD
# ==========================================================

def render_kpi_card(label, value, caption=""):

    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    safe_caption = html.escape(str(caption))

    card_html = (
        '<div class="kpi-card">'
        f'<div class="kpi-label">{safe_label}</div>'
        f'<div class="kpi-value">{safe_value}</div>'
        f'<div class="kpi-caption">{safe_caption}</div>'
        '</div>'
    )

    st.markdown(
        card_html,
        unsafe_allow_html=True,
    )


# ==========================================================
# 6. SECTION HEADER
# ==========================================================

def render_section_title(title):

    safe_title = html.escape(str(title))

    section_html = (
        '<div class="section-title">'
        f'{safe_title}'
        '</div>'
    )

    st.markdown(
        section_html,
        unsafe_allow_html=True,
    )


# ==========================================================
# 7. SHARED NUMBER VALIDATION
# ==========================================================

def _to_finite_float(value):

    if value is None:
        return None

    try:
        number = float(value)
    except (ValueError, TypeError, OverflowError):
        return None

    if not math.isfinite(number):
        return None

    return number


# ==========================================================
# 8. CURRENCY FORMATTER
# ==========================================================

def format_currency(value):

    number = _to_finite_float(value)

    if number is None:
        return "N/A"

    return f"${number:,.2f}"


# ==========================================================
# 9. NUMBER FORMATTER
# ==========================================================

def format_number(value):

    number = _to_finite_float(value)

    if number is None:
        return "N/A"

    return f"{number:,.2f}"


# ==========================================================
# 10. PERCENTAGE FORMATTER
# ==========================================================

def format_percentage(value):

    number = _to_finite_float(value)

    if number is None:
        return "N/A"

    return f"{number:,.2f}%"
