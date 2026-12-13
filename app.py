import streamlit as st
from pymongo import MongoClient
import pandas as pd
import plotly.express as px
from datetime import datetime, timezone
import random
import hashlib
import secrets
import os

st.set_page_config(
    page_title="CampusFix | IoBM Smart Maintenance Portal",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {
        background-color: #F8F9FA;
    }
    .iobm-banner {
        background: linear-gradient(135deg, #8B0000 0%, #C8102E 65%, #D4AF37 100%);
        padding: 28px 32px;
        border-radius: 14px;
        color: white;
        margin-bottom: 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .iobm-banner h1 {
        color: #FFFFFF !important;
        margin: 0 !important;
        font-size: 2rem !important;
        font-weight: 800 !important;
    }
    .iobm-banner p {
        color: #FCE8E8 !important;
        margin: 4px 0 0 0 !important;
    }
    .kpi-card {
        background: #FFFFFF;
        border-left: 5px solid #8B0000;
        border-radius: 10px;
        padding: 16px 18px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }
    .kpi-title {
        color: #6C757D;
        font-size: 0.82rem;
        font-weight: 700;
        text-transform: uppercase;
    }
    .kpi-value {
        color: #1E1E1E;
        font-size: 1.8rem;
        font-weight: 800;
        margin-top: 4px;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #6E0000 0%, #990000 100%);
    }
    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] input {
        color: #1E1E1E !important;
    }
    .stButton > button {
        background-color: #A60000 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
</style>
""", unsafe_allow_html=True)

try:
    MONGO_URI = st.secrets["MONGO_URI"]
except Exception:
    MONGO_URI = os.getenv("MONGO_URI", "")

try:
    ADMIN_PIN = st.secrets["ADMIN_PASSWORD"]
except Exception:
    ADMIN_PIN = os.getenv("ADMIN_PASSWORD", "iobm2026")

def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
    return salt, digest

def verify_password(password, salt, stored_hash):
    _, candidate_hash = hash_password(password, salt)
    return secrets.compare_digest(candidate_hash, stored_hash)

if "user" not in st.session_state:
    st.session_state.user = None

@st.cache_resource
def init_connection():
    return MongoClient(MONGO_URI, serverSelectionTimeoutMS=10000)

if not MONGO_URI:
    st.error("MONGO_URI not found in Streamlit Secrets.")
    st.stop()

try:
    client = init_connection()
    db = client["campusfix_db"]
    tickets_col = db["tickets"]
    users_col = db["users"]
except Exception as e:
    st.error(f"Database Connection Error: {e}")
    st.stop()

# --- LOGIN PORTAL ---
if st.session_state.user is None:
    with st.sidebar:
        st.markdown("### CAMPUSFIX")
        st.write("Institute of Business Management")
        st.markdown("---")
        st.write("ADBMS Lab Project: Mehma Aasim, Areeba Shaikh, Kainat, Iqra")

    st.markdown("""
    <div class="iobm-banner">
        <div>
            <h1>IoBM CampusFix Portal</h1>
            <p>Sign in or create an account to continue</p>
        </div>
        <div>Korangi Creek Campus</div>
    </div>
    """, unsafe_allow_html=True)

    _, center_col, _ = st.columns([1, 1.5, 1])
    with center_col:
        tab1, tab2, tab3 = st.tabs(["Sign In", "Create Account", "Admin / Technician"])

        with tab1:
            with st.form("login_form"):
                login_email = st.text_input("Student ID or IoBM Email")
                login_pass = st.text_input("Password", type="password")
                if st.form_submit_button("Sign In"):
                    identifier = login_email.strip().lower()
                    doc = users_col.find_one({"email": identifier})
                    if doc and verify_password(login_pass, doc.get("salt", ""), doc.get("password_hash", "")):
                        st.session_state.user = {
                            "name": doc["name"],
                            "email": doc["email"],
                            "role": doc.get("role", "Student")
                        }
                        st.rerun()
                    else:
                        st.error("Invalid credentials.")

        with tab2:
            with st.form("register_form"):
                reg_name = st.text_input("Full Name")
                reg_email = st.text_input("Student ID or IoBM Email")
                reg_role = st.selectbox("Account Type", ["Student", "Faculty"])
                reg_pass = st.text_input("Create Password", type="password")
                reg_pass2 = st.text_input("Confirm Password", type="password")
                if st.form_submit_button("Create Account"):
                    clean_email = reg_email.strip().lower()
                    if not reg_name.strip() or not clean_email or not reg_pass:
                        st.warning("Please fill in all fields.")
                    elif len(reg_pass) < 6:
                        st.warning("Password must be at least 6 characters.")
                    elif reg_pass != reg_pass2:
                        st.error("Passwords do not match.")
                    elif users_col.find_one({"email": clean_email}):
                        st.error("Account already exists.")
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
                        st.rerun()

        with tab3:
            with st.form("admin_login_form"):
                admin_name = st.text_input("Staff / Admin Name", value="Maintenance Admin")
                admin_pin = st.text_input("Admin PIN", type="password")
                if st.form_submit_button("Unlock Admin Portal"):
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

# --- AUTHENTICATED PORTAL ---
current_user = st.session_state.user
is_admin = current_user.get("role") in ["Admin", "Technician"]

with st.sidebar:
    st.markdown("### CAMPUSFIX")
    st.write(f"Signed in as: {current_user['name']}")
    st.write(f"Role: {current_user['role']}")
    if st.button("Sign Out"):
        st.session_state.user = None
        st.rerun()
    st.markdown("---")
    nav_options = ["Live Analytics Dashboard", "Raise New Ticket"]
    if is_admin:
        nav_options.append("Manage & Update Tickets")
    menu = st.radio("Navigation", nav_options)

st.markdown(f"""
<div class="iobm-banner">
    <div>
        <h1>IoBM CampusFix Portal</h1>
        <p>Smart Campus Facility & Maintenance System</p>
    </div>
    <div>{current_user['role']} • Korangi Creek</div>
</div>
""", unsafe_allow_html=True)

if menu == "Live Analytics Dashboard":
    try:
        total_tickets = tickets_col.count_documents({})
        open_tickets = tickets_col.count_documents({"status": "Open"})
        in_progress = tickets_col.count_documents({"status": "In-Progress"})
        resolved_tickets = tickets_col.count_documents({"status": {"$in": ["Resolved", "Closed"]}})
    except Exception as e:
        st.error(f"Could not fetch data from MongoDB Atlas: {e}")
        st.stop()

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(f'<div class="kpi-card"><div class="kpi-title">Total Tickets</div><div class="kpi-value">{total_tickets}</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="kpi-card"><div class="kpi-title">Open Issues</div><div class="kpi-value">{open_tickets}</div></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="kpi-card"><div class="kpi-title">In-Progress</div><div class="kpi-value">{in_progress}</div></div>', unsafe_allow_html=True)
    c4.markdown(f'<div class="kpi-card"><div class="kpi-title">Resolved / Closed</div><div class="kpi-value">{resolved_tickets}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    ch1, ch2 = st.columns(2)
    with ch1:
        cat_data = list(tickets_col.aggregate([{"$group": {"_id": "$category", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}]))
        if cat_data:
            df_cat = pd.DataFrame(cat_data).rename(columns={"_id": "Category", "count": "Tickets"})
            st.plotly_chart(px.bar(df_cat, x="Category", y="Tickets", text_auto=True), width="stretch")

    with ch2:
        prio_data = list(tickets_col.aggregate([{"$group": {"_id": "$priority", "count": {"$sum": 1}}}]))
        if prio_data:
            df_prio = pd.DataFrame(prio_data).rename(columns={"_id": "Priority", "count": "Tickets"})
            st.plotly_chart(px.pie(df_prio, names="Priority", values="Tickets", hole=0.45), width="stretch")

    recent_docs = list(tickets_col.find({}, {"_id": 0, "ticket_id": 1, "category": 1, "priority": 1, "location": 1, "status": 1, "description": 1}).sort("created_at", -1))
    if recent_docs:
        st.dataframe(pd.DataFrame(recent_docs), width="stretch", hide_index=True)

elif menu == "Raise New Ticket":
    with st.form("new_ticket_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            reporter_name = st.text_input("Your Name", value=current_user["name"])
            reporter_role = st.selectbox("Role", ["Student", "Faculty", "Staff", "Administration"])
            category = st.selectbox("Category", ["Electrical", "Plumbing", "IT Equipment", "HVAC / AC", "Network", "Furniture", "Security / CCTV"])
        with col2:
            location = st.text_input("Campus Building / Room")
            priority = st.selectbox("Priority", ["Low", "Medium", "High", "Critical"])
            tech_name = st.selectbox("Assign Technician", ["Ali Khan", "Kamran Ahmed", "Bilal Khan", "Tariq Malik"]) if is_admin else "Pending Admin Assignment"

        description = st.text_area("Issue Description")
        if st.form_submit_button("Submit Ticket"):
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
                st.success(f"Ticket {new_id} submitted.")
            else:
                st.warning("Please fill in name, location, and description.")

elif menu == "Manage & Update Tickets":
    if not is_admin:
        st.error("Admins and Technicians only.")
        st.stop()

    tickets = list(tickets_col.find({}).sort("created_at", -1))
    for t in tickets:
        with st.expander(f"{t['ticket_id']} | {t['category']} — {t['location']} ({t['status']})"):
            st.write(t["description"])
            new_status = st.selectbox(
                "Status",
                ["Open", "In-Progress", "Resolved", "Closed"],
                index=["Open", "In-Progress", "Resolved", "Closed"].index(t["status"]),
                key=f"st_{t['ticket_id']}"
            )
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("Update", key=f"up_{t['ticket_id']}"):
                    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                    tickets_col.update_one(
                        {"ticket_id": t["ticket_id"]},
                        {"$set": {"status": new_status}, "$push": {"status_history": {"status": new_status, "updated_at": now_iso}}}
                    )
                    st.rerun()
            with col_b:
                if st.button("Delete", key=f"dl_{t['ticket_id']}"):
                    tickets_col.delete_one({"ticket_id": t["ticket_id"]})
                    st.rerun()
