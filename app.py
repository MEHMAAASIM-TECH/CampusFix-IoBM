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
    .iobm-logo-circle {
        background: #FFFFFF;
        color: #8B0000 !important;
        width: 74px;
        height: 74px;
        border-radius: 50%;
        margin: 0 auto 12px auto;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        font-weight: 900;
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
    }

    /* Section Headers */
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

# --- MONGODB CONNECTION ---
try:
    MONGO_URI = st.secrets["MONGO_URI"]
except Exception:
    MONGO_URI = os.getenv("MONGO_URI", "")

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
except Exception as e:
    st.error(f"Database Connection Error: {e}")
    st.stop()

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("""
        <div style="text-align:center; padding: 12px 5px 18px 5px;">
            <div class="iobm-logo-circle">IoBM</div>
            <h3 style="margin:0; font-weight:800;">CAMPUSFIX</h3>
            <p style="font-size:0.8rem; opacity:0.9; margin-top:4px;">Institute of Business Management</p>
        </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    menu = st.radio(
        "PORTAL NAVIGATION",
        ["📊 Live Analytics Dashboard", "➕ Raise New Ticket", "📋 Manage & Update Tickets"]
    )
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

# --- HERO BANNER ---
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
            reporter_name = st.text_input("Your Name", placeholder="e.g., Mehma Aasim")
            reporter_role = st.selectbox("Role", ["Student", "Faculty", "Staff", "Administration"])
            category = st.selectbox("Maintenance Category", ["Electrical", "Plumbing", "IT Equipment", "HVAC / AC", "Network", "Furniture", "Security / CCTV"])
        with col2:
            location = st.text_input("Campus Building / Room", placeholder="e.g., CBM Building, Lab 4")
            priority = st.selectbox("Urgency Priority", ["Low", "Medium", "High", "Critical"])
            tech_name = st.selectbox("Assign Technician", ["Ali Khan", "Kamran Ahmed", "Bilal Khan", "Tariq Malik"])
        description = st.text_area("Issue Description", placeholder="Describe the issue clearly...")
        submitted = st.form_submit_button("🚀 Submit Maintenance Ticket")

        if submitted:
            if reporter_name and location and description:
                now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                new_id = f"TICK-2026-{random.randint(200, 999)}"
                tickets_col.insert_one({
                    "ticket_id": new_id,
                    "category": category,
                    "priority": priority,
                    "description": description,
                    "location": location,
                    "status": "Open",
                    "created_by": {"name": reporter_name, "role": reporter_role},
                    "assigned_technician": {"name": tech_name},
                    "status_history": [{"status": "Open", "updated_at": now_iso}],
                    "created_at": now_iso
                })
                st.success(f"✅ Ticket **{new_id}** logged into MongoDB Atlas!")
                st.balloons()
            else:
                st.warning("⚠️ Please fill in your name, location, and description.")

# =========================================================
# 3. MANAGE & UPDATE TICKETS
# =========================================================
elif menu == "📋 Manage & Update Tickets":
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
                c1, c2, c3 = st.columns([2, 1, 1])
                with c1:
                    st.write(f"**Description:** {t['description']}")
                    st.caption(f"Reported by: {t.get('created_by', {}).get('name', 'N/A')} | Technician: {t.get('assigned_technician', {}).get('name', 'Unassigned')}")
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
                        st.success(f"Updated {t['ticket_id']} to {new_status}!")
                        st.rerun()
