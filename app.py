import streamlit as st
from pymongo import MongoClient
import ssl
import certifi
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
    [data-testid="stSidebar"] [data-testid="stAlert"],
    [data-testid="stSidebar"] [data-testid="stAlert"] * {
        color: #111111 !important;
    }
    [data-testid="stSidebar"] [data-testid="stAlert"] {
        background-color: #FFF8E7 !important;
        border-left: 4px solid #D4AF37 !important;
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

# --- SAMPLE DATA SEEDER ---
def seed_sample_data(users_collection, tickets_collection):
    sample_users = [
        {"name": "Mehma Aasim", "email": "20251-37907", "role": "Student", "password": "password123", "created_at": "2026-12-01T08:30:00Z"},
        {"name": "Areeba Shaikh", "email": "20241-35796", "role": "Student", "password": "password123", "created_at": "2026-12-01T09:00:00Z"},
        {"name": "Kainat Tariq", "email": "kainat@iobm.edu.pk", "role": "Student", "password": "password123", "created_at": "2026-12-02T10:15:00Z"},
        {"name": "Iqra Siddiqui", "email": "iqra@iobm.edu.pk", "role": "Student", "password": "password123", "created_at": "2026-12-02T11:00:00Z"},
        {"name": "Dr. Salman Raza", "email": "salman.raza@iobm.edu.pk", "role": "Faculty", "password": "password123", "created_at": "2026-12-03T08:00:00Z"},
    ]

    for u in sample_users:
        if not users_collection.find_one({"email": u["email"]}):
            salt, pwd_hash = hash_password(u["password"])
            users_collection.insert_one({
                "name": u["name"],
                "email": u["email"],
                "role": u["role"],
                "salt": salt,
                "password_hash": pwd_hash,
                "created_at": u["created_at"]
            })

    if tickets_collection.count_documents({}) == 0:
        sample_tickets = [
            {
                "ticket_id": "TICK-2026-101",
                "category": "IT Equipment",
                "priority": "High",
                "description": "Projector in Computing Lab 3 flickers intermittently during lectures.",
                "location": "Computing Block, Lab 3",
                "status": "Open",
                "created_by": {"name": "Mehma Aasim", "email": "20251-37907", "role": "Student"},
                "assigned_technician": {"name": "Kamran Ahmed"},
                "status_history": [
                    {"status": "Open", "updated_at": "2026-12-04T09:10:00Z"}
                ],
                "created_at": "2026-12-04T09:10:00Z"
            },
            {
                "ticket_id": "TICK-2026-102",
                "category": "HVAC / AC",
                "priority": "Critical",
                "description": "Central air conditioning unit in Main Auditorium not cooling adequately.",
                "location": "Main Auditorium",
                "status": "In-Progress",
                "created_by": {"name": "Dr. Salman Raza", "email": "salman.raza@iobm.edu.pk", "role": "Faculty"},
                "assigned_technician": {"name": "Ali Khan"},
                "status_history": [
                    {"status": "Open", "updated_at": "2026-12-04T11:20:00Z"},
                    {"status": "In-Progress", "updated_at": "2026-12-05T08:45:00Z"}
                ],
                "created_at": "2026-12-04T11:20:00Z"
            },
            {
                "ticket_id": "TICK-2026-103",
                "category": "Network",
                "priority": "High",
                "description": "Campus Wi-Fi access point drops packets frequently on the 2nd floor.",
                "location": "CBM Building, 2nd Floor",
                "status": "In-Progress",
                "created_by": {"name": "Areeba Shaikh", "email": "20241-35796", "role": "Student"},
                "assigned_technician": {"name": "Bilal Khan"},
                "status_history": [
                    {"status": "Open", "updated_at": "2026-12-05T10:05:00Z"},
                    {"status": "In-Progress", "updated_at": "2026-12-05T14:30:00Z"}
                ],
                "created_at": "2026-12-05T10:05:00Z"
            },
            {
                "ticket_id": "TICK-2026-104",
                "category": "Electrical",
                "priority": "Medium",
                "description": "Two wall power sockets near study tables in Library Reading Hall are loose.",
                "location": "Central Library, Reading Hall",
                "status": "Resolved",
                "created_by": {"name": "Kainat Tariq", "email": "kainat@iobm.edu.pk", "role": "Student"},
                "assigned_technician": {"name": "Ali Khan"},
                "status_history": [
                    {"status": "Open", "updated_at": "2026-12-06T09:00:00Z"},
                    {"status": "In-Progress", "updated_at": "2026-12-06T12:15:00Z"},
                    {"status": "Resolved", "updated_at": "2026-12-06T16:40:00Z"}
                ],
                "created_at": "2026-12-06T09:00:00Z"
            },
            {
                "ticket_id": "TICK-2026-105",
                "category": "Plumbing",
                "priority": "High",
                "description": "Water leakage under washbasin in Ground Floor washroom near Cafeteria.",
                "location": "Student Center, Ground Floor",
                "status": "Open",
                "created_by": {"name": "Iqra Siddiqui", "email": "iqra@iobm.edu.pk", "role": "Student"},
                "assigned_technician": {"name": "Tariq Malik"},
                "status_history": [
                    {"status": "Open", "updated_at": "2026-12-07T10:50:00Z"}
                ],
                "created_at": "2026-12-07T10:50:00Z"
            },
            {
                "ticket_id": "TICK-2026-106",
                "category": "Furniture",
                "priority": "Low",
                "description": "Three desk chairs in Classroom LR-08 need wheel and backrest tightening.",
                "location": "North Wing, Room LR-08",
                "status": "Closed",
                "created_by": {"name": "Mehma Aasim", "email": "20251-37907", "role": "Student"},
                "assigned_technician": {"name": "Tariq Malik"},
                "status_history": [
                    {"status": "Open", "updated_at": "2026-12-08T08:20:00Z"},
                    {"status": "Resolved", "updated_at": "2026-12-08T15:10:00Z"},
                    {"status": "Closed", "updated_at": "2026-12-09T09:00:00Z"}
                ],
                "created_at": "2026-12-08T08:20:00Z"
            },
            {
                "ticket_id": "TICK-2026-107",
                "category": "Security / CCTV",
                "priority": "Critical",
                "description": "Entrance corridor CCTV camera feed offline near East Gate parking.",
                "location": "East Gate Corridor",
                "status": "In-Progress",
                "created_by": {"name": "Dr. Salman Raza", "email": "salman.raza@iobm.edu.pk", "role": "Faculty"},
                "assigned_technician": {"name": "Kamran Ahmed"},
                "status_history": [
                    {"status": "Open", "updated_at": "2026-12-10T13:00:00Z"},
                    {"status": "In-Progress", "updated_at": "2026-12-10T14:25:00Z"}
                ],
                "created_at": "2026-12-10T13:00:00Z"
            },
            {
                "ticket_id": "TICK-2026-108",
                "category": "IT Equipment",
                "priority": "Medium",
                "description": "Workstation PC #14 in Database Lab fails to boot into OS.",
                "location": "Computing Block, Database Lab",
                "status": "Resolved",
                "created_by": {"name": "Areeba Shaikh", "email": "20241-35796", "role": "Student"},
                "assigned_technician": {"name": "Bilal Khan"},
                "status_history": [
                    {"status": "Open", "updated_at": "2026-12-11T09:40:00Z"},
                    {"status": "Resolved", "updated_at": "2026-12-11T13:55:00Z"}
                ],
                "created_at": "2026-12-11T09:40:00Z"
            }
        ]
        tickets_collection.insert_many(sample_tickets)

# --- SESSION STATE ---
if "user" not in st.session_state:
    st.session_state.user = None

# --- MONGODB CONNECTION ---
@st.cache_resource
def init_connection():
    _ = ssl.create_default_context(cafile=certifi.where())
    return MongoClient(
        MONGO_URI,
        tls=True,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=10000
    )

try:
    if not MONGO_URI:
        st.error("⚠️ MONGO_URI not found in Streamlit Secrets.")
        st.stop()
    client = init_connection()
    db = client["campusfix_db"]
    tickets_col = db["tickets"]
    users_col = db["users"]
    seed_sample_data(users_col, tickets_col)
except Exception as e:
    st.error(f"Database Connection Error: {e}")
    st.stop()

# =========================================================
# SIDEBAR & LOGIN PORTAL
# =========================================================
current_user = st.session_state.user
is_admin = bool(current_user and current_user.get("role") in ["Admin", "Technician"])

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

    if current_user is None:
        st.info("Sign in with your account or create a password to enter CampusFix.")
        st.markdown("""
            <div style="background: rgba(0,0,0,0.22); padding: 12px; border-radius: 10px; font-size: 0.82rem; color: white; margin-top: 8px;">
                <strong>Portal Access Rules</strong><br>
                • <strong>Students & Faculty:</strong> Sign up, view analytics & raise tickets<br>
                • <strong>Admin / Technician:</strong> Manage & update ticket statuses
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div style="background: rgba(0,0,0,0.25); padding: 10px 12px; border-radius: 10px; font-size: 0.82rem; color: white; margin-bottom: 10px;">
                <strong>Signed in as:</strong> {current_user['name']}<br>
                <strong>Role:</strong> {current_user['role']}
            </div>
        """, unsafe_allow_html=True)

        if st.button("🚪 Sign Out"):
            st.session_state.user = None
            st.rerun()

        st.markdown("---")
        if is_admin:
            nav_options = ["📊 Live Analytics Dashboard", "➕ Raise New Ticket", "📋 Manage & Update Tickets"]
        else:
            nav_options = ["📊 Live Analytics Dashboard", "➕ Raise New Ticket"]

        menu = st.radio("PORTAL NAVIGATION", nav_options)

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

if current_user is None:
    st.markdown("""
    <div class="iobm-banner">
        <div>
            <h1>🏛️ IoBM CampusFix Login Portal</h1>
            <p>Sign in with your portal credentials or create a student account to access CampusFix</p>
        </div>
        <div class="iobm-badge">
            🔐 Login Portal<br>
            <span style="font-size:0.78rem; font-weight:400;">Korangi Creek Campus</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    _, center_col, _ = st.columns([1, 1.6, 1])
    with center_col:
        auth_tab1, auth_tab2, auth_tab3 = st.tabs(["🔑 Sign In", "🎓 Create Student Account", "🛡️ Admin / Technician"])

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
                    elif len(reg_pass) < 6:
                        st.warning("Password must be at least 6 characters.")
                    elif reg_pass != reg_pass2:
                        st.error("Passwords do not match.")
                    elif users_col.find_one({"email": clean_email}):
                        st.error("An account with this ID/email already exists. Please sign in.")
                    else:
                        salt, pwd_hash = hash_password(reg_pass)
                        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                        users_col.insert_one({
                            "name": reg_name.strip(),
                            "email": clean_email,
                            "role": reg_role,
                            "salt": salt,
                            "password_hash": pwd_hash,
                            "created_at": now_iso
                        })
                        st.session_state.user = {
                            "name": reg_name.strip(),
                            "email": clean_email,
                            "role": reg_role
                        }
                        st.success("Account created in MongoDB Atlas! Loading portal...")
                        st.rerun()

        with auth_tab3:
            with st.form("admin_login_form"):
                admin_name = st.text_input("Staff / Admin Name", value="Maintenance Admin")
                admin_pin = st.text_input("Admin / Technician PIN", type="password", placeholder="Enter Admin PIN")
                admin_btn = st.form_submit_button("Unlock Admin Portal")

                if admin_btn:
                    if admin_pin == ADMIN_PIN:
                        st.session_state.user = {
                            "name": admin_name.strip() or "Maintenance Admin",
                            "email": "admin@iobm.edu.pk",
                            "role": "Admin"
                        }
                        st.rerun()
                    else:
                        st.error("Invalid Admin PIN.")

    st.stop()

# =========================================================
# AUTHENTICATED PORTAL
# =========================================================
role_label = "🛡️ Admin / Technician" if is_admin else f"🎓 {current_user['role']}"
st.markdown(f"""
<div class="iobm-banner">
    <div>
        <h1>🏛️ IoBM CampusFix Portal</h1>
        <p>Smart Campus Infrastructure, Facility Operations & Real-Time Maintenance System</p>
    </div>
    <div class="iobm-badge">
        🟢 MongoDB Atlas Live<br>
        <span style="font-size:0.78rem; font-weight:400;">{role_label} • Korangi Creek</span>
    </div>
</div>
""", unsafe_allow_html=True)

# =========================================================
# 1. LIVE ANALYTICS DASHBOARD
# =========================================================
if menu == "📊 Live Analytics Dashboard":
    st.markdown('<div class="section-header">📈 Campus-Wide Maintenance Overview</div>', unsafe_allow_html=True)

    try:
        total_tickets = tickets_col.count_documents({})
        open_tickets = tickets_col.count_documents({"status": "Open"})
        in_progress = tickets_col.count_documents({"status": "In-Progress"})
        resolved_tickets = tickets_col.count_documents({"status": {"$in": ["Resolved", "Closed"]}})
    except Exception as e:
        st.error(f"Could not fetch data from MongoDB Atlas: {e}")
        st.stop()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="kpi-card" style="border-left-color:#8B0000;"><div class="kpi-title">Total Tickets</div><div class="kpi-value">{total_tickets}</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="kpi-card" style="border-left-color:#DC3545;"><div class="kpi-title">🔴 Open Issues</div><div class="kpi-value">{open_tickets}</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="kpi-card" style="border-left-color:#FFC107;"><div class="kpi-title">🟡 In-Progress</div><div class="kpi-value">{in_progress}</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="kpi-card" style="border-left-color:#198754;"><div class="kpi-title">🟢 Resolved / Closed</div><div class="kpi-value">{resolved_tickets}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="section-header">📊 Tickets by Category ($group)</div>', unsafe_allow_html=True)
        cat_data = list(tickets_col.aggregate([{"$group": {"_id": "$category", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}]))
        if cat_data:
            df_cat = pd.DataFrame(cat_data).rename(columns={"_id": "Category", "count": "Tickets"})
            fig_cat = px.bar(
                df_cat, x="Category", y="Tickets",
                color="Tickets",
                color_continuous_scale=["#F5B7B1", "#C8102E", "#7A0000"],
                text_auto=True
            )
            fig_cat.update_layout(plot_bgcolor="rgba(255,255,255,0.9)", paper_bgcolor="rgba(255,255,255,0.9)", showlegend=False, height=340)
            st.plotly_chart(fig_cat, width="stretch")

    with c2:
        st.markdown('<div class="section-header">🚨 Tickets by Priority ($group)</div>', unsafe_allow_html=True)
        prio_data = list(tickets_col.aggregate([{"$group": {"_id": "$priority", "count": {"$sum": 1}}}]))
        if prio_data:
            df_prio = pd.DataFrame(prio_data).rename(columns={"_id": "Priority", "count": "Tickets"})
            fig_prio = px.pie(
                df_prio, names="Priority", values="Tickets",
                hole=0.48,
                color="Priority",
                color_discrete_map={"Critical": "#7A0000", "High": "#C8102E", "Medium": "#E67E22", "Low": "#D4AF37"}
            )
            fig_prio.update_layout(paper_bgcolor="rgba(255,255,255,0.9)", height=340)
            st.plotly_chart(fig_prio, width="stretch")

    st.markdown('<div class="section-header">🕒 Live Campus Ticket Feed</div>', unsafe_allow_html=True)
    recent_docs = list(tickets_col.find({}, {"_id": 0, "ticket_id": 1, "category": 1, "priority": 1, "location": 1, "status": 1, "description": 1}).sort("created_at", -1))
    if recent_docs:
        st.dataframe(pd.DataFrame(recent_docs), width="stretch", hide_index=True)
    else:
        st.warning("Database connected, but the 'tickets' collection is currently empty.")

# =========================================================
# 2. RAISE NEW TICKET
# =========================================================
elif menu == "➕ Raise New Ticket":
    st.markdown('<div class="section-header">📝 Submit a Campus Maintenance Request</div>', unsafe_allow_html=True)
    with st.form("new_ticket_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            reporter_name = st.text_input("Your Name", value=current_user["name"])
            reporter_role = st.selectbox("Role", ["Student", "Faculty", "Staff", "Administration"], index=0 if current_user["role"] == "Student" else 1)
            category = st.selectbox("Maintenance Category", ["Electrical", "Plumbing", "IT Equipment", "HVAC / AC", "Network", "Furniture", "Security / CCTV"])
        with col2:
            location = st.text_input("Campus Building / Room", placeholder="e.g., CBM Building, Lab 4")
            priority = st.selectbox("Urgency Priority", ["Low", "Medium", "High", "Critical"])
            if is_admin:
                tech_name = st.selectbox("Assign Technician", ["Ali Khan", "Kamran Ahmed", "Bilal Khan", "Tariq Malik"])
            else:
                tech_name = "Pending Admin Assignment"
                st.text_input("Assigned Technician", value="Pending Admin Assignment", disabled=True)

        description = st.text_area("Issue Description", placeholder="Describe the issue clearly...")
        submitted = st.form_submit_button("🚀 Submit Maintenance Ticket")

        if submitted:
            if reporter_name.strip() and location.strip() and description.strip():
                now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                new_id = f"TICK-2026-{random.randint(200, 999)}"
                tickets_col.insert_one({
                    "ticket_id": new_id,
                    "category": category,
                    "priority": priority,
                    "description": description.strip(),
                    "location": location.strip(),
                    "status": "Open",
                    "created_by": {"name": reporter_name.strip(), "email": current_user["email"], "role": reporter_role},
                    "assigned_technician": {"name": tech_name},
                    "status_history": [{"status": "Open", "updated_at": now_iso}],
                    "created_at": now_iso
                })
                st.success(f"✅ Ticket **{new_id}** logged into MongoDB Atlas!")
                st.balloons()
            else:
                st.warning("⚠️ Please fill in your name, location, and description.")

# =========================================================
# 3. MANAGE & UPDATE TICKETS (ADMIN / TECHNICIAN ONLY)
# =========================================================
elif menu == "📋 Manage & Update Tickets":
    if not is_admin:
        st.error("🔒 Restricted Area: Only Admins and Technicians can manage or delete tickets.")
        st.stop()

    st.markdown('<div class="section-header">🛠️ Technician & Admin Ticket Management</div>', unsafe_allow_html=True)
    f1, f2 = st.columns(2)
    with f1:
        status_filter = st.selectbox("Filter by Status", ["All", "Open", "In-Progress", "Resolved", "Closed"])
    with f2:
        cat_filter = st.selectbox("Filter by Category", ["All", "Electrical", "Plumbing", "IT Equipment", "HVAC / AC", "Network", "Furniture", "Security / CCTV"])

    query = {}
    if status_filter != "All":
        query["status"] = status_filter
    if cat_filter != "All":
        query["category"] = cat_filter

    tickets = list(tickets_col.find(query).sort("created_at", -1))
    if not tickets:
        st.info("No tickets found.")
    else:
        for t in tickets:
            with st.expander(f"🎫 {t['ticket_id']} | {t['category']} — {t['location']} ({t['status']})"):
                c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
                with c1:
                    st.write(f"**Description:** {t['description']}")
                    st.caption(f"Reported by: {t.get('created_by', {}).get('name', 'N/A')} ({t.get('created_by', {}).get('role', 'User')}) | Technician: {t.get('assigned_technician', {}).get('name', 'Unassigned')}")
                with c2:
                    new_status = st.selectbox(
                        "Update Status",
                        ["Open", "In-Progress", "Resolved", "Closed"],
                        index=["Open", "In-Progress", "Resolved", "Closed"].index(t["status"]),
                        key=f"status_{t['ticket_id']}"
                    )
                with c3:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("Save Update", key=f"btn_{t['ticket_id']}"):
                        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                        tickets_col.update_one(
                            {"ticket_id": t["ticket_id"]},
                            {"$set": {"status": new_status}, "$push": {"status_history": {"status": new_status, "updated_at": now_iso}}}
                        )
                        st.success(f"Updated {t['ticket_id']}!")
                        st.rerun()
                with c4:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("🗑️ Delete", key=f"del_{t['ticket_id']}"):
                        tickets_col.delete_one({"ticket_id": t["ticket_id"]})
                        st.warning(f"Deleted {t['ticket_id']}")
                        st.rerun()
