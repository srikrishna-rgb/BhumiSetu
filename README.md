# BhumiSetu – Smart National Land Acquisition & Management Portal

**BhumiSetu** is a complete, responsive, full-stack web application built for hackathons and civic-tech demonstrations. It connects **Government Authorities**, **District Collectors**, **Revenue Officers (MRO/VRO)**, **Farmers / Landowners**, and **Project Developers** on one transparent, GIS-enabled platform.

> **Demo Region:** Fictional Andhra Pradesh infrastructure projects surrounding **Bhogapuram International Airport**, Vizianagaram District (Bhogapuram, Amatham, Ravivalasa, Munjeru, Gudepuvalasa, and Chakivalasa).

---

## ✨ Key Features

- **Role-Based Login & Adaptive Dashboards** (5 distinct roles with tailored actions & permissions)
- **Farmer & Developer Registration** (masked Aadhaar storage for privacy)
- **12-Stage End-to-End Workflow Tracking** (Proposal → Final Handover with live audit logs)
- **Interactive GIS Land Mapping** (Leaflet.js + OpenStreetMap + Satellite layer, color-coded GeoJSON polygons, village labels, airport hub marker, filters, inspection modal)
- **Village-Wise Land Record Registry** (submit parcels, verify ownership, search, filter, advance workflow)
- **Digital Document Vault** (file upload, preview, download, and revenue officer verification)
- **Land Survey Management** (DGPS schedule, assign officers, record area, trees, structures & borewells)
- **Public Gazette Notifications** (Section 11, Section 16 R&R, Section 19, hearing & possession notices)
- **Objection & Grievance Redressal** (register disputes, schedule hearings, record resolution orders)
- **RFCTLARR Compensation Calculator & DBT Tracker** (live formula engine, Collector approval, simulated PFMS/DBT payout UTR generation)
- **Project Progress Analytics & Reports** (6 interactive Chart.js visualizations, printable executive reports, CSV exports)
- **Real-Time Status Synchronization** (live header indicator, server clock, objection counter badge, dashboard feed updates)

---

## 🏗️ System Architecture

```mermaid
flowchart TB
    subgraph Client["Frontend (HTML5 / CSS3 / Vanilla JS)"]
        UI["Responsive Gov-Style Templates (Jinja2)"]
        GIS["Leaflet.js + OpenStreetMap / Satellite"]
        Charts["Chart.js Analytics Engine"]
        Calc["Real-Time Compensation Calculator"]
        Live["Live Activity Polling Client"]
    end

    subgraph Server["Backend (Python Flask 3.x)"]
        App["app.py (App Factory & Filters)"]
        Auth["auth.py (Session + RBAC Decorators)"]
        MainBP["main_routes.py (Home, Login, GIS, Notices)"]
        DashBP["dashboard_routes.py (Role Dashboards & CRUD Views)"]
        ApiBP["api_routes.py (REST JSON APIs & CSV Reports)"]
        UpBP["upload_routes.py (Document Vault Upload/Download)"]
    end

    subgraph Storage["Persistence Layer"]
        DB[("SQLite Database (bhumisetu.db)")]
        Uploads["static/uploads/ (Land Records & FMB Sketches)"]
    end

    UI --> MainBP
    UI --> DashBP
    GIS --> ApiBP
    Charts --> ApiBP
    Calc --> ApiBP
    Live --> ApiBP
    UI --> UpBP

    MainBP --> Auth
    DashBP --> Auth
    ApiBP --> Auth
    UpBP --> Auth

    App --> MainBP
    App --> DashBP
    App --> ApiBP
    App --> UpBP

    MainBP --> DB
    DashBP --> DB
    ApiBP --> DB
    UpBP --> DB
    UpBP --> Uploads
```

---

## 🔄 12-Stage Land Acquisition Workflow

```mermaid
flowchart LR
    S1["1. Project Proposal"] --> S2["2. Land Identification"]
    S2 --> S3["3. Survey (DGPS)"]
    S3 --> S4["4. Owner Verification"]
    S4 --> S5["5. Public Notification"]
    S5 --> S6["6. Objections"]
    S6 --> S7["7. Legal Verification"]
    S7 --> S8["8. Compensation Calc"]
    S8 --> S9["9. Approval"]
    S9 --> S10["10. DBT Payment"]
    S10 --> S11["11. Land Possession"]
    S11 --> S12["12. Final Handover"]
```

---

## 🔑 Demo Accounts (Password: `demo123`)

| Role | Email | Name | Key Capabilities |
| :--- | :--- | :--- | :--- |
| **Government Authority** | `authority@bhumisetu.gov.in` | Dr. Ramesh Babu IAS | State oversight, approve projects, publish notices, sanction awards, full analytics |
| **District Collector** | `collector@bhumisetu.gov.in` | Smt. Ananya Reddy IAS | District management, approve compensation, execute DBT payouts, resolve hearings |
| **Revenue Officer** | `revenue@bhumisetu.gov.in` | K. Suresh Kumar | Conduct DGPS surveys, verify ownership & documents, compute compensation |
| **Farmer / Landowner** | `farmer@bhumisetu.gov.in` | Venkata Rao Pappu | Submit land records, upload Patta/Adangal, file objections, track payouts |
| **Project Developer** | `developer@bhumisetu.gov.in` | Arjun Rao Naidu | Propose infrastructure projects, monitor GIS corridor readiness |

*(Additional seeded users exist in SQLite for multi-officer and multi-farmer realism.)*

---

## 🚀 Quick Setup Instructions (Windows / macOS / Linux)

### 1. Prerequisites
- Python 3.9+ installed (verified on Python 3.14)

### 2. Install Dependencies
```bash
cd bhumisetu
pip install -r requirements.txt
```

### 3. (Optional) Reset / Re-seed Demo Data
The database auto-creates and seeds itself on the first run. To reset it cleanly anytime:
```bash
python seed_data.py
```

### 4. Start the Application
```bash
python app.py
```
Open your browser and visit: **http://127.0.0.1:5000**

---

## 📁 Project Structure

```
bhumisetu/
├── app.py                    # Flask entry point & app factory
├── config.py                 # App config, 12 workflow stages & role metadata
├── database.py               # SQLite schema, connection & audit logging helpers
├── seed_data.py              # Bhogapuram Airport AP fictional demo dataset
├── auth.py                   # Password hashing & RBAC decorators
├── requirements.txt          # Minimal Python dependencies (Flask, Werkzeug)
├── routes/
│   ├── main_routes.py        # Public portal, login/register, GIS map, notices, analytics
│   ├── dashboard_routes.py   # Role dashboards, projects, parcels, surveys, objections, compensation, docs
│   ├── api_routes.py         # REST JSON APIs, GeoJSON endpoint, analytics & CSV export
│   └── upload_routes.py      # Secure document upload/verify/download endpoints
├── templates/                # Responsive Jinja2 HTML templates (14 views)
├── static/
│   ├── css/styles.css        # Modern Indian government-style design system
│   ├── js/                   # Modular JS (app.js, gis_map.js, analytics.js, compensation.js)
│   └── uploads/              # Uploaded & sample demo land records (Patta, Adangal, FMB SVG)
└── docs/
    ├── architecture.md       # Detailed system architecture & schema diagram
    └── workflow.md           # Workflow stages & RBAC permissions matrix
```

---

## 🌐 Key REST API Endpoints

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/parcels/geojson` | Filterable GeoJSON polygons for Leaflet GIS map |
| `POST` | `/api/parcels` | Submit a new land record parcel |
| `POST` | `/api/parcels/<id>/verify` | Verify or flag ownership |
| `POST` | `/api/parcels/<id>/advance` | Move parcel to next workflow stage |
| `POST` | `/api/projects` | Propose a new infrastructure project |
| `POST` | `/api/projects/<id>/advance` | Advance project workflow stage |
| `POST` | `/api/surveys` | Schedule a DGPS field survey |
| `POST` | `/api/surveys/<id>/update` | Save field survey results & asset counts |
| `POST` | `/api/notifications` | Publish a Section 11/16/19 gazette notice |
| `POST` | `/api/objections` | Register a citizen objection / grievance |
| `POST` | `/api/objections/<id>/resolve` | Schedule hearing or resolve objection |
| `POST` | `/api/compensation/calculate` | Compute & save RFCTLARR award sheet |
| `POST` | `/api/compensation/<id>/action` | Approve or disburse DBT payout |
| `POST` | `/api/documents/upload` | Upload land document file |
| `GET` | `/api/analytics/summary` | Live aggregated JSON for Chart.js |
| `GET` | `/api/activity?since_id=N` | Real-time status & workflow log updates |
| `GET` | `/api/reports/export?type=...` | Download CSV (`parcels`, `compensation`, `objections`) |
