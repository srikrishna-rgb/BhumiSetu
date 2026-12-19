from functools import wraps
from flask import session, redirect, url_for, flash, jsonify, request
from database import get_db

def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    db = get_db()
    user = db.execute("SELECT id, full_name, email, role, phone, village, aadhaar_masked, department, designation, organization, verified, created_at FROM users WHERE id = ?", (user_id,)).fetchone()
    return dict(user) if user else None

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required"}), 401
            flash("Please sign in to access this portal feature.", "warning")
            return redirect(url_for("main.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped_view

def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            user = get_current_user()
            if not user:
                if request.path.startswith("/api/"):
                    return jsonify({"error": "Authentication required"}), 401
                flash("Please sign in to continue.", "warning")
                return redirect(url_for("main.login", next=request.path))
            if user["role"] not in roles:
                if request.path.startswith("/api/"):
                    return jsonify({"error": "You do not have permission for this action."}), 403
                flash("Access denied: insufficient role privileges for that page.", "danger")
                return redirect(url_for("dashboard.home"))
            return view(*args, **kwargs)
        return wrapped_view
    return decorator

def allowed_file(filename, allowed_extensions):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions
