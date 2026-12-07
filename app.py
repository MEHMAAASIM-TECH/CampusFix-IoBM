import streamlit as st
from pymongo import MongoClient
import pandas as pd
import plotly.express as px
from datetime import datetime, timezone
import random
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="CampusFix | IoBM Smart Maintenance Portal",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM IOBM CRIMSON RED & GOLD THEME CSS ---
st.markdown("""
<style>
    /* Main Background & Fonts */
    .stApp {
        background-color: #F8F9FA;
    }
    
    /* Custom IoBM Hero Banner */
    .iobm-banner {
        background: linear-gradient(135deg, #8B0000 0%, #C8102E 65%, #D4AF37 100%);
        padding: 28px 35px;
        border-radius: 16px;
        color: white;
        box-shadow: 0 8px 24px rgba(139, 0, 0, 0.25);
        margin-bottom: 25px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .iobm-banner h1 {
        color: #FFFFFF !important;
        font-size: 2.2rem !important;
        margin: 0 !important;
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }
    .iobm-banner p {
        color: #FCE8E8 !important;
        font-size: 1.05rem !important;
        margin: 6px 0 0 0 !important;
    }
    .iobm-badge {
        background-color: rgba(255, 255, 255, 0.18);
        border: 1px solid rgba(255, 255, 255, 0.4);
        padding: 8px 16px;
        border-radius: 30px;
        font-weight: 600;
        font-size: 0.9rem;
        text-align: right;
    }

    /* Styled KPI Metric Cards */
    .kpi-card {
        background: #FFFFFF;
        border-left: 6px solid #B20000;
        border-radius: 12px;
        padding: 20px 22px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.06);
        transition: transform 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-3px);
    }
    .kpi-title {
        color: #6C757D;
        font-size: 0.88rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .kpi-value {
        color: #1E1E1E;
        font-size: 2.1rem;
        font-weight: 800;
        margin-top: 6px;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #6E0000 0%, #990000 100%);
    }
    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] .stRadio > div {
        background-color: rgba(255, 255, 255, 0.08);
        padding: 12px;
        border-radius: 12px;
    }

    /* Primary Buttons in IoBM Crimson */
    .stButton > button {
        background-color: #A60000 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.55rem 1.4rem !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 10px rgba(166, 0, 0, 0.25) !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        background-color: #7A0000 !important;
        transform: translateY(-1px);
    }

    /* Section Headers */
    .section-header {
        color: #8B0000;
        font-size: 1.35rem;
        font-weight: 700;
        border-bottom: 2px solid #E9ECEF;
        padding-bottom: 8px;
        margin-top: 15px;
        margin-bottom: 18px;
    }
</style>
""", unsafe_allow_html=True)

# --- MONGODB CONNECTION (SECURE VIA STREAMLIT SECRETS) ---
try:
    MONGO_URI = st.secrets["MONGO_URI"]
except Exception:
    MONGO_URI = os.getenv("MONGO_URI", "")

@st.cache_resource
def init_connection():
    return MongoClient(
        MONGO_URI,
        tls=True,
        tlsAllowInvalidCertificates=True
    )

try:
    if not MONGO_URI:
        st.error("⚠️ MONGO_URI not found! Please configure it in Streamlit App Settings → Secrets.")
        st.stop()
    client = init_connection()
    db = client["campusfix_db"]
    tickets_col = db["tickets"]
except Exception as e:
    st.error(f"Database Connection Error: {e}")
    st.stop()

# --- SIDEBAR WITH IOBM BRANDING ---
with st.sidebar:
    st.markdown("""
        <div style="text-align:center; padding: 15px 5px 20px 5px;">
            <div style="background:white; color:#8B0000; width:72px; height:72px; border-radius:50%; margin:0 auto 12px auto; display:flex; align-items:center; justify-content:center; font-size:28px; font-weight:900; border: 3px solid #D4AF37; box-shadow: 0 4px 12px rgba(0,0,0,0.3);">
                IoBM
            </div>
            <h3 style="margin:0; font-weight:800; letter-spacing:0.5px;">CAMPUSFIX</h3>
            <p style="font-size:0.8rem; opacity:0.85; margin-top:4px;">Institute of Business Management</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    menu = st.radio(
        "PORTAL NAVIGATION",
        ["📊 Live Analytics Dashboard", "➕ Raise New Ticket", "📋 Manage & Update Tickets"]
    )
    st.markdown("---")
    st.markdown("""
        <div style="background: rgba(0,0,0,0.2); padding: 12px; border-radius: 10px; font-size: 0.82rem;">
            <strong>ADBMS Lab Project</strong><br>
            • Mehma Aasim<br>
            • Areeba Shaikh<br>
            • Kainat<br>
            • Iqra
        </div>
    """, unsafe_allow_html=True)

# --- TOP HERO BANNER ---
st.markdown("""
<div class="iobm-banner">
    <div>
        <h1>🏛️ IoBM CampusFix Portal</h1>
        <p>Smart Campus Infrastructure, Facility Operations & Real-Time Maintenance System</p>
    </div>
    <div class="iobm-badge">
        🟢 MongoDB Atlas Live<br>
        <span style="font-size:0.78rem; font-weight:400;">Korangi Creek Campus</span>
    </div>
</div>
""", unsafe_allow_html=True)

# =========================================================
# 1. LIVE ANALYTICS DASHBOARD
# =========================================================
if menu == "📊 Live Analytics Dashboard":
    st.image(
        "https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=1400&q=80",
        use_container_width=True,
        caption="IoBM Facility Operations & Smart Maintenance Command Center"
    )

    st.markdown('<div class="section-header">📈 Campus-Wide Maintenance Overview</div>', unsafe_allow_html=True)

    # Fetch live counts
    total_tickets = tickets_col.count_documents({})
    open_tickets = tickets_col.count_documents({"status": "Open"})
    in_progress = tickets_col.count_documents({"status": "In-Progress"})
    resolved_tickets = tickets_col.count
