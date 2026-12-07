from pymongo import MongoClient
import os

# Reads from environment variable if set; placeholder keeps credentials safe on public GitHub
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb+srv://<db_username>:<db_password>@cluster0.qeydfso.mongodb.net/?retryWrites=true&w=majority"
)

client = MongoClient(MONGO_URI, tls=True, tlsAllowInvalidCertificates=True)
db = client["campusfix_db"]
tickets_col = db["tickets"]

# Comprehensive 12-ticket mock dataset for IoBM CampusFix Portal
sample_tickets = [
    {
        "ticket_id": "TICK-2026-101",
        "category": "Electrical",
        "priority": "High",
        "description": "Projector power socket sparking in lecture hall.",
        "location": "Main Building, Room 204",
        "status": "Open",
        "created_by": {"name": "Areeba Shaikh", "role": "Student"},
        "assigned_technician": {"name": "Ali Khan"},
        "status_history": [{"status": "Open", "updated_at": "2026-11-14T08:00:00Z"}],
        "created_at": "2026-11-14T08:00:00Z"
    },
    {
        "ticket_id": "TICK-2026-102",
        "category": "Plumbing",
        "priority": "Critical",
        "description": "Water leakage near the corridor washrooms causing slip hazard.",
        "location": "Library Block, Ground Floor",
        "status": "In-Progress",
        "created_by": {"name": "Kainat", "role": "Student"},
        "assigned_technician": {"name": "Kamran Ahmed"},
        "status_history": [
            {"status": "Open", "updated_at": "2026-11-14T08:30:00Z"},
            {"status": "In-Progress", "updated_at": "2026-11-14T09:00:00Z"}
        ],
        "created_at": "2026-11-14T08:30:00Z"
    },
    {
        "ticket_id": "TICK-2026-103",
        "category": "IT Equipment",
        "priority": "Medium",
        "description": "Wi-Fi router connectivity dropping frequently during lectures.",
        "location": "CS Department Lab 2",
        "status": "Resolved",
        "created_by": {"name": "Mehma Aasim", "role": "Student"},
        "assigned_technician": {"name": "Bilal Khan"},
        "status_history": [
            {"status": "Open", "updated_at": "2026-11-13T10:00:00Z"},
            {"status": "Resolved", "updated_at": "2026-11-13T12:00:00Z"}
        ],
        "created_at": "2026-11-13T10:00:00Z"
    },
    {
        "ticket_id": "TICK-2026-104",
        "category": "Furniture",
        "priority": "Low",
        "description": "Broken chair leg and loose armrest in the collaborative study area.",
        "location": "Student Activity Center",
        "status": "Open",
        "created_by": {"name": "Iqra", "role": "Student"},
        "assigned_technician": {"name": "Ali Khan"},
        "status_history": [{"status": "Open", "updated_at": "2026-11-14T10:15:00Z"}],
        "created_at": "2026-11-14T10:15:00Z"
    },
    {
        "ticket_id": "TICK-2026-105",
        "category": "HVAC / AC",
        "priority": "High",
        "description": "Air conditioner making loud mechanical noises and failing to cool.",
        "location": "Executive Boardroom",
        "status": "In-Progress",
        "created_by": {"name": "Dr. Farhan", "role": "Faculty"},
        "assigned_technician": {"name": "Kamran Ahmed"},
        "status_history": [
            {"status": "Open", "updated_at": "2026-11-14T11:00:00Z"},
            {"status": "In-Progress", "updated_at": "2026-11-14T11:30:00Z"}
        ],
        "created_at": "2026-11-14T11:00:00Z"
    },
    {
        "ticket_id": "TICK-2026-106",
        "category": "Network",
        "priority": "Critical",
        "description": "Main Ethernet switch port failure affecting student registration kiosks.",
        "location": "Administration Block, Room 101",
        "status": "Open",
        "created_by": {"name": "Registrar Office", "role": "Staff"},
        "assigned_technician": {"name": "Bilal Khan"},
        "status_history": [{"status": "Open", "updated_at": "2026-11-14T11:45:00Z"}],
        "created_at": "2026-11-14T11:45:00Z"
    },
    {
        "ticket_id": "TICK-2026-107",
        "category": "Security / CCTV",
        "priority": "High",
        "description": "Corridor surveillance camera feed is offline or flickering.",
        "location": "Business Block, 3rd Floor East Wing",
        "status": "Resolved",
        "created_by": {"name": "Security Desk", "role": "Staff"},
        "assigned_technician": {"name": "Tariq Malik"},
        "status_history": [
            {"status": "Open", "updated_at": "2026-11-12T09:00:00Z"},
            {"status": "Resolved", "updated_at": "2026-11-12T14:00:00Z"}
        ],
        "created_at": "2026-11-12T09:00:00Z"
    },
    {
        "ticket_id": "TICK-2026-108",
        "category": "Electrical",
        "priority": "Medium",
        "description": "Fluorescent ceiling lights flickering continuously causing eye strain.",
        "location": "Faculty Lounge",
        "status": "Resolved",
        "created_by": {"name": "Prof. Yasmin", "role": "Faculty"},
        "assigned_technician": {"name": "Ali Khan"},
        "status_history": [
            {"status": "Open", "updated_at": "2026-11-11T13:00:00Z"},
            {"status": "Resolved", "updated_at": "2026-11-11T16:00:00Z"}
        ],
        "created_at": "2026-11-11T13:00:00Z"
    },
    {
        "ticket_id": "TICK-2026-109",
        "category": "Plumbing",
        "priority": "Medium",
        "description": "Blocked washbasin drain pipe in the faculty restrooms.",
        "location": "Management Sciences Building, 2nd Floor",
        "status": "Closed",
        "created_by": {"name": "Ahmed Raza", "role": "Student"},
        "assigned_technician": {"name": "Kamran Ahmed"},
        "status_history": [
            {"status": "Open", "updated_at": "2026-11-10T09:30:00Z"},
            {"status": "In-Progress", "updated_at": "2026-11-10T10:00:00Z"},
            {"status": "Closed", "updated_at": "2026-11-10T14:00:00Z"}
        ],
        "created_at": "2026-11-10T09:30:00Z"
    },
    {
        "ticket_id": "TICK-2026-110",
        "category": "IT Equipment",
        "priority": "High",
        "description": "Laboratory desktop workstation graphics driver crash on boot.",
        "location": "AI & Data Science Lab 3",
        "status": "Open",
        "created_by": {"name": "Mehma Aasim", "role": "Student"},
        "assigned_technician": {"name": "Bilal Khan"},
        "status_history": [{"status": "Open", "updated_at": "2026-11-14T12:00:00Z"}],
        "created_at": "2026-11-14T12:00:00Z"
    },
    {
        "ticket_id": "TICK-2026-111",
        "category": "HVAC / AC",
        "priority": "Critical",
        "description": "Server room cooling unit temperature warning threshold exceeded.",
        "location": "Data Center Basement",
        "status": "In-Progress",
        "created_by": {"name": "IT Infrastructure Team", "role": "Staff"},
        "assigned_technician": {"name": "Kamran Ahmed"},
        "status_history": [
            {"status": "Open", "updated_at": "2026-11-14T12:15:00Z"},
            {"status": "In-Progress", "updated_at": "2026-11-14T12:25:00Z"}
        ],
        "created_at": "2026-11-14T12:15:00Z"
    },
    {
        "ticket_id": "TICK-2026-112",
        "category": "Furniture",
        "priority": "Low",
        "description": "Missing whiteboard eraser and marker tray in seminar room.",
        "location": "Main Auditorium Seminar Hall B",
        "status": "Resolved",
        "created_by": {"name": "Areeba Shaikh", "role": "Student"},
        "assigned_technician": {"name": "Ali Khan"},
        "status_history": [
            {"status": "Open", "updated_at": "2026-11-09T08:00:00Z"},
            {"status": "Resolved", "updated_at": "2026-11-09T11:00:00Z"}
        ],
        "created_at": "2026-11-09T08:00:00Z"
    }
]

if __name__ == "__main__":
    if "<db_username>" in MONGO_URI:
        print("⚠️ Set your MONGO_URI environment variable before running seed_data.py.")
    else:
        for doc in sample_tickets:
            tickets_col.update_one({"ticket_id": doc["ticket_id"]}, {"$set": doc}, upsert=True)
        print("🚀 Successfully seeded 12 professional mock records into MongoDB Atlas!")
