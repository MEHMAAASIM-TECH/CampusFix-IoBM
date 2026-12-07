import streamlit as st
from pymongo import MongoClient
import pandas as pd
import plotly.express as px
from datetime import datetime, timezone
import random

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

# --- MONGODB CONNECTION ---
MONGO_URI = "mongodb+srv://mehmaasim_db_user:TBWbAqaFRGnwwnau@cluster0.qeydfso.mongodb.net/?retryWrites=true&w=majority"

@st.cache_resource
def init_connection():
    return MongoClient(
        MONGO_URI,
        tls=True,
        tlsAllowInvalidCertificates=True
    )
    
try:
    client = init_connection()
    db = client["campusfix_db"]
    tickets_col = db["tickets"]
except Exception as e:
    st.error(f"Database Connection Error: {e}")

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
    # Campus Banner Image Strip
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
    resolved_tickets = tickets_col.count_documents({"status": {"$in": ["Resolved", "Closed"]}})

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="kpi-card" style="border-left-color: #8B0000;">
            <div class="kpi-title">Total Tickets</div>
            <div class="kpi-value">{total_tickets}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="kpi-card" style="border-left-color: #DC3545;">
            <div class="kpi-title">🔴 Open Issues</div>
            <div class="kpi-value">{open_tickets}</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="kpi-card" style="border-left-color: #FFC107;">
            <div class="kpi-title">🟡 In-Progress</div>
            <div class="kpi-value">{in_progress}</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="kpi-card" style="border-left-color: #198754;">
            <div class="kpi-title">🟢 Resolved / Closed</div>
            <div class="kpi-value">{resolved_tickets}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Aggregation Charts
    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="section-header">📊 Tickets by Category ($group)</div>', unsafe_allow_html=True)
        cat_pipeline = [{"$group": {"_id": "$category", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}]
        cat_data = list(tickets_col.aggregate(cat_pipeline))
        if cat_data:
            df_cat = pd.DataFrame(cat_data).rename(columns={"_id": "Category", "count": "Tickets"})
            fig_cat = px.bar(
                df_cat, x="Category", y="Tickets",
                color="Tickets",
                color_continuous_scale=["#F5B7B1", "#C8102E", "#7A0000"],
                text_auto=True
            )
            fig_cat.update_layout(plot_bgcolor="white", paper_bgcolor="white", showlegend=False, height=360)
            st.plotly_chart(fig_cat, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">🚨 Tickets by Priority ($group)</div>', unsafe_allow_html=True)
        prio_pipeline = [{"$group": {"_id": "$priority", "count": {"$sum": 1}}}]
        prio_data = list(tickets_col.aggregate(prio_pipeline))
        if prio_data:
            df_prio = pd.DataFrame(prio_data).rename(columns={"_id": "Priority", "count": "Tickets"})
            fig_prio = px.pie(
                df_prio, names="Priority", values="Tickets",
                hole=0.48,
                color="Priority",
                color_discrete_map={
                    "Critical": "#7A0000",
                    "High": "#C8102E",
                    "Medium": "#E67E22",
                    "Low": "#D4AF37"
                }
            )
            fig_prio.update_layout(paper_bgcolor="white", height=360)
            st.plotly_chart(fig_prio, use_container_width=True)

    # Recent Activity Feed
    st.markdown('<div class="section-header">🕒 Live Campus Ticket Feed</div>', unsafe_allow_html=True)
    recent_docs = list(tickets_col.find({}, {"_id": 0, "ticket_id": 1, "category": 1, "priority": 1, "location": 1, "status": 1, "description": 1}).sort("created_at", -1).limit(8))
    if recent_docs:
        st.dataframe(pd.DataFrame(recent_docs), use_container_width=True, hide_index=True)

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
        
        description = st.text_area("Issue Description", placeholder="Describe the issue clearly so our maintenance team can respond quickly...")
        submitted = st.form_submit_button("🚀 Submit Maintenance Ticket")

        if submitted:
            if reporter_name and location and description:
                now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                new_id = f"TICK-2026-{random.randint(200, 999)}"
                new_doc = {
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
                }
                tickets_col.insert_one(new_doc)
                st.success(f"✅ Ticket **{new_id}** has been logged into MongoDB Atlas!")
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
        st.info("No tickets match the selected filters.")
    else:
        for t in tickets:
            with st.expander(f"🎫 {t['ticket_id']} | {t['category']} — {t['location']} ({t['status']})"):
                c1, c2, c3 = st.columns([2, 1, 1])
                with c1:
                    st.write(f"**Description:** {t['description']}")
                    st.caption(f"Reported by: {t.get('created_by', {}).get('name', 'N/A')} ({t.get('created_by', {}).get('role', '')}) | Technician: {t.get('assigned_technician', {}).get('name', 'Unassigned')}")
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
                            {
                                "$set": {"status": new_status},
                                "$push": {"status_history": {"status": new_status, "updated_at": now_iso}}
                            }
                        )
                        st.success(f"Updated {t['ticket_id']} to {new_status}!")
                        st.rerun()