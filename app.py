import streamlit as st
from pymongo import MongoClient
import pandas as pd
import plotly.express as px
from datetime import datetime, timezone
import random
import hashlib
import secrets
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="CampusFix | IoBM Smart Maintenance Portal",
    page_icon="app_icon.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM IOBM CRIMSON RED & GOLD THEME CSS ---
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(rgba(248, 249, 250, 0.92), rgba(248, 249, 250, 0.94)),
                    url("https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=1600&q=80");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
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
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #6E0000 0%, #990000 100%);
    }
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] h3 {
        color: #FFFFFF !important;
    }
    /* Keep alert boxes inside sidebar high-contrast and readable */
    [data-testid="stSidebar"] [data-testid="stAlert"] p,
    [data-testid="stSidebar"] [data-testid="stAlert"] span,
    [data-testid="stSidebar"] [data-testid="stAlert"] div {
        color: #1E1E1E !important;
    }
    [data-testid="stSidebar"] input {
        color: #1E1E1E !important;
        background-color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] img {
        border-radius: 50%;
        background: #FFFFFF;
        padding: 4px;
        border: 3px solid #D4AF37;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    }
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
    }
    .section-header {
        color: #8B0000;
        font-size: 1.3rem;
        font-weight: 700;
        border-bottom: 2px solid rgba(139, 0, 0, 0.15);
        padding-bottom: 6px;
        margin-top: 12px;
        margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)

# --- SECRETS & PASSWORD HELPERS ---
try:
    MONGO_URI = st.secrets["MONGO_URI"]
except Exception:
    MONGO_URI = os.getenv("MONGO_URI", "")

try:
    ADMIN_PIN = st.secrets["ADMIN_PASSWORD"]
except Exception:
    ADMIN_PIN = os.getenv("ADMIN_PASSWORD", "iobm2026")

def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
    return salt, digest

def verify_password(password: str, salt: str, stored_hash: str) -> bool:
    _, candidate_hash = hash_password(password, salt)
    return secrets.compare_digest(candidate_hash, stored_hash)

# --- SESSION STATE ---
if "user" not in st.session_state:
    st.session_state.user = None

# --- MONGODB CONNECTION ---
@st.cache_resource
def init_connection():
    return MongoClient(
        MONGO_URI,
        tls=True,
        tlsAllowInvalidCertificates=True,
        serverSelectionTimeoutMS=8000
    )

try:
    if not MONGO_URI:
        st.error("⚠️ MONGO_URI not found in Streamlit Secrets.")
        st.stop()
    client = init_connection()
    db = client["campusfix_db"]
    tickets_col = db["tickets"]
    users_col = db["users"]
except Exception as e:
    st.error(f"Database Connection Error: {e}")
    st.stop()

# =========================================================
# PRE-LOGIN GATE (LIKE MYIOBM PORTAL)
# =========================================================
if st.session_state.user is None:
    with st.sidebar:
        col_l, col_m, col_r = st.columns([1, 2, 1])
        with col_m:
            st.image("logo.png", width="stretch")
        st.markdown("""
            <div style="text-align:center; padding: 6px 5px 14px 5px;">
                <h3 style="margin:0; font-weight:800;">CAMPUSFIX</h3>
                <p style="font-size:0.8rem; opacity:0.9; margin-top:4px;">Institute of Business Management</p>
            </div>
        """, unsafe_allow_html=True)
        st.info("🔒 Sign in with your student/faculty account or create a new password to access the portal.")
        st.markdown("""
            <div style="background: rgba(0,0,0,0.22); padding: 12px; border-radius: 10px; font-size: 0.82rem; color: white; margin-top: 8px;">
                <strong>Portal Access Rules</strong><br>
                • <strong>Students & Faculty:</strong> Create account, view analytics & raise tickets<br>
                • <strong>Admin / Technician:</strong> Manage & update ticket statuses
            </div>
        """, unsafe_allow_html=True)
        st.markdown("---")
        st.markdown("""
            <div style="background: rgba(0,0,0,0.22); padding: 12px; border-radius: 10px; font-size: 0.82rem; color: white;">
                <strong>ADBMS Lab Project</strong><br>
                • Mehma Aasim<br>
                • Areeba Shaikh<br>
                • Kainat<br>
                • Iqra
            </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="iobm-banner">
        <div>
            <h1>🏛️ IoBM CampusFix Portal</h1>
            <p>Sign in with your portal credentials or create a student account to continue</p>
        </div>
        <div class="iobm-badge">
            🔐 Portal Authentication<br>
            <span style="font-size:0.78rem; font-weight:400;">Korangi Creek Campus</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    _, center_col, _ = st.columns([1, 1.6, 1])
    with center_col:
        auth_tab1, auth_tab2, auth_tab3 = st.tabs(["🔑 Sign In", "🎓 Create Student Account", "🛡️ Admin / Technician"])

        # --- TAB 1: USER SIGN IN ---
        with auth_tab1:
            with st.form("login_form"):
                login_email = st.text_input("IoBM Email or Student ID", placeholder="e.g., 20251-37907 or name@iobm.edu.pk")
                login_pass = st.text_input("Password", type="password", placeholder="Enter your password")
                login_btn = st.form_submit_button("Sign In to Portal")

                if login_btn:
                    identifier = login_email.strip().lower()
                    if not identifier or not login_pass:
                        st.warning("Please enter both your ID/email and password.")
                    else:
                        doc = users_col.find_one({"email": identifier})
                        if doc and verify_password(login_pass, doc.get("salt", ""), doc.get("password_hash", "")):
                            st.session_state.user = {
                                "name": doc["name"],
                                "email": doc["email"],
                                "role": doc.get("role", "Student")
                            }
                            st.rerun()
                        else:
                            st.error("Invalid credentials. If you are new, create an account in the 'Create Student Account' tab.")

        # --- TAB 2: STUDENT / FACULTY SELF-REGISTRATION ---
        with auth_tab2:
            with st.form("register_form"):
                reg_name = st.text_input("Full Name", placeholder="e.g., Mehma Aasim")
                reg_email = st.text_input("Student ID or IoBM Email", placeholder="e.g., 20251-37907")
                reg_role = st.selectbox("Account Type", ["Student", "Faculty"])
                reg_pass = st.text_input("Create Password", type="password", placeholder="At least 6 characters")
                reg_pass2 = st.text_input("Confirm Password", type="password", placeholder="Re-enter password")
                reg_btn = st.form_submit_button("Create Account & Save")

                if reg_btn:
                    clean_email = reg_email.strip().lower()
                    if not reg_name.strip() or not clean_email or not reg_pass:
                        st.warning("Please fill in all required fields.")
                    elif
