import streamlit as st

# =========================================================
# UI
# =========================================================

CUSTOM_CSS = """
<style>

/* =====================================================
   GLOBAL
===================================================== */

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* =====================================================
   BACKGROUND
===================================================== */

.stApp {
    background: linear-gradient(
        135deg,
        #0f172a 0%,
        #111827 45%,
        #1e293b 100%
    );
}

/* =====================================================
   HEADERS
===================================================== */

h1, h2, h3 {
    color: white !important;
    font-weight: 700 !important;
}

h1 {
    font-size: 42px !important;
}

h2 {
    font-size: 30px !important;
}

/* =====================================================
   CARDS
===================================================== */

[data-testid="stVerticalBlock"] > div:has(> .element-container) {
    border-radius: 18px;
}

div[data-testid="stForm"] {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px;
    padding: 1.2rem;
}

/* =====================================================
   INPUTS
===================================================== */

.stTextInput input,
.stNumberInput input,
.stDateInput input,
textarea {
    border-radius: 12px !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    background: rgba(255,255,255,0.06) !important;
    color: white !important;
}

textarea {
    min-height: 130px !important;
}

/* =====================================================
   SELECTBOX
===================================================== */

.stSelectbox div[data-baseweb="select"] > div {
    background: rgba(255,255,255,0.06) !important;
    border-radius: 12px !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
}

/* =====================================================
   BUTTONS
===================================================== */

.stButton > button {
    width: 100%;
    border: none;
    border-radius: 14px;
    padding: 0.7rem 1rem;
    font-size: 15px;
    font-weight: 600;
    background: linear-gradient(
        135deg,
        #2563eb,
        #7c3aed
    );
    color: white;
    transition: 0.25s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 25px rgba(59,130,246,0.35);
}

/* =====================================================
   SIDEBAR
===================================================== */

section[data-testid="stSidebar"] {
    background: rgba(15,23,42,0.95);
    border-right: 1px solid rgba(255,255,255,0.08);
}

section[data-testid="stSidebar"] * {
    color: white !important;
}

/* =====================================================
   TABS
===================================================== */

.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
}

.stTabs [data-baseweb="tab"] {
    background: rgba(255,255,255,0.05);
    border-radius: 12px;
    padding: 10px 18px;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(
        135deg,
        #2563eb,
        #7c3aed
    ) !important;
}

/* =====================================================
   ALERTS
===================================================== */

.stSuccess,
.stWarning,
.stInfo,
.stError {
    border-radius: 14px !important;
}

/* =====================================================
   METRIC CARDS
===================================================== */

.metric-card {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px;
    padding: 20px;
    backdrop-filter: blur(10px);
    margin-bottom: 14px;
}

.metric-title {
    color: #94a3b8;
    font-size: 14px;
}

.metric-value {
    color: white;
    font-size: 28px;
    font-weight: 700;
}

/* =====================================================
   TABLE-LIKE BLOCKS
===================================================== */

.pretty-block {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 12px;
}

.pretty-block strong {
    color: white;
}

.pretty-muted {
    color: #94a3b8;
}

</style>
"""