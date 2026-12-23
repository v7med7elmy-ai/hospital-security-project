HOSPITAL APPOINTMENT PORTAL - SECURE VERSION

FILES
- app.py: Flask routes and security controls.
- templates/: HTML pages. Every POST form contains a CSRF token.
- requirements.txt: Python dependencies.
- hospital.db: create/use your existing secure SQLite database in this folder.

INSTALL
1. Create and activate a virtual environment.
2. Run: pip install -r requirements.txt
3. Put the SECURE hospital.db in the same folder as app.py. It must contain users,
   appointments and medical_records tables, and user passwords must be Werkzeug hashes.
4. Run: python app.py
5. Open: https://127.0.0.1:5001
6. The browser will warn about the locally generated self-signed certificate. This is
   expected for this local lab; accept the warning only on your own test machine.

IMPORTANT
- Do not put the vulnerable and secure databases in the same folder and do not point
  the secure app at the vulnerable database.
- Do not run a destructive database setup script against a database containing data.
- Public registration always creates Patient accounts. Doctor accounts should be
  created by an authorized administrator, not by changing a form field.
- Set a persistent random FLASK_SECRET_KEY environment variable before longer-term use.
  If it is not set, a random key is generated at startup and existing sessions expire
  after a restart.
- This is a cybersecurity course/lab application, not a production hospital system.
  Production deployment needs a proper trusted TLS certificate, hardened deployment,
  backups, monitoring, and a fuller account recovery/admin process.

SECURITY CONTROLS IN THIS VERSION
- Werkzeug password hashing and password policy (8-128 chars, at least one letter and digit).
- Parameterized SQL queries.
- Patient/doctor role checks and patient-file ownership/assignment checks.
- Persistent SQLite login lockout after five failed attempts for 60 seconds.
- HTTPS with a local adhoc self-signed certificate.
- Secure, HttpOnly and SameSite=Lax session-cookie settings.
- Flask-WTF CSRF tokens on every POST form, including login, registration, booking and logout.
- CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy,
  conditional HSTS over HTTPS, and no-store caching for responses.
- Input validation for usernames, search length, appointment date and notes length.

TESTING NOTES
- The lockout table is created automatically by app.py; it does not require dropping tables.
- Verify role restrictions by trying to open /doctor_patients as a patient and /book as a doctor.
- Verify IDOR by logging in as a patient and trying /patient/<another-patient-id>.
- Verify CSRF by removing the hidden csrf_token field from a POST form and submitting it;
  the server should return HTTP 400.
- Verify cookies in browser developer tools: Secure, HttpOnly and SameSite=Lax.
- Re-run ZAP against https://127.0.0.1:5001 after manual tests. A self-signed certificate
  can cause a browser/ZAP trust warning. Do not claim alerts are fixed until the new scan
  and manual verification confirm it.
