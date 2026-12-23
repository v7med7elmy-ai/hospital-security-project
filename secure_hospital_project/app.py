import os
import re
import secrets
import sqlite3
import time
from contextlib import closing
from datetime import date, timedelta

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFError, CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "hospital.db")

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32),
    WTF_CSRF_TIME_LIMIT=3600,
    SESSION_COOKIE_SECURE=True,       # Cookie is sent over HTTPS only
    SESSION_COOKIE_HTTPONLY=True,     # JavaScript cannot read the cookie
    SESSION_COOKIE_SAMESITE="Lax",   # Helps reduce cross-site request risks
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
    SESSION_REFRESH_EACH_REQUEST=True,
    MAX_CONTENT_LENGTH=1 * 1024 * 1024,
)

csrf = CSRFProtect(app)

MAX_ATTEMPTS = 5
LOCKOUT_SECONDS = 60


def get_db():
    """Open a SQLite connection and ensure the login-throttling table exists."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS login_attempts (
            username TEXT PRIMARY KEY,
            failed_count INTEGER NOT NULL DEFAULT 0,
            locked_until REAL NOT NULL DEFAULT 0
        )
        """
    )
    return conn


def password_is_valid(password):
    """Project password policy: 8+ chars, at least one ASCII letter and digit."""
    return (
        len(password) >= 8
        and len(password) <= 128
        and re.search(r"[A-Za-z]", password) is not None
        and re.search(r"[0-9]", password) is not None
    )


@app.after_request
def add_security_headers(response):
    """Add browser security headers to every response."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "form-action 'self'; "
        "frame-ancestors 'none'"
    )
    # Send HSTS only when the current request is already using HTTPS.
    if request.is_secure:
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    # Avoid storing pages containing private patient information in shared caches.
    response.headers["Cache-Control"] = "no-store"
    response.headers.pop("Server", None)
    return response


@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    return render_template("error.html", message="The form expired or its security token is invalid. Please go back, refresh, and try again."), 400


@app.errorhandler(403)
def forbidden(_error):
    return render_template("error.html", message="You are not authorized to access this resource."), 403


@app.errorhandler(404)
def not_found(_error):
    return render_template("error.html", message="The requested page was not found."), 404


@app.route("/")
def home():
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template("register.html", error="Please fill all fields."), 400
        if len(username) > 50 or not re.fullmatch(r"[A-Za-z0-9_.-]+", username):
            return render_template("register.html", error="Username must be 1–50 characters and contain only letters, numbers, dot, underscore or hyphen."), 400
        if not password_is_valid(password):
            return render_template("register.html", error="Password must be 8–128 characters and include at least one letter and one number."), 400

        # Public registration must never let a visitor create a privileged Doctor account.
        role = "patient"
        hashed_password = generate_password_hash(password)

        with closing(get_db()) as db:
            existing = db.execute(
                "SELECT id FROM users WHERE username = ?", (username,)
            ).fetchone()
            if existing:
                return render_template("register.html", error="Username already taken."), 409
            db.execute(
                "INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
                (username, hashed_password, role, username),
            )
            db.commit()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        now = time.time()

        with closing(get_db()) as db:
            attempt = db.execute(
                "SELECT failed_count, locked_until FROM login_attempts WHERE username = ?",
                (username,),
            ).fetchone()

            if attempt and attempt["locked_until"] > now:
                remaining = max(1, int(attempt["locked_until"] - now))
                return render_template(
                    "login.html",
                    error=f"Too many failed attempts. Try again in {remaining} seconds.",
                ), 429

            user = db.execute(
                "SELECT id, username, password, role FROM users WHERE username = ?",
                (username,),
            ).fetchone()

            if user and check_password_hash(user["password"], password):
                db.execute("DELETE FROM login_attempts WHERE username = ?", (username,))
                db.commit()
                # Clear any old session data before creating the authenticated session.
                session.clear()
                session.permanent = True
                session["user_id"] = user["id"]
                session["role"] = user["role"]
                if user["role"] == "doctor":
                    return redirect(url_for("doctor_patients"))
                return redirect(url_for("my_appointments"))

            failed_count = (attempt["failed_count"] if attempt else 0) + 1
            locked_until = now + LOCKOUT_SECONDS if failed_count >= MAX_ATTEMPTS else 0
            if locked_until:
                failed_count = 0
            db.execute(
                """INSERT INTO login_attempts (username, failed_count, locked_until)
                   VALUES (?, ?, ?)
                   ON CONFLICT(username) DO UPDATE SET
                     failed_count = excluded.failed_count,
                     locked_until = excluded.locked_until""",
                (username, failed_count, locked_until),
            )
            db.commit()

        return render_template("login.html", error="Wrong username or password."), 401

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/my_appointments")
def my_appointments():
    if "user_id" not in session:
        return redirect(url_for("login"))
    if session.get("role") != "patient":
        abort(403)

    with closing(get_db()) as db:
        rows = db.execute(
            "SELECT a.date, a.notes, u.full_name AS doctor_name "
            "FROM appointments a JOIN users u ON a.doctor_id = u.id "
            "WHERE a.patient_id = ? ORDER BY a.date",
            (session["user_id"],),
        ).fetchall()
    return render_template("my_appointments.html", appointments=rows)


@app.route("/book", methods=["GET", "POST"])
def book():
    if "user_id" not in session:
        return redirect(url_for("login"))
    if session.get("role") != "patient":
        abort(403)

    if request.method == "POST":
        doctor_id_raw = request.form.get("doctor_id", "")
        appointment_date = request.form.get("date", "")
        notes = request.form.get("notes", "").strip()

        try:
            doctor_id = int(doctor_id_raw)
            parsed_date = date.fromisoformat(appointment_date)
        except (TypeError, ValueError):
            return render_template("error.html", message="Please provide a valid doctor and appointment date."), 400

        if parsed_date < date.today():
            return render_template("error.html", message="Appointment date cannot be in the past."), 400
        if len(notes) > 500:
            return render_template("error.html", message="Notes must be 500 characters or fewer."), 400

        with closing(get_db()) as db:
            doctor = db.execute(
                "SELECT id FROM users WHERE id = ? AND role = 'doctor'", (doctor_id,)
            ).fetchone()
            if not doctor:
                abort(400)
            db.execute(
                "INSERT INTO appointments (patient_id, doctor_id, date, notes) VALUES (?, ?, ?, ?)",
                (session["user_id"], doctor_id, parsed_date.isoformat(), notes),
            )
            db.commit()
        return redirect(url_for("my_appointments"))

    with closing(get_db()) as db:
        doctors = db.execute(
            "SELECT id, full_name, specialty FROM users WHERE role = 'doctor' ORDER BY full_name"
        ).fetchall()
    return render_template("book.html", doctors=doctors)


@app.route("/search")
def search():
    query_text = request.args.get("q", "").strip()
    if len(query_text) > 80:
        return render_template("search.html", searched=True, results=[], error="Search must be 80 characters or fewer."), 400
    if not query_text:
        return render_template("search.html", searched=False, results=[], error=None)

    pattern = f"%{query_text}%"
    with closing(get_db()) as db:
        results = db.execute(
            "SELECT id, full_name, specialty FROM users WHERE role = 'doctor' "
            "AND (full_name LIKE ? OR specialty LIKE ?) ORDER BY full_name",
            (pattern, pattern),
        ).fetchall()
    return render_template("search.html", searched=True, results=results, error=None)


@app.route("/doctor_patients")
def doctor_patients():
    if "user_id" not in session:
        return redirect(url_for("login"))
    if session.get("role") != "doctor":
        abort(403)

    with closing(get_db()) as db:
        rows = db.execute(
            "SELECT a.date, u.full_name AS patient_name, u.id AS patient_id "
            "FROM appointments a JOIN users u ON a.patient_id = u.id "
            "WHERE a.doctor_id = ? ORDER BY a.date",
            (session["user_id"],),
        ).fetchall()
    return render_template("doctor_patients.html", patients=rows)


@app.route("/patient/<int:patient_id>")
def patient_file(patient_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    role = session.get("role")
    user_id = session["user_id"]

    with closing(get_db()) as db:
        if role == "patient":
            # A patient may read only their own file.
            if patient_id != user_id:
                abort(403)
        elif role == "doctor":
            # A doctor may read only a patient with an appointment assigned to them.
            assigned = db.execute(
                "SELECT 1 FROM appointments WHERE doctor_id = ? AND patient_id = ? LIMIT 1",
                (user_id, patient_id),
            ).fetchone()
            if not assigned:
                abort(403)
        else:
            abort(403)

        row = db.execute(
            "SELECT u.full_name, m.diagnosis FROM users u "
            "LEFT JOIN medical_records m ON m.patient_id = u.id "
            "WHERE u.id = ? AND u.role = 'patient'",
            (patient_id,),
        ).fetchone()

    if row is None:
        abort(404)
    return render_template(
        "patient_file.html",
        patient_id=patient_id,
        name=row["full_name"],
        diagnosis=row["diagnosis"],
    )


if __name__ == "__main__":
    # Local HTTPS for the cybersecurity lab. The adhoc certificate is self-signed.
    app.run(host="127.0.0.1", port=5001, debug=False, ssl_context="adhoc")
