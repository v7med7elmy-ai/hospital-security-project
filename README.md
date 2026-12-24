<div align="center">

<!-- Animated Wave Header -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:090979,50:0052D4,100:00D4FF&height=210&section=header&text=Hospital%20Security%20Portal&fontSize=44&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Cybersecurity%20Basics%20%7C%20Vulnerable%20vs.%20Hardened%20Web%20Application&descAlignY=60&descSize=16" width="100%"/>

<!-- Animated Typing Subtitle -->
<a href="https://github.com/v7med7elmy-ai/hospital-security-project">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=20&duration=3000&pause=1000&color=00D4FF&center=true&vCenter=true&width=750&lines=Securing+Healthcare+Data+Before+Production;Penetration+Testing%3A+sqlmap+%7C+Burp+Suite+%7C+OWASP+ZAP;Mitigating+SQL+Injection%2C+IDOR%2C+CSRF+%26+Brute-Force" alt="Typing SVG" />
</a>

<br/>

<!-- Tech Stack Badges -->
![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Framework-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![TLS](https://img.shields.io/badge/HTTPS-TLS_Secured-00C853?style=for-the-badge&logo=letsencrypt&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-00D4FF?style=for-the-badge)

![TLS](https://img.shields.io/badge/HTTPS-TLS_Secured-00C853?style=for-the-badge&logo=letsencrypt&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-00D4FF?style=for-the-badge)
![Supervised By](https://img.shields.io/badge/Supervised_By-Eng._Farah_Abou_El--Azm-090979?style=for-the-badge)

<br/><br/>
<br/><br/>

<!-- Quick Access Action Buttons -->
<a href="https://drive.google.com/file/d/1fTWVPe12c5QTCKYd-EbIrdZkQPo8ugSH/view?usp=sharing">
  <img src="https://img.shields.io/badge/Watch_Demo-SQL_Injection_(sqlmap)-D50000?style=for-the-badge&logo=googledrive&logoColor=white" alt="SQLi Demo"/>
</a>
<a href="https://drive.google.com/file/d/1s7HdpmHDDf1p5CZDyad9I9S-hcr_EqP-/view?usp=sharing">
  <img src="https://img.shields.io/badge/Watch_Demo-Burp_Suite_Attack-FF6633?style=for-the-badge&logo=googledrive&logoColor=white" alt="Burp Suite Demo"/>
</a>
<a href="https://drive.google.com/file/d/1rNgiFR5TQSH9QnF7yD25yBws3IgTz4x5/view?usp=sharing">
  <img src="https://img.shields.io/badge/Watch_Demo-Project_%26_ZAP_Walkthrough-00549E?style=for-the-badge&logo=googledrive&logoColor=white" alt="Brute-Force"/>
</a>
<a href="./scan-reports">
  <img src="https://img.shields.io/badge/View_Reports-OWASP_ZAP_(Before_%26_After)-00C853?style=for-the-badge&logo=owasp&logoColor=white" alt="ZAP Reports"/>
</a>

</div>

<!-- Animated Divider -->
<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%">

## Project Overview

This repository demonstrates a complete **Web Application Security Lifecycle** for a **Hospital Patient Appointments Portal**. Acting as a Security Manager preparing the platform to go live, the project contrasts an **intentionally vulnerable baseline** against a **hardened, production-ready version**—covering threat modeling, active exploitation, automated scanning, and server-side defense.

```mermaid
flowchart LR
    A[User / Attacker] -->|HTTP :5000| B(hospital-app-vulnerable)
    A -->|HTTPS :5001| C(secure_hospital_project)
    B -->|Raw SQL & No RBAC| D[(Plaintext DB)]
    C -->|Parameterized SQL, CSRF & RBAC| E[(Hashed DB - scrypt)]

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
| **Insecure Password Storage** | ![Vulnerable](https://img.shields.io/badge/VULNERABLE-FF1744?style=flat-square) | Passwords stored in **plaintext** in `hospital.db`. | ![Patched](https://img.shields.io/badge/PATCHED-00E676?style=flat-square) | Salted hashing via **Werkzeug (`scrypt`)** + password complexity policy. |
| **Brute-Force Attacks** | ![Vulnerable](https://img.shields.io/badge/VULNERABLE-FF1744?style=flat-square) | Unlimited login attempts allowed. | ![Patched](https://img.shields.io/badge/PATCHED-00E676?style=flat-square) | Account lockout after **5 failed attempts** (60-second cooldown). |
| **Missing CSRF Protection** | ![Vulnerable](https://img.shields.io/badge/VULNERABLE-FF1744?style=flat-square) | No anti-CSRF tokens on POST forms. | ![Patched](https://img.shields.io/badge/PATCHED-00E676?style=flat-square) | Anti-CSRF tokens (`csrf_token`) enforced on form submissions. |
| **Missing Security Headers** | ![Vulnerable](https://img.shields.io/badge/VULNERABLE-FF1744?style=flat-square) | No CSP, Clickjacking, or MIME-sniffing protection. | ![Patched](https://img.shields.io/badge/PATCHED-00E676?style=flat-square) | Enforced `Content-Security-Policy` (`frame-ancestors 'none'`), `X-Content-Type-Options`, and `Cache-Control: no-store`. |
| **Weak Session Secret** | ![Vulnerable](https://img.shields.io/badge/VULNERABLE-FF1744?style=flat-square) | Hardcoded weak key (`"123"`). | ![Patched](https://img.shields.io/badge/PATCHED-00E676?style=flat-square) | Cryptographically secure random key (`os.urandom(24).hex()`). |
| **Cleartext Traffic** | ![Vulnerable](https://img.shields.io/badge/VULNERABLE-FF1744?style=flat-square) | Unencrypted **HTTP** traffic. | ![Patched](https://img.shields.io/badge/PATCHED-00E676?style=flat-square) | Encrypted **HTTPS** using TLS (`ssl_context="adhoc"`). |

<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%">

## Practical Demos & Scan Reports

<div align="center">

![sqlmap](https://img.shields.io/badge/sqlmap-SQL_Injection-D50000?style=for-the-badge&logo=gnu-bash&logoColor=white)
![Burp Suite](https://img.shields.io/badge/Burp_Suite-Request_Interception-FF6633?style=for-the-badge&logo=burpsuite&logoColor=white)
![OWASP ZAP](https://img.shields.io/badge/OWASP_ZAP-Vulnerability_Scanning-00549E?style=for-the-badge&logo=owasp&logoColor=white)

</div>

<br/>

### Recorded Video Demonstrations

| Demo | Focus Area | Video Link |
| :--- | :--- | :---: |
| **SQL Injection (`sqlmap`)** | Automated SQLi exploitation on `/login` & `/search` vs. parameterized defense | [![Watch Video](https://img.shields.io/badge/Watch-Google_Drive-D50000?style=flat-square&logo=googledrive&logoColor=white)](https://drive.google.com/file/d/1fTWVPe12c5QTCKYd-EbIrdZkQPo8ugSH/view?usp=sharing) |
| **Burp Suite Exploitation** | HTTP request interception, tampering, and access control verification | [![Watch Video](https://img.shields.io/badge/Watch-Google_Drive-FF6633?style=flat-square&logo=googledrive&logoColor=white)](https://drive.google.com/file/d/1s7HdpmHDDf1p5CZDyad9I9S-hcr_EqP-/view?usp=sharing) |
| **Project & Scan Walkthrough** | Repository overview and OWASP ZAP Before/After scan results | [![Watch Video](https://img.shields.io/badge/Watch-Google_Drive-00549E?style=flat-square&logo=googledrive&logoColor=white)](https://drive.google.com/file/d/1rNgiFR5TQSH9QnF7yD25yBws3IgTz4x5/view?usp=sharing) |

### OWASP ZAP Scan Comparison (Before vs. After)

| Risk Level | Before Hardening (`Port 5000`) | After Hardening (`Port 5001`) | Notes |
| :--- | :---: | :---: | :--- |
| **High** | 1 (2 instances) | 1* (False Positive) | `*` Triggered by **Account Lockout** response change on `/login`; confirmed patched via parameterized queries & `sqlmap`. |
| **Medium** | 3 | 1 | Resolved Anti-CSRF, Missing CSP, and Anti-Clickjacking alerts. |
| **Low** | 2 | 1 | Resolved missing `X-Content-Type-Options` header. |

* Full HTML reports are available in [`scan-reports/`](./scan-reports) (`zap_before-vulnerable.html` & `zap_after-secure.html`).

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
├── secure_hospital_project/   # Hardened & patched version (HTTPS :5001)
│   ├── templates/             # HTML templates (with CSRF protection)
│   ├── app.py                 # Secured Flask application
│   ├── create_db.py           # Hashed (scrypt) database seeder
│   └── hospital.db            # Secured SQLite database
│
├── scan-reports/              # OWASP ZAP HTML Reports (Before & After)
│   ├── zap_before-vulnerable.html
│   └── zap_after-secure.html
│
└── Videos.txt                 # Direct Google Drive links to practical demos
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
cd secure_hospital_project
python create_db.py
python app.py
```
Open: `https://127.0.0.1:5001` *(Accept the self-signed certificate warning for local lab testing).*
</details>

<br/>
## Academic Supervision

* **Course:** Cybersecurity Basics
* **Supervised by:** Eng. Farah Abou El-Azm

> **Ethical Disclaimer:** This project is created strictly for educational...
> **Ethical Disclaimer:** This project is created strictly for educational and academic purposes in a controlled local lab environment. Do not deploy the vulnerable version on any public network.

<!-- Animated Wave Footer -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:00D4FF,50:0052D4,100:090979&height=100&section=footer" width="100%"/>
