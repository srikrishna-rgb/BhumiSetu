from flask import Flask, render_template
from config import Config
from database import close_db, init_db
from seed_data import seed_database
from auth import get_current_user
from routes.main_routes import main_bp
from routes.dashboard_routes import dashboard_bp
from routes.api_routes import api_bp
from routes.upload_routes import upload_bp


def format_inr(value):
    """Format a number in Indian numbering style (e.g., 1,24,50,000)."""
    try:
        val = int(round(float(value or 0)))
    except (TypeError, ValueError):
        return "0"
    neg = val < 0
    s = str(abs(val))
    if len(s) <= 3:
        res = s
    else:
        last3 = s[-3:]
        rest = s[:-3]
        groups = []
        while len(rest) > 2:
            groups.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.insert(0, rest)
        res = ",".join(groups) + "," + last3
    return f"-{res}" if neg else res


def format_crores(value):
    try:
        cr = float(value or 0) / 10000000.0
        return f"₹{cr:.2f} Cr"
    except (TypeError, ValueError):
        return "₹0.00 Cr"


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure DB schema and seed demo data on first run
    init_db(app)
    seed_database(app.config["DATABASE_PATH"], app.config["UPLOAD_FOLDER"], force=False)

    # Teardown DB connection per request
    app.teardown_appcontext(close_db)

    # Jinja filters
    app.jinja_env.filters["inr"] = format_inr
    app.jinja_env.filters["crores"] = format_crores

    # Inject user & constants globally into templates
    @app.context_processor
    def inject_globals():
        return {
            "current_user": get_current_user(),
            "roles_meta": app.config["ROLES"],
            "workflow_stages": app.config["WORKFLOW_STAGES"],
            "stage_status_map": app.config["STAGE_STATUS_MAP"],
        }

    # Register blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(upload_bp)

    @app.errorhandler(404)
    def not_found(e):
        return render_template("error.html", code=404, message="The requested BhumiSetu page could not be found."), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("error.html", code=500, message="An internal server error occurred. Please try again."), 500

    return app


app = create_app()

if __name__ == "__main__":
    print("=" * 60)
    print("  BhumiSetu - Smart National Land Acquisition Portal")
    print("  Region Demo: Bhogapuram International Airport, AP")
    print("  Open: http://127.0.0.1:5000")
    print("  Demo Password for all accounts: demo123")
    print("=" * 60)
    app.run(debug=True, host="127.0.0.1", port=5000, threaded=True)
