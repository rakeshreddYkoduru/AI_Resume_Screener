"""
app.py — AI Resume Scanner & ATS Optimizer
Main Streamlit Application
"""

import os
import time
import logging
import streamlit as st
from dotenv import load_dotenv

from utils import (
    extract_resume_text,
    analyze_resume_with_gemini,
    generate_report_markdown,
)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="AI Resume Scanner & ATS Optimizer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "AI-powered ATS Resume Optimizer — built with Google Gemini & Streamlit",
    },
)

# ---------------------------------------------------------------------------
# Custom CSS — Premium Dark UI
# ---------------------------------------------------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

    /* ---- Root Variables ---- */
    :root {
        --bg-primary:    #0d1117;
        --bg-secondary:  #161b22;
        --bg-card:       #1c2231;
        --bg-card-hover: #212838;
        --accent-blue:   #4f8ef7;
        --accent-purple: #9f7aea;
        --accent-green:  #48bb78;
        --accent-orange: #ed8936;
        --accent-red:    #fc5c7d;
        --accent-gold:   #f6c90e;
        --text-primary:  #e6edf3;
        --text-secondary:#8b949e;
        --text-muted:    #6e7681;
        --border:        rgba(255,255,255,0.08);
        --radius-lg:     16px;
        --radius-md:     10px;
        --radius-sm:     6px;
        --shadow:        0 8px 32px rgba(0,0,0,0.4);
    }

    /* ---- Global Reset ---- */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
        background-color: var(--bg-primary) !important;
        color: var(--text-primary) !important;
    }

    /* ---- Hide Streamlit chrome ---- */
    #MainMenu, footer, header { visibility: hidden; }

    /* ---- Main container ---- */
    .main .block-container {
        padding: 2rem 2.5rem !important;
        max-width: 1400px !important;
    }

    /* ---- Hero Banner ---- */
    .hero-banner {
        background: linear-gradient(135deg, #1a1f35 0%, #0d1117 50%, #1a1230 100%);
        border: 1px solid var(--border);
        border-radius: var(--radius-lg);
        padding: 2.5rem 3rem;
        margin-bottom: 2rem;
        position: relative;
        overflow: hidden;
    }
    .hero-banner::before {
        content: '';
        position: absolute;
        top: -60%;
        right: -10%;
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, rgba(79,142,247,0.12) 0%, transparent 70%);
        border-radius: 50%;
        pointer-events: none;
    }
    .hero-banner::after {
        content: '';
        position: absolute;
        bottom: -40%;
        left: -5%;
        width: 300px;
        height: 300px;
        background: radial-gradient(circle, rgba(159,122,234,0.1) 0%, transparent 70%);
        border-radius: 50%;
        pointer-events: none;
    }
    .hero-title {
        font-size: 2.4rem;
        font-weight: 800;
        background: linear-gradient(135deg, #4f8ef7, #9f7aea, #fc5c7d);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0 0 0.5rem 0;
        line-height: 1.2;
    }
    .hero-subtitle {
        font-size: 1.05rem;
        color: var(--text-secondary);
        margin: 0;
        font-weight: 400;
    }
    .hero-badge {
        display: inline-block;
        background: rgba(79,142,247,0.15);
        border: 1px solid rgba(79,142,247,0.3);
        color: #4f8ef7;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        margin-bottom: 1rem;
        text-transform: uppercase;
    }

    /* ---- Card Component ---- */
    .card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: var(--radius-lg);
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: border-color 0.3s ease, transform 0.2s ease;
        box-shadow: var(--shadow);
    }
    .card:hover { border-color: rgba(79,142,247,0.3); }
    .card-title {
        font-size: 1rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 0.3rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .card-subtitle {
        font-size: 0.82rem;
        color: var(--text-muted);
        margin-bottom: 1rem;
    }

    /* ---- Score Ring ---- */
    .score-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 1.5rem 0;
    }
    .score-ring {
        width: 160px;
        height: 160px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        margin-bottom: 1rem;
    }
    .score-number {
        font-size: 3rem;
        font-weight: 800;
        line-height: 1;
    }
    .score-label {
        font-size: 0.7rem;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-top: 4px;
    }

    /* ---- Keyword Pill ---- */
    .pill-green {
        display: inline-block;
        background: rgba(72,187,120,0.15);
        border: 1px solid rgba(72,187,120,0.3);
        color: #48bb78;
        border-radius: 20px;
        padding: 3px 10px;
        font-size: 0.78rem;
        font-weight: 500;
        margin: 3px;
    }
    .pill-red {
        display: inline-block;
        background: rgba(252,92,125,0.15);
        border: 1px solid rgba(252,92,125,0.3);
        color: #fc5c7d;
        border-radius: 20px;
        padding: 3px 10px;
        font-size: 0.78rem;
        font-weight: 500;
        margin: 3px;
    }
    .pill-orange {
        display: inline-block;
        background: rgba(237,137,54,0.15);
        border: 1px solid rgba(237,137,54,0.3);
        color: #ed8936;
        border-radius: 20px;
        padding: 3px 10px;
        font-size: 0.78rem;
        font-weight: 500;
        margin: 3px;
    }

    /* ---- Progress Bar Override ---- */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #4f8ef7, #9f7aea) !important;
        border-radius: 4px !important;
    }

    /* ---- Metric card ---- */
    .metric-row {
        display: flex;
        gap: 1rem;
        margin-bottom: 1.5rem;
        flex-wrap: wrap;
    }
    .metric-card {
        flex: 1;
        min-width: 120px;
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: var(--radius-md);
        padding: 1.1rem 1.2rem;
        text-align: center;
        box-shadow: var(--shadow);
    }
    .metric-val {
        font-size: 2rem;
        font-weight: 800;
        line-height: 1;
    }
    .metric-lbl {
        font-size: 0.72rem;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.07em;
        margin-top: 4px;
    }

    /* ---- Recommendation card ---- */
    .rec-card {
        background: var(--bg-card);
        border-left: 3px solid #4f8ef7;
        border-radius: 0 var(--radius-md) var(--radius-md) 0;
        padding: 1rem 1.2rem;
        margin-bottom: 0.75rem;
    }
    .rec-card.high { border-left-color: #fc5c7d; }
    .rec-card.medium { border-left-color: #ed8936; }
    .rec-card.low { border-left-color: #48bb78; }
    .rec-action {
        font-weight: 700;
        font-size: 0.95rem;
        margin-bottom: 0.3rem;
    }
    .rec-detail {
        font-size: 0.83rem;
        color: var(--text-secondary);
        line-height: 1.5;
    }
    .rec-badge {
        display: inline-block;
        font-size: 0.68rem;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 10px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-right: 6px;
    }
    .badge-high { background: rgba(252,92,125,0.2); color: #fc5c7d; }
    .badge-medium { background: rgba(237,137,54,0.2); color: #ed8936; }
    .badge-low { background: rgba(72,187,120,0.2); color: #48bb78; }
    .badge-cat { background: rgba(79,142,247,0.2); color: #4f8ef7; }

    /* ---- Section header ---- */
    .section-header {
        font-size: 1.15rem;
        font-weight: 700;
        color: var(--text-primary);
        margin: 1.5rem 0 0.75rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        border-bottom: 1px solid var(--border);
        padding-bottom: 0.5rem;
    }

    /* ---- Sidebar ---- */
    [data-testid="stSidebar"] {
        background: var(--bg-secondary) !important;
        border-right: 1px solid var(--border) !important;
    }
    [data-testid="stSidebar"] .block-container {
        padding: 1.5rem 1rem !important;
    }

    /* ---- Upload area ---- */
    [data-testid="stFileUploader"] {
        border: 2px dashed rgba(79,142,247,0.3) !important;
        border-radius: var(--radius-md) !important;
        background: rgba(79,142,247,0.04) !important;
        transition: border-color 0.3s ease !important;
    }
    [data-testid="stFileUploader"]:hover {
        border-color: rgba(79,142,247,0.6) !important;
    }

    /* ---- Tabs ---- */
    .stTabs [data-baseweb="tab-list"] {
        background: var(--bg-card) !important;
        border-radius: var(--radius-md) !important;
        padding: 4px !important;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: var(--radius-sm) !important;
        color: var(--text-secondary) !important;
        font-weight: 500 !important;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(79,142,247,0.2) !important;
        color: #4f8ef7 !important;
    }

    /* ---- Text area / Input ---- */
    textarea, .stTextArea textarea {
        background: var(--bg-card) !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--radius-md) !important;
        color: var(--text-primary) !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.88rem !important;
    }
    textarea:focus {
        border-color: rgba(79,142,247,0.5) !important;
        box-shadow: 0 0 0 2px rgba(79,142,247,0.15) !important;
    }

    /* ---- Button ---- */
    .stButton > button {
        background: linear-gradient(135deg, #4f8ef7 0%, #9f7aea 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: var(--radius-md) !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        padding: 0.65rem 2rem !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 4px 15px rgba(79,142,247,0.3) !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 20px rgba(79,142,247,0.4) !important;
    }
    .stButton > button:active { transform: translateY(0) !important; }

    /* ---- Download button ---- */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #48bb78 0%, #38a169 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: var(--radius-md) !important;
        font-weight: 600 !important;
    }

    /* ---- Spinner ---- */
    .stSpinner > div {
        border-top-color: #4f8ef7 !important;
    }

    /* ---- Step indicator ---- */
    .step-row {
        display: flex;
        align-items: flex-start;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }
    .step-num {
        width: 32px;
        height: 32px;
        border-radius: 50%;
        background: linear-gradient(135deg, #4f8ef7, #9f7aea);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 0.85rem;
        flex-shrink: 0;
        margin-top: 2px;
    }
    .step-content { flex: 1; }
    .step-title { font-weight: 700; font-size: 0.95rem; margin-bottom: 2px; }
    .step-desc { font-size: 0.82rem; color: var(--text-secondary); }

    /* ---- Summary box ---- */
    .summary-box {
        background: linear-gradient(135deg, rgba(79,142,247,0.08), rgba(159,122,234,0.08));
        border: 1px solid rgba(79,142,247,0.2);
        border-radius: var(--radius-md);
        padding: 1.2rem 1.5rem;
        font-size: 0.9rem;
        line-height: 1.6;
        color: var(--text-secondary);
        font-style: italic;
        margin-top: 0.5rem;
    }

    /* ---- Info box ---- */
    .info-box {
        background: rgba(79,142,247,0.08);
        border: 1px solid rgba(79,142,247,0.2);
        border-radius: var(--radius-sm);
        padding: 0.7rem 1rem;
        font-size: 0.82rem;
        color: #4f8ef7;
        margin-top: 0.5rem;
    }

    /* ---- Scrollable content ---- */
    .kw-scroll {
        max-height: 320px;
        overflow-y: auto;
        padding-right: 4px;
    }

    /* ---- Table ---- */
    .kw-table { width: 100%; border-collapse: collapse; }
    .kw-table th {
        text-align: left;
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--text-muted);
        padding: 6px 10px;
        border-bottom: 1px solid var(--border);
    }
    .kw-table td {
        padding: 8px 10px;
        font-size: 0.84rem;
        border-bottom: 1px solid rgba(255,255,255,0.04);
        vertical-align: top;
    }
    .kw-table tr:hover td { background: rgba(255,255,255,0.02); }

    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def is_valid_gemini_key(key: str) -> bool:
    """Validate if a string looks like a valid Gemini API key (not empty, short, or placeholder)."""
    if not key or not isinstance(key, str):
        return False
    clean = key.strip()
    if len(clean) < 10:
        return False
    lowered = clean.lower()
    if (
        lowered.startswith("your_")
        or "your_key" in lowered
        or "your_google" in lowered
        or lowered == "aiza..."
    ):
        return False
    return True


def score_color(score: int) -> str:
    if score >= 75:
        return "#48bb78"
    elif score >= 50:
        return "#ed8936"
    else:
        return "#fc5c7d"


def score_label(score: int) -> str:
    if score >= 80:
        return "Excellent"
    elif score >= 65:
        return "Good"
    elif score >= 50:
        return "Fair"
    elif score >= 30:
        return "Needs Work"
    else:
        return "Poor"


def render_score_ring(score: int) -> None:
    color = score_color(score)
    label = score_label(score)
    pct = score / 100
    # SVG circle progress
    circumference = 2 * 3.14159 * 54
    dash = circumference * pct
    st.markdown(
        f"""
        <div class="score-container">
            <div style="position:relative; width:160px; height:160px;">
                <svg width="160" height="160" viewBox="0 0 120 120">
                    <circle cx="60" cy="60" r="54"
                        fill="none" stroke="rgba(255,255,255,0.07)" stroke-width="10"/>
                    <circle cx="60" cy="60" r="54"
                        fill="none" stroke="{color}" stroke-width="10"
                        stroke-linecap="round"
                        stroke-dasharray="{dash:.1f} {circumference:.1f}"
                        stroke-dashoffset="{circumference/4:.1f}"
                        style="transition: stroke-dasharray 1s ease"/>
                </svg>
                <div style="position:absolute; top:50%; left:50%; transform:translate(-50%,-50%); text-align:center;">
                    <div class="score-number" style="color:{color}">{score}</div>
                    <div class="score-label">/ 100</div>
                </div>
            </div>
            <div style="font-size:1.1rem; font-weight:700; color:{color}; margin-top:0.3rem;">{label}</div>
            <div style="font-size:0.78rem; color:var(--text-muted); margin-top:2px;">ATS Match Score</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_bar(label: str, score: int) -> None:
    color = score_color(score)
    st.markdown(
        f"""
        <div style="margin-bottom:0.8rem;">
            <div style="display:flex; justify-content:space-between; font-size:0.82rem; margin-bottom:4px;">
                <span style="color:var(--text-secondary);">{label}</span>
                <span style="color:{color}; font-weight:700;">{score}/100</span>
            </div>
            <div style="background:rgba(255,255,255,0.07); border-radius:4px; height:6px; overflow:hidden;">
                <div style="width:{score}%; height:6px; background:linear-gradient(90deg, {color}aa, {color}); border-radius:4px; transition:width 0.8s ease;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown(
        """
        <div style="text-align:center; padding:1rem 0 1.5rem;">
            <div style="font-size:2.5rem; margin-bottom:0.3rem;">🎯</div>
            <div style="font-size:1.1rem; font-weight:800; background:linear-gradient(135deg,#4f8ef7,#9f7aea);
                        -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;">
                ATS Optimizer
            </div>
            <div style="font-size:0.72rem; color:var(--text-muted); margin-top:2px;">Powered by Google Gemini</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### ⚙️ Configuration")

    # API Key & .env Loading
    load_dotenv(override=True)
    raw_env_key = os.getenv("GEMINI_API_KEY", "").strip()
    env_file_exists = os.path.exists(".env")
    has_valid_env_key = is_valid_gemini_key(raw_env_key)

    # Pre-fill sidebar text input only if a valid key is found in .env
    default_input_val = raw_env_key if has_valid_env_key else ""

    api_key_input = st.text_input(
        "Gemini API Key",
        value=default_input_val,
        type="password",
        placeholder="AIza...",
        help="Get your key at https://aistudio.google.com/apikey",
        key="api_key_input",
    )

    current_sidebar_key = api_key_input.strip() if api_key_input else ""

    if current_sidebar_key and is_valid_gemini_key(current_sidebar_key):
        st.caption("🔒 Gemini API key configured in sidebar")
    elif has_valid_env_key:
        st.caption("🔒 `GEMINI_API_KEY` auto-loaded from `.env`")
    elif not env_file_exists:
        st.warning(
            "⚠️ **No `.env` file found!**\n\n"
            "Create a `.env` file in your project folder or enter your Gemini API key in the field above.",
            icon="⚠️",
        )
    else:
        st.warning(
            "⚠️ **`GEMINI_API_KEY` not configured**\n\n"
            "Please enter a valid Gemini API key above or update your `.env` file.",
            icon="⚠️",
        )

    # Model selection
    model_choice = st.selectbox(
        "Gemini Model",
        options=["gemini-3.6-flash", "gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"],
        index=0,
        help="gemini-3.6-flash is recommended for speed & cost.",
        key="model_choice",
    )

    st.markdown("---")
    st.markdown("### 📋 How It Works")
    steps = [
        ("1", "Upload Resume", "PDF or DOCX format"),
        ("2", "Paste Job Description", "The role you're targeting"),
        ("3", "AI Analysis", "Gemini analyses your fit"),
        ("4", "Get Report", "Download actionable insights"),
    ]
    for num, title, desc in steps:
        st.markdown(
            f"""
            <div class="step-row">
                <div class="step-num">{num}</div>
                <div class="step-content">
                    <div class="step-title">{title}</div>
                    <div class="step-desc">{desc}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown(
        """
        <div style="font-size:0.72rem; color:var(--text-muted); text-align:center; padding-top:0.5rem;">
            v1.0.0 · Built with Streamlit & Gemini
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Main Layout
# ---------------------------------------------------------------------------

# Hero Banner
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-badge">✨ AI-Powered</div>
        <h1 class="hero-title">AI Resume Scanner &amp; ATS Optimizer</h1>
        <p class="hero-subtitle">
            Upload your resume, paste a job description, and let Google Gemini give you
            a deep ATS compatibility analysis, keyword gap report, and personalised recommendations
            — all in seconds.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Input Section
# ---------------------------------------------------------------------------

col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    st.markdown(
        '<div class="card-title">📄 Resume Upload</div>'
        '<div class="card-subtitle">Accepted formats: PDF, DOCX</div>',
        unsafe_allow_html=True,
    )
    uploaded_file = st.file_uploader(
        label="Drop your resume here",
        type=["pdf", "docx", "doc"],
        label_visibility="collapsed",
        key="resume_uploader",
    )
    if uploaded_file:
        size_kb = len(uploaded_file.getvalue()) / 1024
        st.markdown(
            f"""
            <div class="info-box">
                ✅ <strong>{uploaded_file.name}</strong> loaded &nbsp;·&nbsp;
                {size_kb:.1f} KB &nbsp;·&nbsp; {uploaded_file.type or "document"}
            </div>
            """,
            unsafe_allow_html=True,
        )

with col_right:
    st.markdown(
        '<div class="card-title">💼 Job Description</div>'
        '<div class="card-subtitle">Paste the full job posting below</div>',
        unsafe_allow_html=True,
    )
    job_description = st.text_area(
        label="Job description",
        placeholder="Paste the job description here...\n\nInclude the full posting for best results: responsibilities, requirements, preferred skills, etc.",
        height=220,
        label_visibility="collapsed",
        key="job_desc_input",
    )
    if job_description:
        word_count = len(job_description.split())
        st.markdown(
            f'<div class="info-box">📝 {word_count} words detected</div>',
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# Analyse Button
# ---------------------------------------------------------------------------

st.markdown("<br>", unsafe_allow_html=True)
btn_col, _ = st.columns([1, 3])
with btn_col:
    analyse_clicked = st.button(
        "🚀 Analyse My Resume",
        use_container_width=True,
        key="analyse_btn",
    )

# ---------------------------------------------------------------------------
# Validation & Analysis
# ---------------------------------------------------------------------------

if analyse_clicked:
    # 1. Explicitly read from sidebar text input FIRST, fallback to .env
    sidebar_key = api_key_input.strip() if api_key_input else ""
    env_key = os.getenv("GEMINI_API_KEY", "").strip()

    resolved_api_key = sidebar_key if sidebar_key else env_key
    key_source = "sidebar text input" if sidebar_key else ("environment/.env" if env_key else "none")

    # 3. Print safe, masked debug statement in console
    if resolved_api_key:
        masked_key = (
            resolved_api_key[:4] + "..." + resolved_api_key[-2:]
            if len(resolved_api_key) >= 6
            else "****"
        )
        debug_msg = f"🔑 [DEBUG] Gemini API key captured from {key_source}: '{masked_key}' (length: {len(resolved_api_key)})"
    else:
        debug_msg = "🔑 [DEBUG] No Gemini API key captured (source: none)"

    logger.info(debug_msg)
    print(debug_msg)

    # 2. Intercept and validate BEFORE calling Gemini API
    errors = []
    if not uploaded_file:
        errors.append("Please upload your resume (PDF or DOCX).")
    if not job_description.strip():
        errors.append("Please paste a job description.")
    if not is_valid_gemini_key(resolved_api_key):
        errors.append("Please enter a valid Gemini API key in the sidebar.")

    if errors:
        for err in errors:
            st.warning(f"⚠️ {err}")
        st.stop()
    else:
        # ---- Extract resume text ----
        with st.spinner("📖 Reading your resume..."):
            try:
                resume_text = extract_resume_text(
                    uploaded_file.getvalue(), uploaded_file.name
                )
            except Exception as e:
                st.error(f"❌ Resume extraction failed: {e}")
                st.stop()

        # ---- Run Gemini analysis ----
        with st.spinner("🧠 Gemini is analysing your resume against the job description..."):
            try:
                analysis = analyze_resume_with_gemini(
                    resume_text=resume_text,
                    job_description=job_description,
                    api_key=resolved_api_key,
                    model_name=model_choice,
                )
            except Exception as e:
                st.error(f"❌ AI analysis failed: {e}")
                st.stop()

        # ---- Store in session state ----
        st.session_state["analysis"] = analysis
        st.session_state["resume_text"] = resume_text
        st.session_state["resume_filename"] = uploaded_file.name
        st.session_state["job_description"] = job_description
        st.success("✅ Analysis complete! Scroll down to see your results.")

# ---------------------------------------------------------------------------
# Results Dashboard
# ---------------------------------------------------------------------------

if "analysis" in st.session_state:
    analysis = st.session_state["analysis"]
    resume_filename = st.session_state.get("resume_filename", "resume")
    job_desc = st.session_state.get("job_description", "")

    st.markdown("---")
    st.markdown(
        '<div class="section-header">📊 ATS Analysis Dashboard</div>',
        unsafe_allow_html=True,
    )

    # ---- Top metrics row ----
    score = analysis.get("overall_score", 0)
    matching_kw = analysis.get("matching_keywords", [])
    missing_kw = analysis.get("missing_keywords", [])
    recs = analysis.get("recommendations", [])
    high_recs = [r for r in recs if r.get("priority") == "High"]

    st.markdown(
        f"""
        <div class="metric-row">
            <div class="metric-card">
                <div class="metric-val" style="color:{score_color(score)}">{score}%</div>
                <div class="metric-lbl">ATS Match Score</div>
            </div>
            <div class="metric-card">
                <div class="metric-val" style="color:#48bb78">{len(matching_kw)}</div>
                <div class="metric-lbl">Keywords Matched</div>
            </div>
            <div class="metric-card">
                <div class="metric-val" style="color:#fc5c7d">{len(missing_kw)}</div>
                <div class="metric-lbl">Keywords Missing</div>
            </div>
            <div class="metric-card">
                <div class="metric-val" style="color:#ed8936">{len(high_recs)}</div>
                <div class="metric-lbl">High Priority Fixes</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---- Main dashboard tabs ----
    tab_overview, tab_keywords, tab_skills, tab_recs, tab_summary = st.tabs(
        ["🎯 Score Overview", "🔑 Keywords", "🧠 Skill Gaps", "💡 Recommendations", "✨ AI Summary"]
    )

    # ==================== TAB: Score Overview ====================
    with tab_overview:
        col_ring, col_sections = st.columns([1, 2], gap="large")

        with col_ring:
            render_score_ring(score)
            explanation = analysis.get("score_explanation", "")
            if explanation:
                st.markdown(
                    f'<div class="summary-box">{explanation}</div>',
                    unsafe_allow_html=True,
                )

        with col_sections:
            st.markdown(
                '<div style="font-size:0.95rem; font-weight:700; margin-bottom:1rem; color:var(--text-primary);">📈 Section Scores</div>',
                unsafe_allow_html=True,
            )
            section_scores = analysis.get("section_scores", {})
            section_labels = {
                "work_experience": "💼 Work Experience",
                "education": "🎓 Education",
                "skills_section": "🛠️ Skills Section",
                "formatting_ats_friendliness": "📋 ATS Formatting",
                "keywords_density": "🔍 Keyword Density",
            }
            for key, label in section_labels.items():
                val = section_scores.get(key, 0)
                if isinstance(val, int):
                    render_section_bar(label, val)

            # Strengths
            strengths = analysis.get("strengths", [])
            if strengths:
                st.markdown(
                    '<div style="font-size:0.95rem; font-weight:700; margin:1.2rem 0 0.6rem; color:var(--text-primary);">💪 Key Strengths</div>',
                    unsafe_allow_html=True,
                )
                for s in strengths:
                    st.markdown(
                        f'<div style="display:flex; gap:0.5rem; margin-bottom:0.4rem; font-size:0.84rem;">'
                        f'<span style="color:#48bb78;">✓</span>'
                        f'<span style="color:var(--text-secondary);">{s}</span>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

    # ==================== TAB: Keywords ====================
    with tab_keywords:
        kw_col1, kw_col2 = st.columns(2, gap="large")

        with kw_col1:
            st.markdown(
                f'<div style="font-size:1rem; font-weight:700; color:#48bb78; margin-bottom:0.8rem;">'
                f'✅ Matched Keywords ({len(matching_kw)})</div>',
                unsafe_allow_html=True,
            )
            matched_pills = "".join(
                f'<span class="pill-green">{kw.get("keyword","")}</span>'
                for kw in matching_kw
            )
            st.markdown(
                f'<div style="margin-bottom:1rem;">{matched_pills}</div>',
                unsafe_allow_html=True,
            )
            # Table
            if matching_kw:
                st.markdown(
                    '<div class="kw-scroll"><table class="kw-table">'
                    '<tr><th>Keyword</th><th>Context</th></tr>'
                    + "".join(
                        f'<tr><td><strong>{kw.get("keyword","")}</strong></td>'
                        f'<td style="color:var(--text-secondary);">{kw.get("context","")}</td></tr>'
                        for kw in matching_kw
                    )
                    + "</table></div>",
                    unsafe_allow_html=True,
                )

        with kw_col2:
            st.markdown(
                f'<div style="font-size:1rem; font-weight:700; color:#fc5c7d; margin-bottom:0.8rem;">'
                f'❌ Missing Keywords ({len(missing_kw)})</div>',
                unsafe_allow_html=True,
            )
            importance_colors = {"High": "pill-red", "Medium": "pill-orange", "Low": "pill-green"}
            missing_pills = "".join(
                f'<span class="{importance_colors.get(kw.get("importance","Low"), "pill-orange")}">'
                f'{kw.get("keyword","")}</span>'
                for kw in missing_kw
            )
            st.markdown(
                f'<div style="margin-bottom:1rem;">{missing_pills}</div>',
                unsafe_allow_html=True,
            )
            if missing_kw:
                st.markdown(
                    '<div class="kw-scroll"><table class="kw-table">'
                    '<tr><th>Keyword</th><th>Priority</th><th>How to Add</th></tr>'
                    + "".join(
                        f'<tr><td><strong>{kw.get("keyword","")}</strong></td>'
                        f'<td><span class="pill-{"red" if kw.get("importance")=="High" else "orange" if kw.get("importance")=="Medium" else "green"}">'
                        f'{kw.get("importance","")}</span></td>'
                        f'<td style="color:var(--text-secondary);">{kw.get("suggestion","")}</td></tr>'
                        for kw in missing_kw
                    )
                    + "</table></div>",
                    unsafe_allow_html=True,
                )

    # ==================== TAB: Skill Gaps ====================
    with tab_skills:
        sg = analysis.get("skill_gap_analysis", {})

        for cat_key, cat_label, icon in [
            ("technical_skills", "Technical Skills", "💻"),
            ("soft_skills", "Soft Skills", "🤝"),
        ]:
            cat = sg.get(cat_key, {})
            matched = cat.get("matched", [])
            missing_s = cat.get("missing", [])
            st.markdown(
                f'<div style="font-size:1rem; font-weight:700; margin: 1rem 0 0.6rem;">{icon} {cat_label}</div>',
                unsafe_allow_html=True,
            )
            sc1, sc2 = st.columns(2)
            with sc1:
                st.markdown(
                    '<div style="font-size:0.78rem; color:#48bb78; font-weight:600; margin-bottom:0.4rem;">MATCHED</div>'
                    + "".join(f'<span class="pill-green">{s}</span>' for s in matched),
                    unsafe_allow_html=True,
                )
            with sc2:
                st.markdown(
                    '<div style="font-size:0.78rem; color:#fc5c7d; font-weight:600; margin-bottom:0.4rem;">MISSING</div>'
                    + "".join(f'<span class="pill-red">{s}</span>' for s in missing_s),
                    unsafe_allow_html=True,
                )
            st.markdown("<br>", unsafe_allow_html=True)

        # Certifications
        certs = sg.get("certifications", {})
        required_certs = certs.get("required", [])
        present_certs = certs.get("present", [])
        if required_certs or present_certs:
            st.markdown(
                '<div style="font-size:1rem; font-weight:700; margin:1rem 0 0.6rem;">🏆 Certifications</div>',
                unsafe_allow_html=True,
            )
            cc1, cc2 = st.columns(2)
            with cc1:
                st.markdown(
                    '<div style="font-size:0.78rem; color:#4f8ef7; font-weight:600; margin-bottom:0.4rem;">REQUIRED</div>'
                    + (
                        "".join(f'<span class="pill-orange">{c}</span>' for c in required_certs)
                        if required_certs
                        else '<span style="color:var(--text-muted); font-size:0.82rem;">None specified</span>'
                    ),
                    unsafe_allow_html=True,
                )
            with cc2:
                st.markdown(
                    '<div style="font-size:0.78rem; color:#48bb78; font-weight:600; margin-bottom:0.4rem;">PRESENT</div>'
                    + (
                        "".join(f'<span class="pill-green">{c}</span>' for c in present_certs)
                        if present_certs
                        else '<span style="color:var(--text-muted); font-size:0.82rem;">None found</span>'
                    ),
                    unsafe_allow_html=True,
                )

    # ==================== TAB: Recommendations ====================
    with tab_recs:
        st.markdown(
            '<div style="font-size:0.85rem; color:var(--text-muted); margin-bottom:1.2rem;">'
            'Ordered by priority — implement High priority items first for maximum ATS impact.</div>',
            unsafe_allow_html=True,
        )
        priority_order = {"High": 0, "Medium": 1, "Low": 2}
        sorted_recs = sorted(
            analysis.get("recommendations", []),
            key=lambda r: priority_order.get(r.get("priority", "Low"), 3),
        )
        for i, rec in enumerate(sorted_recs, 1):
            pri = rec.get("priority", "Low")
            pri_class = pri.lower()
            badge_class = f"badge-{pri_class}"
            cat = rec.get("category", "")
            action = rec.get("action", "")
            detail = rec.get("detail", "")
            st.markdown(
                f"""
                <div class="rec-card {pri_class}">
                    <div class="rec-action">
                        <span class="rec-badge {badge_class}">{pri}</span>
                        <span class="rec-badge badge-cat">{cat}</span>
                        {i}. {action}
                    </div>
                    <div class="rec-detail">{detail}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # ==================== TAB: AI Optimized Summary ====================
    with tab_summary:
        opt_summary = analysis.get("optimized_summary", "")
        st.markdown(
            '<div style="font-size:1rem; font-weight:700; margin-bottom:0.8rem; color:var(--text-primary);">'
            '✨ AI-Optimized Professional Summary</div>'
            '<div style="font-size:0.84rem; color:var(--text-muted); margin-bottom:1rem;">'
            'This summary has been rewritten by Gemini to maximise keyword density and ATS compatibility '
            'for your target role. Copy and replace your current summary section.</div>',
            unsafe_allow_html=True,
        )
        if opt_summary:
            st.markdown(
                f'<div class="summary-box">{opt_summary}</div>',
                unsafe_allow_html=True,
            )
            st.code(opt_summary, language=None)

    # ---------------------------------------------------------------------------
    # Export Report
    # ---------------------------------------------------------------------------

    st.markdown("---")
    st.markdown(
        '<div class="section-header">📥 Export Report</div>',
        unsafe_allow_html=True,
    )

    report_md = generate_report_markdown(
        analysis=analysis,
        resume_filename=resume_filename,
        job_description_snippet=job_desc,
    )

    dl_col1, dl_col2, _ = st.columns([1, 1, 2])
    with dl_col1:
        st.download_button(
            label="⬇️ Download Markdown Report",
            data=report_md.encode("utf-8"),
            file_name=f"ats_report_{resume_filename.replace('.', '_')}.md",
            mime="text/markdown",
            use_container_width=True,
            key="download_md",
        )
    with dl_col2:
        st.download_button(
            label="⬇️ Download Text Report",
            data=report_md.encode("utf-8"),
            file_name=f"ats_report_{resume_filename.replace('.', '_')}.txt",
            mime="text/plain",
            use_container_width=True,
            key="download_txt",
        )

    st.markdown(
        """
        <div class="info-box">
            💡 <strong>Tip:</strong> Open the Markdown report in VS Code, Notion, Obsidian, or any Markdown viewer
            for rich formatted output with tables and progress bars.
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Empty state
# ---------------------------------------------------------------------------

else:
    st.markdown(
        """
        <div style="text-align:center; padding:3rem 1rem; color:var(--text-muted);">
            <div style="font-size:4rem; margin-bottom:1rem;">🎯</div>
            <div style="font-size:1.1rem; font-weight:600; color:var(--text-secondary); margin-bottom:0.5rem;">
                Ready to Optimise Your Resume
            </div>
            <div style="font-size:0.88rem;">
                Upload your resume and paste a job description above, then click <strong style="color:#4f8ef7;">Analyse My Resume</strong>.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
