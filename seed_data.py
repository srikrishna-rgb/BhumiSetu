import json
import os
import sqlite3
from werkzeug.security import generate_password_hash
from config import Config
from database import SCHEMA_SQL


def make_polygon(lat, lng, dlat=0.0020, dlng=0.0026, skew=0.0002):
    """Build a realistic slightly skewed parcel polygon in GeoJSON [lng, lat] order."""
    coords = [
        [round(lng - dlng, 6), round(lat - dlat, 6)],
        [round(lng + dlng + skew, 6), round(lat - dlat + skew, 6)],
        [round(lng + dlng - skew, 6), round(lat + dlat, 6)],
        [round(lng - dlng + skew, 6), round(lat + dlat - skew, 6)],
        [round(lng - dlng, 6), round(lat - dlat, 6)],
    ]
    return json.dumps({"type": "Polygon", "coordinates": [coords]})


def create_sample_documents(upload_folder):
    """Create readable demo document files so download/preview buttons work out of the box."""
    os.makedirs(upload_folder, exist_ok=True)
    samples = {
        "sample_patta_bhg101.txt": (
            "BHUMISETU DEMO DOCUMENT — PATTADAR PASSBOOK (TITLE DEED)\n"
            "State: Andhra Pradesh | District: Vizianagaram | Mandal: Bhogapuram\n"
            "Village: Bhogapuram | Survey No: 101/2A | Khata No: KH-4412\n"
            "Owner: Venkata Rao Pappu | Area: 2.40 Acres | Classification: Agricultural\n"
            "Status: Verified Demo Record for Hackathon Presentation Only.\n"
        ),
        "sample_adangal_amg204.txt": (
            "BHUMISETU DEMO DOCUMENT — ADANGAL / PAHANI EXTRACT\n"
            "State: Andhra Pradesh | District: Vizianagaram | Mandal: Bhogapuram\n"
            "Village: Amatham | Survey No: 204/1B | Khata No: KH-1890\n"
            "Owner: Lakshmi Narayana Korada | Area: 3.10 Acres | Crop: Paddy / Cashew\n"
            "Status: Verified Demo Extract for Hackathon Presentation Only.\n"
        ),
        "sample_ror1b_rvl302.txt": (
            "BHUMISETU DEMO DOCUMENT — ROR-1B LAND RECORD CERTIFICATE\n"
            "Village: Ravivalasa | Survey No: 302/4 | Khata No: KH-2904\n"
            "Owner: Srinivasulu Gudimetla | Area: 1.85 Acres | Type: Wet / Irrigated\n"
            "Status: Fictional Demo Certificate.\n"
        ),
        "sample_fmb_mnj401.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="380" viewBox="0 0 600 380">'
            '<rect width="600" height="380" fill="#f8fafc" stroke="#1e3a8a" stroke-width="4"/>'
            '<text x="24" y="36" font-family="Arial" font-size="18" font-weight="bold" fill="#1e3a8a">FMB SURVEY SKETCH — DEMO (BHOGAPURAM REGION)</text>'
            '<text x="24" y="58" font-family="Arial" font-size="12" fill="#475569">Village: Munjeru | Survey No: 401/3 | Area: 4.20 Acres | Scale: 1:1000</text>'
            '<polygon points="140,110 460,125 435,285 155,270" fill="#dcfce7" stroke="#15803d" stroke-width="3"/>'
            '<text x="245" y="205" font-family="Arial" font-size="16" font-weight="bold" fill="#065f46">Sy. No. 401/3</text>'
            '<text x="260" y="226" font-family="Arial" font-size="12" fill="#065f46">4.20 Acres</text>'
            '<line x1="80" y1="320" x2="520" y2="320" stroke="#94a3b8" stroke-dasharray="6,4"/>'
            '<text x="24" y="346" font-family="Arial" font-size="11" fill="#64748b">Surveyor Verified Boundary • Fictional Hackathon Demo Sketch</text>'
            '</svg>'
        ),
        "sample_ec_gdp501.txt": (
            "BHUMISETU DEMO DOCUMENT — ENCUMBRANCE CERTIFICATE (EC)\n"
            "Village: Gudepuvalasa | Survey No: 501/1A | Period: 2010–2026\n"
            "Result: NIL ENCUMBRANCE — Clear Marketable Title\n"
            "Note: Fictional demonstration certificate for BhumiSetu portal.\n"
        ),
        "sample_objection_evd.txt": (
            "BHUMISETU DEMO DOCUMENT — OBJECTION SUPPORTING EVIDENCE\n"
            "Reference: Sale deed comparison from adjacent road-facing plot in Ravivalasa.\n"
            "Requested Action: Re-evaluate guideline multiplier & market rate before award sanction.\n"
        ),
        "sample_payment_receipt.txt": (
            "BHUMISETU DEMO DOCUMENT — DBT COMPENSATION PAYMENT RECEIPT\n"
            "Award No: AWD-2026-009 | Beneficiary: Padmavathi Reddy\n"
            "Amount Disbursed: INR 1,38,60,000 | UTR Ref: APDBT26091844210\n"
            "Mode: Direct Benefit Transfer (PFMS / CFMS Demo Gateway)\n"
        ),
        "sample_possession_cert.txt": (
            "BHUMISETU DEMO DOCUMENT — LAND POSSESSION CERTIFICATE\n"
            "Project: Gudepuvalasa Aviation Water Supply & Green Belt\n"
            "Parcel: BS-GDP-013 | Area: 2.20 Acres | Status: Possession Taken\n"
        ),
    }
    for fname, content in samples.items():
        fpath = os.path.join(upload_folder, fname)
        if not os.path.exists(fpath):
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(content)


def seed_database(db_path=None, upload_folder=None, force=False):
    db_path = db_path or Config.DATABASE_PATH
    upload_folder = upload_folder or Config.UPLOAD_FOLDER
    create_sample_documents(upload_folder)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(SCHEMA_SQL)

    existing = conn.execute("SELECT COUNT(*) as c FROM users").fetchone()["c"]
    if existing > 0 and not force:
        conn.close()
        return False

    if force:
        for table in [
            "workflow_logs", "compensations", "objections", "public_notifications",
            "surveys", "documents", "land_parcels", "projects", "villages", "users"
        ]:
            conn.execute(f"DELETE FROM {table}")
            conn.execute("DELETE FROM sqlite_sequence WHERE name = ?", (table,))

    pw = generate_password_hash("demo123")

    # 1. Users across all 5 roles
    users_data = [
        ("Dr. Ramesh Babu IAS", "authority@bhumisetu.gov.in", pw, "govt_authority", "9848011001", "Vijayawada", "XXXX-XXXX-4102", "Revenue & Land Acquisition Dept.", "Principal Secretary", "Govt. of Andhra Pradesh", 1),
        ("Smt. Ananya Reddy IAS", "collector@bhumisetu.gov.in", pw, "district_collector", "9848011002", "Vizianagaram", "XXXX-XXXX-5218", "District Collectorate", "District Collector & Magistrate", "Vizianagaram District", 1),
        ("K. Suresh Kumar", "revenue@bhumisetu.gov.in", pw, "revenue_officer", "9848011003", "Bhogapuram", "XXXX-XXXX-6329", "Mandal Revenue Office", "Tahsildar (MRO)", "Bhogapuram Mandal", 1),
        ("M. Praveen Varma", "vro@bhumisetu.gov.in", pw, "revenue_officer", "9848011004", "Amatham", "XXXX-XXXX-7410", "Village Secretariat", "Village Revenue Officer", "Amatham Circle", 1),
        ("Venkata Rao Pappu", "farmer@bhumisetu.gov.in", pw, "farmer", "9848022001", "Bhogapuram", "XXXX-XXXX-8841", "Public Citizen", "Landowner / Farmer", "Bhogapuram Farmers Co-op", 1),
        ("Lakshmi Narayana Korada", "lakshmi.k@bhumisetu.gov.in", pw, "farmer", "9848022002", "Amatham", "XXXX-XXXX-8842", "Public Citizen", "Landowner / Farmer", "Individual", 1),
        ("Padmavathi Reddy", "padmavathi.r@bhumisetu.gov.in", pw, "farmer", "9848022003", "Gudepuvalasa", "XXXX-XXXX-8843", "Public Citizen", "Landowner / Farmer", "Individual", 1),
        ("Srinivasulu Gudimetla", "srinivas.g@bhumisetu.gov.in", pw, "farmer", "9848022004", "Ravivalasa", "XXXX-XXXX-8844", "Public Citizen", "Landowner / Farmer", "Individual", 1),
        ("Arjun Rao Naidu", "developer@bhumisetu.gov.in", pw, "project_developer", "9848033001", "Visakhapatnam", "XXXX-XXXX-9915", "Infrastructure SPV", "Project Director", "AP Aviation & Infra Corp (APAIC)", 1),
    ]
    conn.executemany(
        """INSERT INTO users (full_name, email, password_hash, role, phone, village, aadhaar_masked, department, designation, organization, verified)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        users_data,
    )

    uid = {r["email"]: r["id"] for r in conn.execute("SELECT id, email FROM users").fetchall()}

    # 2. Villages near Bhogapuram International Airport (Vizianagaram, AP)
    villages_data = [
        ("Bhogapuram", "Bhogapuram", "Vizianagaram", "Andhra Pradesh", 18.0290, 83.4875, 4200000, "Mixed Agricultural & Approach Zone", "535216", "Primary airport hub village flanking the southern approach corridor."),
        ("Amatham", "Bhogapuram", "Vizianagaram", "Andhra Pradesh", 18.0425, 83.4715, 3600000, "Agricultural & Dry Land", "535216", "Northern runway buffer and rural connectivity zone."),
        ("Ravivalasa", "Bhogapuram", "Vizianagaram", "Andhra Pradesh", 18.0155, 83.4695, 4800000, "Highway Frontage & Irrigated", "535216", "Expressway junction zone linking NH-16 to the terminal gate."),
        ("Munjeru", "Bhogapuram", "Vizianagaram", "Andhra Pradesh", 18.0345, 83.5085, 3900000, "Coastal Logistics Corridor", "535216", "Eastern cargo, warehousing, and aviation fuel corridor."),
        ("Gudepuvalasa", "Bhogapuram", "Vizianagaram", "Andhra Pradesh", 18.0105, 83.5025, 3300000, "Green Belt & Utility Zone", "535216", "Dedicated aviation water supply reservoir and eco-buffer."),
        ("Chakivalasa", "Bhogapuram", "Vizianagaram", "Andhra Pradesh", 18.0505, 83.4965, 3500000, "Rail Spur & Utility Corridor", "535216", "Proposed rail link spur and power substation corridor."),
    ]
    conn.executemany(
        """INSERT INTO villages (name, mandal, district, state, center_lat, center_lng, guideline_rate_per_acre, land_type, pin_code, description)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        villages_data,
    )
    vid = {r["name"]: r["id"] for r in conn.execute("SELECT id, name FROM villages").fetchall()}

    # 3. Fictional AP Infrastructure Projects near Bhogapuram Airport
    projects_data = [
        (
            "BS-AP-2026-001",
            "Bhogapuram Airport 6-Lane Approach Expressway",
            "Expressway",
            "AP Roads & Buildings Dept.",
            uid["developer@bhumisetu.gov.in"],
            uid["collector@bhumisetu.gov.in"],
            "Vizianagaram",
            "Bhogapuram",
            json.dumps(["Bhogapuram", "Ravivalasa", "Amatham"]),
            245.0,
            680.0,
            9,
            "In Progress",
            "Critical",
            "2025-11-10",
            "2027-06-30",
            "Direct 6-lane access-controlled expressway linking NH-16 to the Bhogapuram International Airport passenger terminal with elevated cloverleaf interchange.",
            18.0270,
            83.4765,
        ),
        (
            "BS-AP-2026-002",
            "Vizianagaram–Bhogapuram Rail Link Spur",
            "Rail Corridor",
            "AP Rail Infrastructure SPV",
            uid["developer@bhumisetu.gov.in"],
            uid["collector@bhumisetu.gov.in"],
            "Vizianagaram",
            "Bhogapuram",
            json.dumps(["Amatham", "Chakivalasa"]),
            168.5,
            520.0,
            5,
            "In Progress",
            "High",
            "2026-01-18",
            "2028-03-31",
            "Double-track electrified airport rapid rail spur connecting Vizianagaram Junction to the multi-modal terminal concourse at Bhogapuram.",
            18.0460,
            83.4850,
        ),
        (
            "BS-AP-2026-003",
            "Munjeru Coastal Cargo & Logistics Park",
            "Logistics Park",
            "AP Industrial Infra Corp.",
            uid["developer@bhumisetu.gov.in"],
            uid["collector@bhumisetu.gov.in"],
            "Vizianagaram",
            "Bhogapuram",
            json.dumps(["Munjeru", "Bhogapuram"]),
            310.0,
            940.0,
            7,
            "In Progress",
            "High",
            "2025-09-05",
            "2027-12-15",
            "Integrated air-cargo warehousing hub, cold-chain agri-export center, and customs clearance yard serving North Coastal Andhra Pradesh.",
            18.0335,
            83.5040,
        ),
        (
            "BS-AP-2026-004",
            "Gudepuvalasa Aviation Water & Green Belt",
            "Water Infrastructure",
            "AP Water Resources Dept.",
            uid["developer@bhumisetu.gov.in"],
            uid["collector@bhumisetu.gov.in"],
            "Vizianagaram",
            "Bhogapuram",
            json.dumps(["Gudepuvalasa", "Bhogapuram"]),
            92.0,
            215.0,
            11,
            "In Progress",
            "Medium",
            "2025-06-01",
            "2026-11-30",
            "Dedicated treated water pipeline corridor, balancing reservoir, and 500-meter acoustic green belt shielding nearby habitations.",
            18.0125,
            83.4990,
        ),
    ]
    conn.executemany(
        """INSERT INTO projects (project_code, title, category, department, developer_id, collector_id, district, mandal, villages_json, target_area_acres, estimated_budget_cr, current_stage, status, priority, start_date, target_completion_date, description, center_lat, center_lng)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        projects_data,
    )
    pid = {r["project_code"]: r["id"] for r in conn.execute("SELECT id, project_code FROM projects").fetchall()}

    # 4. 18 realistic land parcels distributed across the 6 villages
    parcels_spec = [
        # (code, proj, village, sy, khata, owner_id, owner_name, phone, area, cls, grade, rate, stage, status, ver, lat, lng, enc)
        ("BS-BHG-001", "BS-AP-2026-001", "Bhogapuram", "101/2A", "KH-4412", uid["farmer@bhumisetu.gov.in"], "Venkata Rao Pappu", "9848022001", 2.40, "Agricultural", "Grade A", 4200000, 9, "Approved", "Verified", 18.0268, 83.4820, 0),
        ("BS-BHG-002", "BS-AP-2026-001", "Bhogapuram", "102/1B", "KH-4419", uid["farmer@bhumisetu.gov.in"], "Venkata Rao Pappu", "9848022001", 1.75, "Wet / Irrigated", "Grade A", 4600000, 10, "Paid", "Verified", 18.0274, 83.4882, 0),
        ("BS-BHG-003", "BS-AP-2026-003", "Bhogapuram", "108/4", "KH-4488", None, "Satyanarayana M.", "9848055103", 3.10, "Dry Land", "Grade B", 4100000, 7, "Legal Cleared", "Verified", 18.0322, 83.4928, 0),
        ("BS-BHG-004", "BS-AP-2026-004", "Bhogapuram", "114/2", "KH-4501", None, "Koteswara Rao P.", "9848055104", 1.90, "Agricultural", "Grade B", 4000000, 12, "Handed Over", "Verified", 18.0218, 83.4910, 0),

        ("BS-RVL-005", "BS-AP-2026-001", "Ravivalasa", "302/4", "KH-2904", uid["srinivas.g@bhumisetu.gov.in"], "Srinivasulu Gudimetla", "9848022004", 1.85, "Wet / Irrigated", "Grade A", 5100000, 6, "Objection Raised", "Disputed", 18.0155, 83.4682, 1),
        ("BS-RVL-006", "BS-AP-2026-001", "Ravivalasa", "305/1A", "KH-2912", None, "Subba Rao Konada", "9848055206", 2.95, "Commercial", "Grade A+", 6200000, 8, "Valuation Done", "Verified", 18.0185, 83.4742, 0),
        ("BS-RVL-007", "BS-AP-2026-001", "Ravivalasa", "309/2", "KH-2930", None, "Narayana Murthy V.", "9848055207", 2.10, "Agricultural", "Grade B", 4700000, 10, "Paid", "Verified", 18.0124, 83.4746, 0),

        ("BS-AMG-008", "BS-AP-2026-002", "Amatham", "204/1B", "KH-1890", uid["lakshmi.k@bhumisetu.gov.in"], "Lakshmi Narayana Korada", "9848022002", 3.10, "Agricultural", "Grade A", 3600000, 5, "Notified", "Verified", 18.0422, 83.4705, 0),
        ("BS-AMG-009", "BS-AP-2026-001", "Amatham", "207/3", "KH-1904", None, "Bhavani Prasad T.", "9848055309", 2.60, "Dry Land", "Grade B", 3500000, 4, "Owner Verified", "Verified", 18.0378, 83.4760, 0),
        ("BS-AMG-010", "BS-AP-2026-002", "Amatham", "211/1", "KH-1922", None, "Rama Krishna B.", "9848055310", 1.95, "Agricultural", "Grade B", 3550000, 3, "Surveyed", "Pending", 18.0462, 83.4758, 0),

        ("BS-MNJ-011", "BS-AP-2026-003", "Munjeru", "401/3", "KH-5102", None, "Appala Naidu G.", "9848055411", 4.20, "Dry Land", "Grade B", 3900000, 7, "Legal Cleared", "Verified", 18.0342, 83.5060, 0),
        ("BS-MNJ-012", "BS-AP-2026-003", "Munjeru", "404/2A", "KH-5115", None, "Durga Devi N.", "9848055412", 3.55, "Agricultural", "Grade A", 4050000, 6, "Objection Raised", "Disputed", 18.0308, 83.5118, 0),
        ("BS-MNJ-013", "BS-AP-2026-003", "Munjeru", "409/1", "KH-5144", None, "Harish Chandra K.", "9848055413", 2.80, "Commercial", "Grade A", 4950000, 8, "Valuation Done", "Verified", 18.0384, 83.5116, 0),

        ("BS-GDP-014", "BS-AP-2026-004", "Gudepuvalasa", "501/1A", "KH-6201", uid["padmavathi.r@bhumisetu.gov.in"], "Padmavathi Reddy", "9848022003", 2.20, "Agricultural", "Grade A", 3300000, 11, "Possessed", "Verified", 18.0108, 83.5015, 0),
        ("BS-GDP-015", "BS-AP-2026-004", "Gudepuvalasa", "503/2", "KH-6209", uid["padmavathi.r@bhumisetu.gov.in"], "Padmavathi Reddy", "9848022003", 1.60, "Wet / Irrigated", "Grade A", 3650000, 12, "Handed Over", "Verified", 18.0076, 83.5072, 0),
        ("BS-GDP-016", "BS-AP-2026-004", "Gudepuvalasa", "507/4B", "KH-6233", None, "Madhavi Latha S.", "9848055516", 2.05, "Government", "Grade C", 2400000, 12, "Handed Over", "Verified", 18.0138, 83.5070, 0),

        ("BS-CHK-017", "BS-AP-2026-002", "Chakivalasa", "601/2", "KH-7102", None, "Nageswara Rao D.", "9848055617", 3.40, "Agricultural", "Grade B", 3500000, 3, "Surveyed", "Pending", 18.0502, 83.4945, 0),
        ("BS-CHK-018", "BS-AP-2026-002", "Chakivalasa", "604/1", "KH-7119", None, "Satyavathi Ch.", "9848055618", 2.75, "Dry Land", "Grade B", 3400000, 2, "Identified", "Pending", 18.0518, 83.5012, 0),
    ]

    for idx, p in enumerate(parcels_spec):
        code, pcode, vname, sy, khata, oid, oname, phone, area, cls, grade, rate, stage, status, ver, lat, lng, enc = p
        poly = make_polygon(lat, lng, dlat=0.0016 + (idx % 3) * 0.00025, dlng=0.0020 + (idx % 2) * 0.0004)
        conn.execute(
            """INSERT INTO land_parcels (parcel_code, project_id, village_id, survey_number, khata_number, owner_id, owner_name, owner_phone, area_acres, land_classification, soil_grade, guideline_value_per_acre, acquisition_stage, acquisition_status, verification_status, latitude, longitude, polygon_geojson, boundary_notes, encumbered)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                code, pid[pcode], vid[vname], sy, khata, oid, oname, phone, area, cls, grade, rate,
                stage, status, ver, lat, lng, poly,
                f"Adjacent to {vname} approach bund; GPS-referenced FMB plot #{sy}.", enc
            ),
        )

    parcel_id = {r["parcel_code"]: r["id"] for r in conn.execute("SELECT id, parcel_code FROM land_parcels").fetchall()}

    # 5. Surveys
    surveys_data = [
        ("SRV-2026-001", pid["BS-AP-2026-001"], parcel_id["BS-BHG-001"], uid["revenue@bhumisetu.gov.in"], "2026-01-12", "2026-01-13", "Completed", 2.40, 0.35, 1, 1, 18, 1, "Boundary stones aligned with FMB sketch. Borewell documented."),
        ("SRV-2026-002", pid["BS-AP-2026-001"], parcel_id["BS-BHG-002"], uid["revenue@bhumisetu.gov.in"], "2026-01-15", "2026-01-16", "Completed", 1.75, 0.28, 1, 0, 24, 0, "Irrigated paddy parcel with 24 mature coconut trees."),
        ("SRV-2026-003", pid["BS-AP-2026-001"], parcel_id["BS-RVL-005"], uid["vro@bhumisetu.gov.in"], "2026-02-02", "2026-02-03", "Re-survey Required", 1.92, 0.60, 0, 1, 9, 1, "Minor eastern bund discrepancy flagged by landowner; re-survey queued."),
        ("SRV-2026-004", pid["BS-AP-2026-002"], parcel_id["BS-AMG-010"], uid["vro@bhumisetu.gov.in"], "2026-03-04", "2026-03-05", "Completed", 1.95, 0.40, 1, 0, 12, 0, "DGPS traversal complete; awaiting MRO owner verification."),
        ("SRV-2026-005", pid["BS-AP-2026-002"], parcel_id["BS-CHK-017"], uid["revenue@bhumisetu.gov.in"], "2026-03-11", None, "In Progress", 3.38, 0.45, 0, 0, 31, 1, "Cashew plantation enumeration underway."),
        ("SRV-2026-006", pid["BS-AP-2026-002"], parcel_id["BS-CHK-018"], uid["vro@bhumisetu.gov.in"], "2026-12-23", None, "Scheduled", None, None, 0, 0, 0, 0, "Joint survey scheduled with rail corridor engineers."),
        ("SRV-2026-007", pid["BS-AP-2026-003"], parcel_id["BS-MNJ-011"], uid["revenue@bhumisetu.gov.in"], "2026-01-24", "2026-01-25", "Completed", 4.20, 0.30, 1, 2, 15, 0, "Two storage sheds assessed by R&B engineering wing."),
        ("SRV-2026-008", pid["BS-AP-2026-004"], parcel_id["BS-GDP-014"], uid["vro@bhumisetu.gov.in"], "2025-10-08", "2025-10-09", "Completed", 2.20, 0.25, 1, 0, 11, 1, "Pipeline right-of-way verified and pegged cleanly."),
    ]
    conn.executemany(
        """INSERT INTO surveys (survey_code, project_id, parcel_id, assigned_officer_id, scheduled_date, completed_date, status, recorded_area_acres, gps_accuracy_m, boundary_verified, structures_count, trees_count, wells_count, remarks)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        surveys_data,
    )

    # 6. Public Notifications
    notices_data = [
        ("AP-GAZ-2026-101", pid["BS-AP-2026-001"], vid["Bhogapuram"], "Preliminary Notification (Sec 11)", "Section 11(1) Preliminary Notification — Airport 6-Lane Approach Expressway", "Notice is hereby given that land parcels listed in Survey Nos. 101/2A, 102/1B of Bhogapuram village are required for public purpose: 6-lane access corridor to Bhogapuram International Airport.", "2026-01-20", "2026-03-21", uid["collector@bhumisetu.gov.in"], "Closed"),
        ("AP-GAZ-2026-102", pid["BS-AP-2026-001"], vid["Ravivalasa"], "Award Hearing Notice", "Public Hearing Schedule for Ravivalasa Compensation & Objections", "Landowners in Ravivalasa holding Survey Nos. 302/4, 305/1A, and 309/2 are invited to attend the District Collectorate hearing camp at Bhogapuram Tahsildar Office.", "2026-03-02", "2026-12-30", uid["collector@bhumisetu.gov.in"], "Published"),
        ("AP-GAZ-2026-103", pid["BS-AP-2026-002"], vid["Amatham"], "Preliminary Notification (Sec 11)", "Preliminary Notification — Vizianagaram–Bhogapuram Rail Link Spur", "Public notice under Section 11 for proposed electrified rail link spur passing through Amatham and Chakivalasa revenue villages. Objections may be filed within 60 days on BhumiSetu.", "2026-11-12", "2027-01-11", uid["authority@bhumisetu.gov.in"], "Published"),
        ("AP-GAZ-2026-104", pid["BS-AP-2026-003"], vid["Munjeru"], "Final Declaration (Sec 19)", "Section 19 Declaration — Munjeru Coastal Cargo & Logistics Park", "Following Social Impact Assessment clearance, the Government of Andhra Pradesh declares the specified Munjeru corridor lands for integrated air-cargo logistics development.", "2026-10-18", "2027-01-18", uid["authority@bhumisetu.gov.in"], "Published"),
        ("AP-GAZ-2026-105", pid["BS-AP-2026-004"], vid["Gudepuvalasa"], "Possession Notice", "Handover & Possession Notice — Aviation Water Supply & Green Belt", "Full compensation having been disbursed via DBT, physical possession of Gudepuvalasa Survey Nos. 501/1A, 503/2, and 507/4B is being formalized.", "2026-11-28", "2026-12-28", uid["collector@bhumisetu.gov.in"], "Published"),
        ("AP-GAZ-2026-106", pid["BS-AP-2026-002"], vid["Chakivalasa"], "Rehabilitation Scheme (Sec 16)", "Draft R&R Scheme Publication — Chakivalasa Rail Spur Corridor", "Draft Rehabilitation & Resettlement entitlements for affected families in Chakivalasa are open for public consultation at the Village Secretariat and online.", "2026-12-01", "2027-01-15", uid["collector@bhumisetu.gov.in"], "Published"),
    ]
    conn.executemany(
        """INSERT INTO public_notifications (notice_number, project_id, village_id, notice_type, title, content, gazette_date, deadline_date, published_by, status)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        notices_data,
    )

    # 7. Objections & Grievances
    objections_data = [
        ("OBJ-2026-001", pid["BS-AP-2026-001"], parcel_id["BS-RVL-005"], uid["srinivas.g@bhumisetu.gov.in"], "Valuation Too Low", "Highway frontage rate not reflected in guideline value", "Parcel 302/4 lies within 180 meters of the existing arterial road with two-crop irrigation. Requesting market rate revision from Rs. 51L/acre to Rs. 64L/acre based on recent registered deeds.", "Hearing Scheduled", "High", "2026-12-26", None, uid["collector@bhumisetu.gov.in"], None),
        ("OBJ-2026-002", pid["BS-AP-2026-003"], parcel_id["BS-MNJ-012"], uid["farmer@bhumisetu.gov.in"], "Boundary Error", "Eastern boundary overlap with adjacent tank bund", "During DGPS marking, 0.08 acres of existing drainage bund was marked inside acquisition line. Please re-verify using 1984 village map.", "Under Review", "Medium", None, None, uid["revenue@bhumisetu.gov.in"], None),
        ("OBJ-2026-003", pid["BS-AP-2026-002"], parcel_id["BS-AMG-008"], uid["lakshmi.k@bhumisetu.gov.in"], "Rehabilitation & Resettlement", "Request for alternate agricultural access road", "The rail spur bisects our approach track to northern grazing fields. Kindly provision an underpass culvert or service lane in final layout.", "Open", "Medium", None, None, uid["collector@bhumisetu.gov.in"], None),
        ("OBJ-2026-004", pid["BS-AP-2026-001"], parcel_id["BS-BHG-001"], uid["farmer@bhumisetu.gov.in"], "Wrong Classification", "Borewell and fruit orchard omitted in initial notice", "Initial draft notice missed 18 mango/coconut trees and a submersible borewell pump installed in 2021.", "Resolved", "Low", "2026-02-18", "Joint field inspection verified 18 trees and 1 borewell. Rs. 4.8L asset valuation added prior to Collector sanction.", uid["revenue@bhumisetu.gov.in"], "2026-02-22 15:40:00"),
        ("OBJ-2026-005", pid["BS-AP-2026-003"], parcel_id["BS-MNJ-011"], None, "Environmental Concern", "Stormwater runoff safeguard request", "Ensure elevated drainage channels around logistics warehouse perimeter to prevent monsoon flooding of neighboring fields.", "Resolved", "Low", "2026-03-08", "APAIC engineering wing incorporated 2.5m stormwater drain in approved DPR.", uid["authority@bhumisetu.gov.in"], "2026-03-14 11:20:00"),
        ("OBJ-2026-006", pid["BS-AP-2026-001"], parcel_id["BS-RVL-005"], uid["srinivas.g@bhumisetu.gov.in"], "Ownership Dispute", "Co-sharer partition decree submission", "Submitting civil court compromise memo confirming 100% compensation share to primary pattadar.", "Open", "High", None, None, uid["revenue@bhumisetu.gov.in"], None),
    ]
    conn.executemany(
        """INSERT INTO objections (ticket_number, project_id, parcel_id, submitted_by, category, subject, description, status, priority, hearing_date, resolution_notes, assigned_to, resolved_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        objections_data,
    )

    # 8. Compensation Awards (RFCTLARR-inspired: Base = Area*Rate*Multiplier, Solatium = 100% of Base, + Assets + 12% Interest + R&R)
    def add_comp(award_no, pcode, rate, mult, struct, trees, rehab, cstatus, pstatus, pref, pdate, acct, approved_by=None, approved_at=None, notes=""):
        row = conn.execute("SELECT id, project_id, owner_id, area_acres FROM land_parcels WHERE parcel_code = ?", (pcode,)).fetchone()
        area = row["area_acres"]
        base = round(area * rate * mult, 2)
        solatium = round(base * 1.0, 2)  # 100% statutory solatium
        interest = round(base * 0.12, 2) # 12% additional market value/interest
        total = round(base + solatium + struct + trees + interest + rehab, 2)
        conn.execute(
            """INSERT INTO compensations (award_number, parcel_id, project_id, owner_id, land_area_acres, market_rate_per_acre, rural_multiplier, base_land_value, solatium_percent, solatium_amount, structures_value, trees_crops_value, interest_percent, interest_amount, rehabilitation_grant, total_compensation, calculation_status, payment_status, payment_reference, payment_date, bank_account_masked, approved_by, approved_at, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, 100, ?, ?, ?, 12, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (award_no, row["id"], row["project_id"], row["owner_id"], area, rate, mult, base, solatium, struct, trees, interest, rehab, total, cstatus, pstatus, pref, pdate, acct, approved_by, approved_at, notes),
        )

    add_comp("AWD-2026-001", "BS-BHG-001", 4200000, 1.5, 320000, 160000, 500000, "Approved", "Processing", "PFMS-AP-88412", None, "SBI XXXX-4410", uid["collector@bhumisetu.gov.in"], "2026-12-08 14:15:00", "Approved by District Collector; queued for DBT batch #14.")
    add_comp("AWD-2026-002", "BS-BHG-002", 4600000, 1.5, 0, 280000, 500000, "Paid", "Disbursed", "APDBT2611049921", "2026-11-04", "SBI XXXX-4410", uid["collector@bhumisetu.gov.in"], "2026-10-28 10:05:00", "Full compensation credited via PFMS/CFMS.")
    add_comp("AWD-2026-003", "BS-BHG-004", 4000000, 1.5, 120000, 95000, 500000, "Paid", "Disbursed", "APDBT2609221180", "2026-09-22", "APGB XXXX-2218", uid["collector@bhumisetu.gov.in"], "2026-09-12 16:40:00", "Paid and land handed over to Water Resources Dept.")
    add_comp("AWD-2026-004", "BS-RVL-006", 6200000, 1.25, 850000, 50000, 500000, "Recommended", "Unpaid", None, None, "HDFC XXXX-6091", None, None, "Commercial highway frontage; recommended by MRO for Collector sanction.")
    add_comp("AWD-2026-005", "BS-RVL-007", 4700000, 1.5, 0, 110000, 500000, "Paid", "Disbursed", "APDBT2610157734", "2026-10-15", "UBI XXXX-7142", uid["collector@bhumisetu.gov.in"], "2026-10-03 11:30:00", "Disbursed without dispute.")
    add_comp("AWD-2026-006", "BS-MNJ-013", 4950000, 1.25, 420000, 0, 500000, "Calculated", "Unpaid", None, None, "ICICI XXXX-8820", None, None, "Initial award sheet computed; awaiting RDO sign-off.")
    add_comp("AWD-2026-007", "BS-GDP-014", 3300000, 1.5, 0, 145000, 500000, "Paid", "Disbursed", "APDBT2609184421", "2026-09-18", "CANARA XXXX-3109", uid["collector@bhumisetu.gov.in"], "2026-09-05 09:50:00", "Disbursed and physical possession signed.")
    add_comp("AWD-2026-008", "BS-GDP-015", 3650000, 1.5, 180000, 210000, 500000, "Paid", "Disbursed", "APDBT2608293302", "2026-08-29", "CANARA XXXX-3109", uid["collector@bhumisetu.gov.in"], "2026-08-18 12:10:00", "Handover certificate archived.")
    add_comp("AWD-2026-009", "BS-GDP-016", 2400000, 1.0, 0, 0, 0, "Approved", "Disbursed", "APGOVT-TRANS-041", "2026-08-10", "GOVT TREASURY", uid["authority@bhumisetu.gov.in"], "2026-08-05 15:00:00", "Inter-departmental government land transfer settled.")
    add_comp("AWD-2026-010", "BS-RVL-005", 5100000, 1.5, 250000, 90000, 500000, "On Hold", "Unpaid", None, None, "SBI XXXX-5541", None, None, "On hold pending valuation objection hearing OBJ-2026-001.")

    # 9. Documents
    docs_data = [
        (parcel_id["BS-BHG-001"], pid["BS-AP-2026-001"], None, uid["farmer@bhumisetu.gov.in"], "Title Deed / Patta", "Pattadar_Passbook_101_2A.txt", "sample_patta_bhg101.txt", 342, "text/plain", "Verified", "Matched with Bhogapuram Webland records.", uid["revenue@bhumisetu.gov.in"]),
        (parcel_id["BS-AMG-008"], pid["BS-AP-2026-002"], None, uid["lakshmi.k@bhumisetu.gov.in"], "Adangal / Pahani", "Adangal_Amatham_204_1B.txt", "sample_adangal_amg204.txt", 336, "text/plain", "Verified", "Current Fasli crop entry confirmed.", uid["vro@bhumisetu.gov.in"]),
        (parcel_id["BS-RVL-005"], pid["BS-AP-2026-001"], None, uid["srinivas.g@bhumisetu.gov.in"], "ROR-1B", "ROR1B_Ravivalasa_302_4.txt", "sample_ror1b_rvl302.txt", 268, "text/plain", "Pending", "Under verification alongside partition memo.", None),
        (parcel_id["BS-MNJ-011"], pid["BS-AP-2026-003"], None, uid["revenue@bhumisetu.gov.in"], "Survey Sketch (FMB)", "FMB_Sketch_Munjeru_401_3.svg", "sample_fmb_mnj401.svg", 820, "image/svg+xml", "Verified", "DGPS polygon aligned.", uid["collector@bhumisetu.gov.in"]),
        (parcel_id["BS-GDP-014"], pid["BS-AP-2026-004"], None, uid["padmavathi.r@bhumisetu.gov.in"], "Encumbrance Certificate", "EC_Gudepuvalasa_501_1A.txt", "sample_ec_gdp501.txt", 285, "text/plain", "Verified", "Nil encumbrance verified for 16 years.", uid["revenue@bhumisetu.gov.in"]),
        (parcel_id["BS-RVL-005"], pid["BS-AP-2026-001"], 1, uid["srinivas.g@bhumisetu.gov.in"], "Objection Evidence", "Adjacent_Sale_Deed_Ref.txt", "sample_objection_evd.txt", 242, "text/plain", "Pending", "Submitted with objection OBJ-2026-001.", None),
        (parcel_id["BS-GDP-014"], pid["BS-AP-2026-004"], None, uid["collector@bhumisetu.gov.in"], "Payment Receipt", "DBT_Receipt_AWD_2026_007.txt", "sample_payment_receipt.txt", 289, "text/plain", "Verified", "UTR confirmed by PFMS gateway.", uid["authority@bhumisetu.gov.in"]),
        (parcel_id["BS-GDP-014"], pid["BS-AP-2026-004"], None, uid["revenue@bhumisetu.gov.in"], "Possession Certificate", "Possession_Cert_BS_GDP_014.txt", "sample_possession_cert.txt", 215, "text/plain", "Verified", "Signed by MRO and landowner.", uid["collector@bhumisetu.gov.in"]),
    ]
    conn.executemany(
        """INSERT INTO documents (parcel_id, project_id, objection_id, uploaded_by, doc_type, file_name, stored_name, file_size, mime_type, verification_status, remarks, verified_by)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        docs_data,
    )

    # 10. Activity / Workflow Logs
    logs_data = [
        (pid["BS-AP-2026-001"], parcel_id["BS-BHG-001"], 8, 9, "Approval", "Compensation Award AWD-2026-001 Approved", "Sanctioned Rs. 1.72 Cr including 100% solatium & asset value.", uid["collector@bhumisetu.gov.in"], "Smt. Ananya Reddy IAS", "district_collector"),
        (pid["BS-AP-2026-004"], parcel_id["BS-GDP-015"], 11, 12, "Final Handover", "Final Handover Completed — BS-GDP-015", "1.60 acres formally handed to AP Water Resources Dept.", uid["collector@bhumisetu.gov.in"], "Smt. Ananya Reddy IAS", "district_collector"),
        (pid["BS-AP-2026-002"], parcel_id["BS-AMG-008"], 4, 5, "Public Notification", "Sec. 11 Notification Published for Amatham", "60-day objection window active on portal.", uid["authority@bhumisetu.gov.in"], "Dr. Ramesh Babu IAS", "govt_authority"),
        (pid["BS-AP-2026-001"], parcel_id["BS-RVL-005"], 5, 6, "Objections", "High-Priority Valuation Objection Filed", "Ticket OBJ-2026-001 hearing scheduled for 26 Dec 2026.", uid["srinivas.g@bhumisetu.gov.in"], "Srinivasulu Gudimetla", "farmer"),
        (pid["BS-AP-2026-003"], parcel_id["BS-MNJ-011"], 6, 7, "Legal Verification", "Legal Clearance Granted — Munjeru 401/3", "Encumbrance certificate & title chain cleared.", uid["revenue@bhumisetu.gov.in"], "K. Suresh Kumar", "revenue_officer"),
        (pid["BS-AP-2026-001"], parcel_id["BS-BHG-002"], 9, 10, "Payment", "DBT Payment Disbursed — AWD-2026-002", "PFMS Ref APDBT2611049921 settled to SBI account.", uid["collector@bhumisetu.gov.in"], "Smt. Ananya Reddy IAS", "district_collector"),
        (pid["BS-AP-2026-004"], parcel_id["BS-GDP-014"], 10, 11, "Land Possession", "Possession Certificate Executed", "Physical boundary markers handed to field engineer.", uid["vro@bhumisetu.gov.in"], "M. Praveen Varma", "revenue_officer"),
        (pid["BS-AP-2026-002"], parcel_id["BS-CHK-017"], 2, 3, "Survey", "DGPS Survey Initiated at Chakivalasa", "Cashew plantation & borewell count underway.", uid["revenue@bhumisetu.gov.in"], "K. Suresh Kumar", "revenue_officer"),
        (pid["BS-AP-2026-003"], parcel_id["BS-MNJ-013"], 7, 8, "Compensation Calculation", "Award Sheet Computed — AWD-2026-006", "Market rate Rs. 49.5L/acre with 1.25x corridor multiplier.", uid["revenue@bhumisetu.gov.in"], "K. Suresh Kumar", "revenue_officer"),
        (pid["BS-AP-2026-002"], None, 1, 2, "Land Identification", "GIS Parcels Mapped for Rail Spur", "168.5 acres identified across Amatham & Chakivalasa.", uid["developer@bhumisetu.gov.in"], "Arjun Rao Naidu", "project_developer"),
    ]
    conn.executemany(
        """INSERT INTO workflow_logs (project_id, parcel_id, from_stage, to_stage, stage_name, action_title, remarks, actor_id, actor_name, actor_role)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        logs_data,
    )

    conn.commit()
    conn.close()
    return True


if __name__ == "__main__":
    seed_database(force=True)
    print("BhumiSetu database seeded successfully with Bhogapuram Airport demo data!")
