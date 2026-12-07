# 🏛️ CampusFix — IoBM Smart Maintenance & Facility Portal

A real-time campus maintenance ticketing and analytics web application built for the **Institute of Business Management (IoBM — Korangi Creek Campus)** using **Python**, **Streamlit**, **MongoDB Atlas**, and **Plotly**.

---

## ✨ Key Features

* **📊 Live Analytics Dashboard:** Real-time KPI cards tracking **Total**, **Open**, **In-Progress**, and **Resolved / Closed** tickets, powered by MongoDB `$group` aggregation pipelines and interactive Plotly bar & donut charts.
* **➕ Raise New Ticket:** Streamlined ticket submission form capturing reporter details, role, maintenance category, campus building/room, urgency priority, technician assignment, and timestamped status history.
* **📋 Manage & Update Tickets:** Filterable ticket queue by status and category with live technician/admin status updates (`Open`, `In-Progress`, `Resolved`, `Closed`) and automatic audit history logging.
* **🎨 Custom IoBM Branding:** Styled with a custom crimson red and gold theme, blended campus banner, custom favicon (`app_icon.png`), and sidebar emblem (`logo.png`).
* **🔐 Secure Cloud Configuration:** Database connection string (`MONGO_URI`) managed safely via Streamlit Secrets rather than hardcoded credentials.

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend & UI** | Streamlit, Custom CSS |
| **Database** | MongoDB Atlas (`campusfix_db` → `tickets`) |
| **Backend Driver** | PyMongo |
| **Data & Visualization** | Pandas, Plotly Express |
| **Hosting & Version Control** | GitHub, Streamlit Community Cloud |

---

## 📁 Project Structure

```text
CampusFix-IoBM/
├── app.py              # Main Streamlit application (Dashboard, Ticket Creation, Management)
├── seed_data.py        # Script to populate MongoDB Atlas with sample maintenance tickets
├── logo.png            # Sidebar emblem for IoBM CampusFix
├── app_icon.png        # Browser tab / page icon
└── requirements.txt    # Python dependencies
