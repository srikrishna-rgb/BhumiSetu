import sqlite3
import os
from flask import g, current_app

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('govt_authority', 'district_collector', 'revenue_officer', 'farmer', 'project_developer')),
    phone TEXT,
    village TEXT,
    aadhaar_masked TEXT,
    department TEXT,
    designation TEXT,
    organization TEXT,
    verified INTEGER DEFAULT 1,
    created_at TEXT DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS villages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    mandal TEXT NOT NULL,
    district TEXT NOT NULL DEFAULT 'Vizianagaram',
    state TEXT NOT NULL DEFAULT 'Andhra Pradesh',
    center_lat REAL NOT NULL,
    center_lng REAL NOT NULL,
    guideline_rate_per_acre REAL NOT NULL,
    land_type TEXT NOT NULL,
    pin_code TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_code TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    department TEXT NOT NULL,
    developer_id INTEGER,
    collector_id INTEGER,
    district TEXT NOT NULL DEFAULT 'Vizianagaram',
    mandal TEXT NOT NULL DEFAULT 'Bhogapuram',
    villages_json TEXT DEFAULT '[]',
    target_area_acres REAL NOT NULL DEFAULT 0,
    estimated_budget_cr REAL NOT NULL DEFAULT 0,
    current_stage INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'Proposed' CHECK(status IN ('Proposed', 'In Progress', 'Completed', 'On Hold')),
    priority TEXT NOT NULL DEFAULT 'High' CHECK(priority IN ('Critical', 'High', 'Medium', 'Low')),
    start_date TEXT,
    target_completion_date TEXT,
    description TEXT,
    center_lat REAL DEFAULT 18.0270,
    center_lng REAL DEFAULT 83.4850,
    created_at TEXT DEFAULT (datetime('now', 'localtime')),
    updated_at TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (developer_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (collector_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS land_parcels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    parcel_code TEXT UNIQUE NOT NULL,
    project_id INTEGER,
    village_id INTEGER NOT NULL,
    survey_number TEXT NOT NULL,
    khata_number TEXT,
    owner_id INTEGER,
    owner_name TEXT NOT NULL,
    owner_phone TEXT,
    area_acres REAL NOT NULL,
    land_classification TEXT NOT NULL CHECK(land_classification IN ('Agricultural', 'Wet / Irrigated', 'Dry Land', 'Residential', 'Commercial', 'Government')),
    soil_grade TEXT DEFAULT 'Grade A',
    guideline_value_per_acre REAL NOT NULL,
    acquisition_stage INTEGER NOT NULL DEFAULT 2,
    acquisition_status TEXT NOT NULL DEFAULT 'Identified',
    verification_status TEXT NOT NULL DEFAULT 'Pending' CHECK(verification_status IN ('Pending', 'Verified', 'Disputed', 'Rejected')),
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    polygon_geojson TEXT NOT NULL,
    boundary_notes TEXT,
    encumbered INTEGER DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now', 'localtime')),
    updated_at TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL,
    FOREIGN KEY (village_id) REFERENCES villages(id) ON DELETE CASCADE,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    parcel_id INTEGER,
    project_id INTEGER,
    objection_id INTEGER,
    uploaded_by INTEGER,
    doc_type TEXT NOT NULL,
    file_name TEXT NOT NULL,
    stored_name TEXT NOT NULL,
    file_size INTEGER DEFAULT 0,
    mime_type TEXT DEFAULT 'application/octet-stream',
    verification_status TEXT NOT NULL DEFAULT 'Pending' CHECK(verification_status IN ('Pending', 'Verified', 'Rejected')),
    remarks TEXT,
    verified_by INTEGER,
    uploaded_at TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (parcel_id) REFERENCES land_parcels(id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL,
    FOREIGN KEY (uploaded_by) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (verified_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS surveys (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    survey_code TEXT UNIQUE NOT NULL,
    project_id INTEGER NOT NULL,
    parcel_id INTEGER NOT NULL,
    assigned_officer_id INTEGER,
    scheduled_date TEXT NOT NULL,
    completed_date TEXT,
    status TEXT NOT NULL DEFAULT 'Scheduled' CHECK(status IN ('Scheduled', 'In Progress', 'Completed', 'Re-survey Required')),
    recorded_area_acres REAL,
    gps_accuracy_m REAL,
    boundary_verified INTEGER DEFAULT 0,
    structures_count INTEGER DEFAULT 0,
    trees_count INTEGER DEFAULT 0,
    wells_count INTEGER DEFAULT 0,
    remarks TEXT,
    created_at TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (parcel_id) REFERENCES land_parcels(id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_officer_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS public_notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    notice_number TEXT UNIQUE NOT NULL,
    project_id INTEGER,
    village_id INTEGER,
    notice_type TEXT NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    gazette_date TEXT NOT NULL,
    deadline_date TEXT,
    published_by INTEGER,
    status TEXT NOT NULL DEFAULT 'Published' CHECK(status IN ('Draft', 'Published', 'Closed')),
    created_at TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL,
    FOREIGN KEY (village_id) REFERENCES villages(id) ON DELETE SET NULL,
    FOREIGN KEY (published_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS objections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_number TEXT UNIQUE NOT NULL,
    project_id INTEGER,
    parcel_id INTEGER NOT NULL,
    submitted_by INTEGER,
    category TEXT NOT NULL,
    subject TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Open' CHECK(status IN ('Open', 'Under Review', 'Hearing Scheduled', 'Resolved', 'Dismissed')),
    priority TEXT NOT NULL DEFAULT 'Medium' CHECK(priority IN ('High', 'Medium', 'Low')),
    hearing_date TEXT,
    resolution_notes TEXT,
    assigned_to INTEGER,
    resolved_at TEXT,
    created_at TEXT DEFAULT (datetime('now', 'localtime')),
    updated_at TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL,
    FOREIGN KEY (parcel_id) REFERENCES land_parcels(id) ON DELETE CASCADE,
    FOREIGN KEY (submitted_by) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (assigned_to) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS compensations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    award_number TEXT UNIQUE NOT NULL,
    parcel_id INTEGER UNIQUE NOT NULL,
    project_id INTEGER,
    owner_id INTEGER,
    land_area_acres REAL NOT NULL,
    market_rate_per_acre REAL NOT NULL,
    rural_multiplier REAL NOT NULL DEFAULT 1.5,
    base_land_value REAL NOT NULL,
    solatium_percent REAL NOT NULL DEFAULT 100.0,
    solatium_amount REAL NOT NULL,
    structures_value REAL NOT NULL DEFAULT 0,
    trees_crops_value REAL NOT NULL DEFAULT 0,
    interest_percent REAL NOT NULL DEFAULT 12.0,
    interest_amount REAL NOT NULL DEFAULT 0,
    rehabilitation_grant REAL NOT NULL DEFAULT 0,
    total_compensation REAL NOT NULL,
    calculation_status TEXT NOT NULL DEFAULT 'Calculated' CHECK(calculation_status IN ('Draft', 'Calculated', 'Recommended', 'Approved', 'Paid', 'On Hold')),
    payment_status TEXT NOT NULL DEFAULT 'Unpaid' CHECK(payment_status IN ('Unpaid', 'Processing', 'Disbursed', 'Failed')),
    payment_reference TEXT,
    payment_date TEXT,
    bank_account_masked TEXT,
    approved_by INTEGER,
    approved_at TEXT,
    notes TEXT,
    updated_at TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (parcel_id) REFERENCES land_parcels(id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (approved_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS workflow_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER,
    parcel_id INTEGER,
    from_stage INTEGER,
    to_stage INTEGER,
    stage_name TEXT NOT NULL,
    action_title TEXT NOT NULL,
    remarks TEXT,
    actor_id INTEGER,
    actor_name TEXT NOT NULL,
    actor_role TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL,
    FOREIGN KEY (parcel_id) REFERENCES land_parcels(id) ON DELETE SET NULL,
    FOREIGN KEY (actor_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_parcels_project ON land_parcels(project_id);
CREATE INDEX IF NOT EXISTS idx_parcels_village ON land_parcels(village_id);
CREATE INDEX IF NOT EXISTS idx_parcels_stage ON land_parcels(acquisition_stage);
CREATE INDEX IF NOT EXISTS idx_objections_status ON objections(status);
CREATE INDEX IF NOT EXISTS idx_comp_payment ON compensations(payment_status);
CREATE INDEX IF NOT EXISTS idx_logs_created ON workflow_logs(created_at DESC);
"""

def get_db():
    if "db" not in g:
        db_path = current_app.config["DATABASE_PATH"]
        conn = sqlite3.connect(db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        g.db = conn
    return g.db

def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db(app):
    db_path = app.config["DATABASE_PATH"]
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    conn.close()

def log_workflow(db, stage_name, action_title, actor, project_id=None, parcel_id=None, from_stage=None, to_stage=None, remarks=""):
    actor_id = actor["id"] if actor else None
    actor_name = actor["full_name"] if actor else "System"
    actor_role = actor["role"] if actor else "system"
    db.execute(
        """
        INSERT INTO workflow_logs (project_id, parcel_id, from_stage, to_stage, stage_name, action_title, remarks, actor_id, actor_name, actor_role)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (project_id, parcel_id, from_stage, to_stage, stage_name, action_title, remarks, actor_id, actor_name, actor_role),
    )
