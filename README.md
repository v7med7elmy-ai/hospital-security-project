<div align="center">

<!-- Animated Wave Header -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:090979,50:0052D4,100:00D4FF&height=210&section=header&text=Hospital%20Security%20Portal&fontSize=44&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Cybersecurity%20Basics%20%7C%20Vulnerable%20vs.%20Hardened%20Web%20Application&descAlignY=60&descSize=16" width="100%"/>

<!-- Animated Typing Subtitle -->
<a href="https://github.com/v7med7elmy-ai/hospital-security-project">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=20&duration=3000&pause=1000&color=00D4FF&center=true&vCenter=true&width=750&lines=Securing+Healthcare+Data+Before+Production;Penetration+Testing%3A+sqlmap+%7C+Burp+Suite+%7C+OWASP+ZAP;Mitigating+SQL+Injection%2C+IDOR+%26+Brute-Force+Attacks" alt="Typing SVG" />
</a>

<br/>

<!-- Tech Stack Badges -->
![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Framework-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![TLS](https://img.shields.io/badge/HTTPS-TLS_Secured-00C853?style=for-the-badge&logo=letsencrypt&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-00D4FF?style=for-the-badge)

</div>

<!-- Animated Divider -->
<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%">

## Project Overview

This repository demonstrates a complete **Web Application Security Lifecycle** for a **Hospital Patient Appointments Portal**. Acting as a Security Manager preparing the platform to go live, the project contrasts an **intentionally vulnerable baseline** against a **hardened, production-ready version**—covering threat modeling, active exploitation, and server-side defense.

```mermaid
flowchart LR
    A[User / Attacker] -->|HTTP :5000| B(Vulnerable App)
    A -->|HTTPS :5001| C(Secured App)
    B -->|Raw SQL & No RBAC| D[(Plaintext DB)]
    C -->|Parameterized SQL & RBAC| E[(Hashed DB - scrypt)]

    style B fill:#ff4b4b,stroke:#990000,stroke-width:2px,color:#fff
    style C fill:#00c853,stroke:#00600f,stroke-width:2px,color:#fff
    style D fill:#ff8a80,stroke:#990000,color:#000
    style E fill:#69f0ae,stroke:#00600f,color:#000
```

### Role-Based Access Control (RBAC)
* **Patient Role:** Registration, login, doctor search, appointment booking, and viewing personal appointments.
* **Doctor Role:** Login, viewing assigned patients, and accessing authorized patient medical records.

<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%">

## Attack Surface vs. Security Mitigations

| Vulnerability | Status (Before) | Vulnerable App (`Port 5000`) | Status (After) | Secured App (`Port 5001`) |
| :--- | :---: | :--- | :---: | :--- |
| **SQL Injection (SQLi)** | ![Vulnerable](https://img.shields.io/badge/VULNERABLE-FF1744?style=flat-square) | Raw string concatenation in `/login` and `/search`. | ![Patched](https://img.shields.io/badge/PATCHED-00E676?style=flat-square) | Parameterized queries (`?` placeholders) across all SQLite queries. |
| **Broken Access Control (IDOR)** | ![Vulnerable](https://img.shields.io/badge/VULNERABLE-FF1744?style=flat-square) | Any logged-in user can access `/patient/<id>`. | ![Patched](https://img.shields.io/badge/PATCHED-00E676?style=flat-square) | Server-side role checks & ownership validation (`403 Access Denied`). |
| **Insecure Password Storage** | ![Vulnerable](https://img.shields.io/badge/VULNERABLE-FF1744?style=flat-square) | Passwords stored in **plaintext** in `hospital.db`. | ![Patched](https://img.shields.io/badge/PATCHED-00E676?style=flat-square) | Salted hashing via **Werkzeug (`scrypt`)** + password policy. |
| **Brute-Force Attacks** | ![Vulnerable](https://img.shields.io/badge/VULNERABLE-FF1744?style=flat-square) | Unlimited login attempts allowed. | ![Patched](https://img.shields.io/badge/PATCHED-00E676?style=flat-square) | Account lockout after **5 failed attempts** (60-second cooldown). |
| **Weak Session Secret** | ![Vulnerable](https://img.shields.io/badge/VULNERABLE-FF1744?style=flat-square) | Hardcoded weak key (`"123"`). | ![Patched](https://img.shields.io/badge/PATCHED-00E676?style=flat-square) | Cryptographically secure random key (`os.urandom(24).hex()`). |
| **Cleartext Traffic** | ![Vulnerable](https://img.shields.io/badge/VULNERABLE-FF1744?style=flat-square) | Unencrypted **HTTP** traffic. | ![Patched](https://img.shields.io/badge/PATCHED-00E676?style=flat-square) | Encrypted **HTTPS** using TLS (`ssl_context="adhoc"`). |

<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%">

## Penetration Testing Arsenal

<div align="center">

![sqlmap](https://img.shields.io/badge/sqlmap-SQL_Injection-D50000?style=for-the-badge&logo=gnu-bash&logoColor=white)
![Burp Suite](https://img.shields.io/badge/Burp_Suite-Request_Interception-FF6633?style=for-the-badge&logo=burpsuite&logoColor=white)
![OWASP ZAP](https://img.shields.io/badge/OWASP_ZAP-Vulnerability_Scanning-00549E?style=for-the-badge&logo=owasp&logoColor=white)

</div>

<br/>

* **sqlmap:** Automated SQL Injection detection and database extraction against `/search` and `/login`.
* **Burp Suite:** HTTP request interception, parameter manipulation, and IDOR exploitation.
* **OWASP ZAP:** Automated active & passive vulnerability scanning (**Before & After** hardening).

<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%">

## Repository Architecture

```text
hospital-security-project/
├── hospital-app-vulnerable/   # Unsecured baseline for Pentesting (HTTP :5000)
│   ├── templates/             # HTML templates
│   ├── app.py                 # Vulnerable Flask application
│   ├── create_db.py           # Plaintext database seeder
│   └── hospital.db            # SQLite database
│
└── hospital-app-secure/       # Hardened & patched version (HTTPS :5001)
    ├── templates/             # HTML templates
    ├── app.py                 # Secured Flask application
    ├── create_db.py           # Hashed (scrypt) database seeder
    └── hospital.db            # Secured SQLite database
```

## Quick Start Guide

<details>
<summary><b>Step 1: Install Prerequisites</b></summary>
<br/>

```bash
pip install flask cryptography
```
</details>

<details>
<summary><b>Step 2: Run the Vulnerable Version (HTTP - Port 5000)</b></summary>
<br/>

```bash
cd hospital-app-vulnerable
python create_db.py
python app.py
```
Open: `http://127.0.0.1:5000`
</details>

<details>
<summary><b>Step 3: Run the Secured Version (HTTPS - Port 5001)</b></summary>
<br/>

```bash
cd hospital-app-secure
python create_db.py
python app.py
```
Open: `https://127.0.0.1:5001` *(Accept the self-signed certificate warning for local lab testing).*
</details>

<br/>

> **Ethical Disclaimer:** This project is created strictly for educational and academic purposes in a controlled local lab environment. Do not deploy the vulnerable version on any public network.

<!-- Animated Wave Footer -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:00D4FF,50:0052D4,100:090979&height=100&section=footer" width="100%"/>
