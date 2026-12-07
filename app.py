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
    page_icon="appicon.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM IOBM CRIMSON RED & GOLD THEME CSS WITH CAMPUS BACKGROUND ---
st.markdown("""
<style>
    /* Subtle Full-Page Campus Watermark Background */
    .stApp {
        background: linear-gradient(rgba(248, 249, 250, 0.92), rgba(248, 249, 250, 0.94)),
                    url("https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=1600&q=80");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }

    /* Hero Banner with Blended Campus Photo & IoBM Crimson-Gold Gradient */
    .iobm-banner {
        background: linear-gradient(135deg, rgba(139, 0, 0, 0.88) 0%, rgba(200, 16, 46, 0.84) 65%, rgba(212, 175, 55, 0.88) 100%),
                    url("https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=1600&q=80");
        background-size: cover;
        background-position: center;
        padding: 32px 36px;
        border-radius: 16px;
        color: white;
        box-shadow: 0 8px 24px rgba(139, 0, 0, 0.25);
        margin-bottom: 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .iobm-banner h1 {
        color: #FFFFFF !important;
        font-size: 2.15rem !important;
        margin: 0 !important;
        font-weight: 800 !important;
        text-shadow: 0 2px 6px rgba(0, 0, 0, 0.25);
    }
    .iobm-banner p {
        color: #FCE8E8 !important;
        font-size: 1.02rem !important;
        margin: 6px 0 0 0 !important;
    }
    .iobm-badge {
        background-color: rgba(0, 0, 0, 0.28);
        border: 1px solid rgba(255, 255, 255, 0.45);
        padding: 10px 18px;
        border-radius: 30px;
        font-weight: 600;
        font-size: 0.9rem;
        text-align: right;
        backdrop-filter: blur(4px);
    }

    /* KPI Metric Cards */
    .kpi-card {
        background: rgba(255, 255, 255, 0.96);
        border-left: 6px solid #B20000;
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.07);
        transition: transform 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-3px);
    }
    .kpi-title {
        color: #6C757D;
        font-size: 0.85rem;
        font-weight: 700;
        text-transform: uppercase;
    }
    .kpi-value {
        color: #1E1E1E;
        font-size: 2rem;
        font-weight: 800;
        margin-top: 4px;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #6E0000 0%, #990000 100%);
    }
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] h3 {
        color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] img {
        border-radius: 50%;
        background: #FFFFFF;
        padding: 4px;
        border: 3px solid #D4AF37;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    }

    /* Buttons */
    .stButton > button {
        background-color: #A60000 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.55rem 1.4rem !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 10px rgba(166, 0, 0, 0.25) !important;
    }
    .stButton > button:hover {
        background-color: #7A0000 !important;
