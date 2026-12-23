import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), "hospital.db")
conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS users")
cur.execute("DROP TABLE IF EXISTS appointments")
cur.execute("DROP TABLE IF EXISTS medical_records")

cur.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT,
    role TEXT,
    full_name TEXT,
    specialty TEXT
)
""")

cur.execute("""
CREATE TABLE appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    doctor_id INTEGER,
    date TEXT,
    notes TEXT
)
""")

cur.execute("""
CREATE TABLE medical_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    diagnosis TEXT
)
""")

users = [
    ("mohamed", "1234", "patient", "Mohamed Ali", None),
    ("nour", "1234", "patient", "Nour Hassan", None),
    ("dr_ahmed", "doctor123", "doctor", "Dr. Ahmed", "Cardiology"),
    ("dr_sara", "doctor123", "doctor", "Dr. Sara", "Dermatology"),
]
cur.executemany(
    "INSERT INTO users (username, password, role, full_name, specialty) VALUES (?, ?, ?, ?, ?)",
    users,
)

appointments = [
    (1, 3, "2026-12-20", "Check-up"),
    (2, 4, "2026-12-25", "Follow-up"),
]
cur.executemany(
    "INSERT INTO appointments (patient_id, doctor_id, date, notes) VALUES (?, ?, ?, ?)",
    appointments,
)

records = [
    (1, "Mild hypertension"),
    (2, "Seasonal allergy"),
]
cur.executemany(
    "INSERT INTO medical_records (patient_id, diagnosis) VALUES (?, ?)",
    records,
)

conn.commit()

print("Users in the database:")
for row in cur.execute("SELECT id, username, password, role FROM users"):
    print(row)

print("Appointments in the database:")
for row in cur.execute("SELECT id, patient_id, doctor_id, date, notes FROM appointments"):
    print(row)

print("Medical records in the database:")
for row in cur.execute("SELECT id, patient_id, diagnosis FROM medical_records"):
    print(row)

conn.close()