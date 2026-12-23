import os
import re
import sqlite3
import time
from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.urandom(24).hex()

DB_PATH = os.path.join(os.path.dirname(__file__), "hospital.db")

MAX_ATTEMPTS = 5
LOCKOUT_SECONDS = 60
failed_attempts = {}


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def home():
    return redirect("/login")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        role = request.form["role"]

        if username == "" or password == "":
            return render_template("register.html", error="Please fill all fields")

        if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
            return render_template(
                "register.html",
                error="Password must be at least 8 characters and include a letter and a number",
            )

        db = get_db()
        exists = db.execute(
            "SELECT id FROM users WHERE username = ?", (username,)
        ).fetchone()
        if exists:
            db.close()
            return render_template("register.html", error="Username already taken")

        hashed = generate_password_hash(password)
        db.execute(
            "INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
            (username, hashed, role, username),
        )
        db.commit()
        db.close()
        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        record = failed_attempts.get(username)
        if record and record.get("locked_until", 0) > time.time():
            remaining = int(record["locked_until"] - time.time())
            return render_template(
                "login.html",
                error="Account locked. Try again in " + str(remaining) + " seconds",
            )

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user["password"], password):
            failed_attempts.pop(username, None)
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            if user["role"] == "doctor":
                return redirect("/doctor_patients")
            return redirect("/my_appointments")

        record = failed_attempts.get(username, {"count": 0})
        record["count"] += 1
        if record["count"] >= MAX_ATTEMPTS:
            record["locked_until"] = time.time() + LOCKOUT_SECONDS
            record["count"] = 0
        failed_attempts[username] = record

        return render_template("login.html", error="Wrong username or password")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/my_appointments")
def my_appointments():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()
    rows = db.execute(
        "SELECT a.date, a.notes, u.full_name AS doctor_name "
        "FROM appointments a JOIN users u ON a.doctor_id = u.id "
        "WHERE a.patient_id = ? ORDER BY a.date",
        (session["user_id"],),
    ).fetchall()
    db.close()
    return render_template("my_appointments.html", appointments=rows)


@app.route("/book", methods=["GET", "POST"])
def book():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()
    if request.method == "POST":
        db.execute(
            "INSERT INTO appointments (patient_id, doctor_id, date, notes) VALUES (?, ?, ?, ?)",
            (session["user_id"], request.form["doctor_id"],
             request.form["date"], request.form["notes"]),
        )
        db.commit()
        db.close()
        return redirect("/my_appointments")

    doctors = db.execute(
        "SELECT id, full_name, specialty FROM users WHERE role = 'doctor'"
    ).fetchall()
    db.close()
    return render_template("book.html", doctors=doctors)


@app.route("/search")
def search():
    q = request.args.get("q")
    if q is None:
        return render_template("search.html", searched=False)

    db = get_db()
    like_pattern = "%" + q + "%"
    results = db.execute(
        "SELECT id, full_name, specialty FROM users WHERE role = 'doctor' "
        "AND (full_name LIKE ? OR specialty LIKE ?)",
        (like_pattern, like_pattern),
    ).fetchall()
    db.close()
    return render_template("search.html", searched=True, results=results, error=None)


@app.route("/doctor_patients")
def doctor_patients():
    if "user_id" not in session or session.get("role") != "doctor":
        return redirect("/login")

    db = get_db()
    rows = db.execute(
        "SELECT a.date, u.full_name AS patient_name, u.id AS patient_id "
        "FROM appointments a JOIN users u ON a.patient_id = u.id "
        "WHERE a.doctor_id = ? ORDER BY a.date",
        (session["user_id"],),
    ).fetchall()
    db.close()
    return render_template("doctor_patients.html", patients=rows)


@app.route("/patient/<int:patient_id>")
def patient_file(patient_id):
    if "user_id" not in session:
        return redirect("/login")

    role = session.get("role")
    user_id = session["user_id"]

    db = get_db()

    if role == "patient":
        if patient_id != user_id:
            db.close()
            return "Access denied", 403
    elif role == "doctor":
        owns = db.execute(
            "SELECT 1 FROM appointments WHERE doctor_id = ? AND patient_id = ?",
            (user_id, patient_id),
        ).fetchone()
        if not owns:
            db.close()
            return "Access denied", 403
    else:
        db.close()
        return "Access denied", 403

    row = db.execute(
        "SELECT u.full_name, m.diagnosis FROM users u "
        "LEFT JOIN medical_records m ON m.patient_id = u.id "
        "WHERE u.id = ? AND u.role = 'patient'",
        (patient_id,),
    ).fetchone()
    db.close()

    if row is None:
        return "Patient not found", 404
    return render_template(
        "patient_file.html",
        patient_id=patient_id,
        name=row["full_name"],
        diagnosis=row["diagnosis"],
    )


if __name__ == "__main__":
    app.run(port=5001, debug=True, ssl_context="adhoc")