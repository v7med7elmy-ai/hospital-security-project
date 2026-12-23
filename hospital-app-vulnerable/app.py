import os
import sqlite3
from flask import Flask, render_template, request, redirect, session

app = Flask(__name__)
app.secret_key = "123"

DB_PATH = os.path.join(os.path.dirname(__file__), "hospital.db")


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

        db = get_db()
        exists = db.execute(
            "SELECT id FROM users WHERE username = ?", (username,)
        ).fetchone()
        if exists:
            db.close()
            return render_template("register.html", error="Username already taken")

        db.execute(
            "INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
            (username, password, role, username),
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

        db = get_db()
        query = (
            "SELECT * FROM users WHERE username = '" + username
            + "' AND password = '" + password + "'"
        )
        user = db.execute(query).fetchone()
        db.close()

        if user:
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            if user["role"] == "doctor":
                return redirect("/doctor_patients")
            return redirect("/my_appointments")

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
    query = (
        "SELECT id, full_name, specialty FROM users WHERE role = 'doctor' "
        "AND (full_name LIKE '%" + q + "%' OR specialty LIKE '%" + q + "%')"
    )
    try:
        results = db.execute(query).fetchall()
        error = None
    except sqlite3.Error as e:
        results = []
        error = "Database error: " + str(e)
    db.close()
    return render_template("search.html", searched=True, results=results, error=error)


@app.route("/doctor_patients")
def doctor_patients():
    if "user_id" not in session:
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

    db = get_db()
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
    app.run(port=5000, debug=True)