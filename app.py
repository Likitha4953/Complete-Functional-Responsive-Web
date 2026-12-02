"""EcoTrack - Smart E-Waste Disposal and Collection Management System.

Run locally with:
    pip install -r requirements.txt
    python app.py
"""

import hmac
from datetime import date, datetime
from functools import wraps

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

import helpers
import validation
from config import ADMIN_PASSCODE, DATABASE, SECRET_KEY, STATUSES
from db import close_db, execute_db, get_db, init_db, query_db

app = Flask(__name__)
app.config["DATABASE"] = DATABASE
app.config["SECRET_KEY"] = SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.teardown_appcontext(close_db)

# Create the tables and demo data on first start (safe to run every time).
init_db(app)


def admin_required(view):
    """Only signed-in administrators may open the admin pages."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            flash("Sign in with the admin passcode to open that page.", "info")
            return redirect(url_for("admin_login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


@app.template_filter("datefmt")
def datefmt(value, mode="datetime"):
    """Render SQLite timestamps as '03 May 2026, 10:12'."""
    if not value:
        return "-"
    try:
        parsed = datetime.fromisoformat(str(value).replace("T", " "))
    except ValueError:
        return value
    if mode == "date":
        return parsed.strftime("%d %b %Y")
    return parsed.strftime("%d %b %Y, %H:%M")


# ---------------------------------------------------------------------------
# Home
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    stats = helpers.dashboard_stats()
    categories = query_db("SELECT id, name FROM categories ORDER BY name")
    centres = query_db(
        """
        SELECT c.*, (
            SELECT COUNT(*) FROM centre_categories cc WHERE cc.centre_id = c.id
        ) AS category_count
        FROM collection_centres c
        ORDER BY c.name
        LIMIT 3
        """
    )
    return render_template(
        "index.html",
        active="home",
        stats=stats,
        categories=categories,
        centres=centres,
        today=date.today().isoformat(),
    )


# ---------------------------------------------------------------------------
# Register e-waste
# ---------------------------------------------------------------------------
def empty_registration_form():
    return {
        "name": "",
        "email": "",
        "device_name": "",
        "category_id": "",
        "quantity": "1",
        "pickup_location": "",
        "description": "",
    }


@app.route("/register", methods=["GET", "POST"])
def register_ewaste():
    categories = query_db("SELECT id, name FROM categories ORDER BY name")
    valid_category_ids = {row["id"] for row in categories}

    form = empty_registration_form()
    errors = {}

    if request.method == "POST":
        form = {
            key: (request.form.get(key) or "").strip()
            for key in empty_registration_form()
        }
        data, errors = validation.validate_registration(request.form, valid_category_ids)

        if not errors:
            user_id = helpers.ensure_user(data["name"], data["email"])
            entry_id = execute_db(
                """
                INSERT INTO ewaste_registrations
                    (user_id, category_id, device_name, quantity,
                     pickup_location, description)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    data["category_id"],
                    data["device_name"],
                    data["quantity"],
                    data["pickup_location"],
                    data["description"],
                ),
            )
            flash(
                f"Entry #{entry_id} saved. Now pick a collection centre and "
                "request a pickup.",
                "success",
            )
            return redirect(url_for("request_pickup", registration=entry_id))

        flash("Please fix the highlighted fields and try again.", "error")

    return render_template(
        "register.html",
        active="register",
        categories=categories,
        form=form,
        errors=errors,
    )


# ---------------------------------------------------------------------------
# Collection centre directory
# ---------------------------------------------------------------------------
@app.route("/centres")
def collection_centres():
    q = (request.args.get("q") or "").strip()
    category = (request.args.get("category") or "all").strip()
    if category != "all" and not category.isdigit():
        category = "all"

    categories = query_db("SELECT id, name FROM categories ORDER BY name")

    sql = """
        SELECT c.*, (
            SELECT GROUP_CONCAT(cat.name, '|')
            FROM categories cat
            JOIN centre_categories cc ON cc.category_id = cat.id
            WHERE cc.centre_id = c.id
            ORDER BY cat.name
        ) AS category_names
        FROM collection_centres c
    """
    where = []
    params = []
    if q:
        where.append("(c.name LIKE ? OR c.address LIKE ?)")
        params.extend([f"%{q}%", f"%{q}%"])
    if category != "all":
        where.append(
            "EXISTS (SELECT 1 FROM centre_categories cc2 "
            "WHERE cc2.centre_id = c.id AND cc2.category_id = ?)"
        )
        params.append(int(category))
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY c.name"

    rows = query_db(sql, tuple(params))
    centres = []
    for row in rows:
        centre = dict(row)
        names = centre.pop("category_names") or ""
        centre["categories"] = [name for name in names.split("|") if name]
        centres.append(centre)

    total = query_db(
        "SELECT COUNT(*) AS total FROM collection_centres", one=True
    )["total"]

    return render_template(
        "centres.html",
        active="centres",
        centres=centres,
        categories=categories,
        q=q,
        category=category,
        total=total,
    )


# ---------------------------------------------------------------------------
# Pickup requests
# ---------------------------------------------------------------------------
@app.route("/request-pickup", methods=["GET", "POST"])
def request_pickup():
    registrations = query_db(
        """
        SELECT r.id, r.device_name, r.quantity, r.created_at,
               cat.name AS category, u.name AS owner, u.email
        FROM ewaste_registrations r
        JOIN users u ON u.id = r.user_id
        JOIN categories cat ON cat.id = r.category_id
        ORDER BY r.id DESC
        """
    )
    registration_ids = {row["id"] for row in registrations}

    centres = query_db(
        "SELECT id, name, address FROM collection_centres ORDER BY name"
    )
    centre_ids = {row["id"] for row in centres}

    form = {
        "registration_id": (request.args.get("registration") or "").strip(),
        "centre_id": "",
        "preferred_date": "",
        "notes": "",
    }
    errors = {}

    if request.method == "POST":
        form = {
            key: (request.form.get(key) or "").strip()
            for key in ("registration_id", "centre_id", "preferred_date", "notes")
        }
        data, errors = validation.validate_pickup(
            request.form, registration_ids, centre_ids
        )

        if not errors:
            registration = query_db(
                "SELECT user_id FROM ewaste_registrations WHERE id = ?",
                (data["registration_id"],),
                one=True,
            )
            code = helpers.generate_request_code()
            execute_db(
                """
                INSERT INTO pickup_requests
                    (request_code, registration_id, centre_id, user_id,
                     preferred_date, notes, status)
                VALUES (?, ?, ?, ?, ?, ?, 'Pending')
                """,
                (
                    code,
                    data["registration_id"],
                    data["centre_id"],
                    registration["user_id"],
                    data["preferred_date"],
                    data["notes"],
                ),
            )
            flash(
                f"Pickup request submitted. Your request ID is {code}. "
                "Save it to track the collection.",
                "success",
            )
            return redirect(url_for("track_request", code=code, new=1))

        flash("Please fix the highlighted fields and try again.", "error")

    return render_template(
        "pickup.html",
        active="pickup",
        registrations=registrations,
        centres=centres,
        form=form,
        errors=errors,
        min_date=date.today().isoformat(),
    )


# ---------------------------------------------------------------------------
# Track a request
# ---------------------------------------------------------------------------
@app.route("/track")
def track_request():
    code = (request.args.get("code") or "").strip().upper()
    is_new = request.args.get("new") == "1"

    pickup = None
    centre = None
    not_found = False

    if code:
        pickup = query_db(
            """
            SELECT p.*, r.device_name, r.quantity, r.pickup_location,
                   r.description, r.created_at AS registered_at,
                   cat.name AS category, u.name AS owner, u.email
            FROM pickup_requests p
            JOIN ewaste_registrations r ON r.id = p.registration_id
            JOIN categories cat ON cat.id = r.category_id
            JOIN users u ON u.id = p.user_id
            WHERE p.request_code = ?
            """,
            (code,),
            one=True,
        )
        not_found = pickup is None

        if pickup and pickup["centre_id"]:
            centre = query_db(
                "SELECT * FROM collection_centres WHERE id = ?",
                (pickup["centre_id"],),
                one=True,
            )

    steps, current_index, progress = helpers.status_progress(
        pickup["status"] if pickup else None
    )

    return render_template(
        "track.html",
        active="track",
        code=code,
        pickup=pickup,
        centre=centre,
        not_found=not_found,
        is_new=is_new,
        steps=steps,
        current_index=current_index,
        progress=progress,
    )


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("is_admin"):
        return redirect(url_for("admin_dashboard"))

    error = None
    next_url = request.args.get("next") or request.form.get("next") or ""

    if request.method == "POST":
        passcode = request.form.get("passcode") or ""
        if hmac.compare_digest(passcode, ADMIN_PASSCODE):
            session["is_admin"] = True
            flash("Signed in to the admin dashboard.", "success")
            if not next_url.startswith("/"):
                next_url = url_for("admin_dashboard")
            return redirect(next_url)
        error = "That passcode is not correct. Please try again."

    return render_template(
        "admin_login.html", active="admin", error=error, next_url=next_url
    )


@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.pop("is_admin", None)
    flash("Signed out of the admin dashboard.", "info")
    return redirect(url_for("home"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    status = (request.args.get("status") or "all").strip()
    if status not in STATUSES:
        status = "all"

    stats = helpers.dashboard_stats()

    registrations = query_db(
        """
        SELECT r.*, cat.name AS category, u.name AS owner, u.email
        FROM ewaste_registrations r
        JOIN categories cat ON cat.id = r.category_id
        JOIN users u ON u.id = r.user_id
        ORDER BY r.id DESC
        """
    )

    request_sql = """
        SELECT p.*, r.device_name, r.quantity, cat.name AS category,
               u.name AS owner, c.name AS centre_name
        FROM pickup_requests p
        JOIN ewaste_registrations r ON r.id = p.registration_id
        JOIN categories cat ON cat.id = r.category_id
        JOIN users u ON u.id = p.user_id
        LEFT JOIN collection_centres c ON c.id = p.centre_id
    """
    params = ()
    if status != "all":
        request_sql += " WHERE p.status = ?"
        params = (status,)
    request_sql += " ORDER BY p.id DESC"

    requests = query_db(request_sql, params)

    return render_template(
        "admin.html",
        active="admin",
        stats=stats,
        registrations=registrations,
        requests=requests,
        status=status,
        statuses=STATUSES,
    )


@app.route("/admin/requests/<int:request_id>/status", methods=["POST"])
@admin_required
def admin_update_status(request_id):
    new_status = (request.form.get("status") or "").strip()
    return_status = (request.form.get("return_status") or "all").strip()

    existing = query_db(
        "SELECT id FROM pickup_requests WHERE id = ?", (request_id,), one=True
    )
    if existing is None:
        abort(404)

    if new_status not in STATUSES:
        flash("That status is not valid.", "error")
        return redirect(url_for("admin_dashboard"))

    execute_db(
        "UPDATE pickup_requests SET status = ?, updated_at = datetime('now') "
        "WHERE id = ?",
        (new_status, request_id),
    )
    flash(f"Request #{request_id} marked as {new_status}.", "success")

    if return_status in STATUSES:
        return redirect(url_for("admin_dashboard", status=return_status))
    return redirect(url_for("admin_dashboard"))


# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------
@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html", active=""), 404


@app.errorhandler(500)
def internal_error(error):
    db = get_db()
    if db is not None:
        db.rollback()
    return render_template("500.html", active=""), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000, debug=True)
