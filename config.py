import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get("BHUMISETU_SECRET_KEY", "bhumisetu-ap-bhogapuram-hackathon-secret-2026")
    DATABASE_PATH = os.environ.get("BHUMISETU_DB_PATH", os.path.join(BASE_DIR, "bhumisetu.db"))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB max upload size
    ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "doc", "docx", "txt", "csv", "svg"}
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Canonical 12-stage Land Acquisition Workflow
    WORKFLOW_STAGES = [
        {"id": 1, "key": "proposal", "name": "Project Proposal", "short": "Proposal", "color": "#1e3a8a", "icon": "fa-file-signature", "description": "Government agency or developer submits infrastructure project proposal."},
        {"id": 2, "key": "identification", "name": "Land Identification", "short": "Identification", "color": "#1d4ed8", "icon": "fa-map-location-dot", "description": "Village-wise land parcels and survey numbers are mapped on GIS."},
        {"id": 3, "key": "survey", "name": "Survey", "short": "Survey", "color": "#0284c7", "icon": "fa-compass-drafting", "description": "Field survey teams verify boundaries, acreage, structures, and trees."},
        {"id": 4, "key": "owner_verification", "name": "Owner Verification", "short": "Verification", "color": "#0891b2", "icon": "fa-user-check", "description": "Revenue officers cross-check Patta, Adangal, ROR-1B, and title deeds."},
        {"id": 5, "key": "public_notification", "name": "Public Notification", "short": "Notification", "color": "#0d9488", "icon": "fa-bullhorn", "description": "Gazette notification (Sec. 11) issued publicly inviting feedback."},
        {"id": 6, "key": "objections", "name": "Objections", "short": "Objections", "color": "#d97706", "icon": "fa-scale-unbalanced", "description": "Affected landowners register grievances and attend hearings."},
        {"id": 7, "key": "legal_verification", "name": "Legal Verification", "short": "Legal Check", "color": "#ca8a04", "icon": "fa-gavel", "description": "Encumbrance check, dispute clearance, and final legal sign-off."},
        {"id": 8, "key": "compensation_calc", "name": "Compensation Calculation", "short": "Valuation", "color": "#65a30d", "icon": "fa-calculator", "description": "RFCTLARR-based market value, solatium, asset valuation & R&R computed."},
        {"id": 9, "key": "approval", "name": "Approval", "short": "Approval", "color": "#16a34a", "icon": "fa-stamp", "description": "District Collector and State Authority review and sanction award."},
        {"id": 10, "key": "payment", "name": "Payment", "short": "Payment", "color": "#15803d", "icon": "fa-indian-rupee-sign", "description": "Direct Benefit Transfer (DBT) disbursement tracked to landowner bank."},
        {"id": 11, "key": "possession", "name": "Land Possession", "short": "Possession", "color": "#047857", "icon": "fa-flag-checkered", "description": "Physical possession certificate signed after full compensation payout."},
        {"id": 12, "key": "handover", "name": "Final Handover", "short": "Handover", "color": "#065f46", "icon": "fa-handshake", "description": "Cleared land officially handed over to the project developer."},
    ]

    STAGE_STATUS_MAP = {
        1: "Proposed",
        2: "Identified",
        3: "Surveyed",
        4: "Owner Verified",
        5: "Notified",
        6: "Objection Raised",
        7: "Legal Cleared",
        8: "Valuation Done",
        9: "Approved",
        10: "Paid",
        11: "Possessed",
        12: "Handed Over",
    }

    ROLES = {
        "govt_authority": {
            "label": "Government Authority",
            "short": "Govt Authority",
            "badge_class": "badge-navy",
            "icon": "fa-landmark",
            "description": "State-level oversight, project approvals, policy notifications & national analytics."
        },
        "district_collector": {
            "label": "District Collector",
            "short": "Collector",
            "badge_class": "badge-blue",
            "icon": "fa-user-tie",
            "description": "Vizianagaram district administration, compensation approvals, hearings & handover."
        },
        "revenue_officer": {
            "label": "Revenue Officer",
            "short": "Revenue Officer",
            "badge_class": "badge-teal",
            "icon": "fa-clipboard-check",
            "description": "MRO/VRO field surveys, ownership verification, document checks & parcel updates."
        },
        "farmer": {
            "label": "Farmer / Landowner",
            "short": "Landowner",
            "badge_class": "badge-green",
            "icon": "fa-seedling",
            "description": "Submit land records, upload deeds, track acquisition status, file objections & view payouts."
        },
        "project_developer": {
            "label": "Project Developer",
            "short": "Developer",
            "badge_class": "badge-slate",
            "icon": "fa-building-columns",
            "description": "Propose infrastructure projects, monitor land readiness, corridor progress & handovers."
        },
    }
