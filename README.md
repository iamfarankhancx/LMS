# 🎓 Learning Management System (LMS) - Complete Setup & Run Guide

Welcome to the **Institute / University Learning Management System (LMS)**. This guide provides clear, step-by-step instructions to set up, configure, and run the project on any computer (Windows, macOS, or Linux).

---

## 📌 Project Overview
- **Backend Framework**: Python 3 (Flask 3.0.x)
- **Database**: SQLite with SQLAlchemy ORM (`institute_lms.db`)
- **Authentication**: Flask-Login session management with secure password hashing
- **Frontend / UI**: Bootstrap 5, FontAwesome 6, and custom Midnight Navy responsive design
- **Deployment Ready**: Includes WSGI setup for cPanel/Passenger and Gunicorn for Linux servers

---

## 💻 System Prerequisites
Make sure you have the following installed on your system:
1. **Python 3.9 or higher** (Python 3.10 / 3.11 / 3.12 recommended)
   - Verify by running:
     ```bash
     python --version
     # or on Mac/Linux:
     python3 --version
     ```
2. **pip** (Python package manager, bundled with Python)
   - Verify by running:
     ```bash
     pip --version
     ```

---

## 🚀 Step-by-Step Setup Guide

### 1️⃣ Extract and Open the Project
Extract the zip file to your preferred folder and open a terminal (PowerShell, Command Prompt, or Bash) inside the project folder:
```bash
cd institute_lms
```

---

### 2️⃣ Create a Virtual Environment (Recommended)
Creating an isolated virtual environment keeps your project dependencies clean and conflicts-free.

- **On Windows (PowerShell or Command Prompt):**
  ```powershell
  python -m venv venv
  ```

- **On macOS / Linux:**
  ```bash
  python3 -m venv venv
  ```

---

### 3️⃣ Activate the Virtual Environment

- **On Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
  *(Note: If PowerShell shows a script execution policy error, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` once)*

- **On Windows (Command Prompt `cmd`):**
  ```cmd
  venv\Scripts\activate.bat
  ```

- **On macOS / Linux (Terminal):**
  ```bash
  source venv/bin/activate
  ```

*(When activated, you will see `(venv)` at the beginning of your terminal prompt line.)*

---

### 4️⃣ Install Project Dependencies
Run the following command to install all required libraries:
```bash
pip install -r requirements.txt
```

---

### 5️⃣ Database Initialization
The application comes pre-configured with SQLite. 
- The project already contains the database file (`institute_lms.db`) with pre-seeded departments, courses, and admin accounts.
- If the database file is removed or missing, `app.py` will **automatically recreate and re-seed** all tables and default administrators on the first run.

*(Optional)* To manually inspect or verify the database contents anytime:
```bash
python inspect_db.py
```

---

### 6️⃣ Run the LMS Application
Start the Flask development server:
```bash
python app.py
```

You should see output similar to:
```text
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
 * Running on http://localhost:5000
Press CTRL+C to quit
```

Open your browser and navigate to:
👉 **[http://localhost:5000](http://localhost:5000)** or **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

## 🔐 Default Access Credentials

The application comes pre-loaded with initial administrator accounts:

### 👑 1. Super Administrator (Full System Control)
- **Role**: Superadmin
- **URL**: [http://localhost:5000/auth/login](http://localhost:5000/auth/login)
- **Username**: `superadmin`
- **Password**: `admin123`
- **CNIC**: `37405-1111111-1`
- **Capabilities**: Approve student admissions, manage departments, set system-wide fee structures, create courses, issue certificates.

### 🏢 2. Department Administrators (Faculty / Dept Heads)
Each department has a designated head account (Password for all is `admin123`):
| Department | Username | Password | Email |
| :--- | :--- | :--- | :--- |
| **IT & Programming** | `it_admin` | `admin123` | itadmin@ivtinstitute.com |
| **Computer & DIT** | `comp_admin` | `admin123` | compadmin@ivtinstitute.com |
| **Digital Marketing** | `digi_admin` | `admin123` | digiadmin@ivtinstitute.com |
| **Beautician Dept** | `beauty_admin` | `admin123` | beautyadmin@ivtinstitute.com |
| **Culinary Arts** | `cooking_admin` | `admin123` | cookingadmin@ivtinstitute.com |

### 👨‍🎓 3. Student Registration & Login
1. Go to **Online Registration** (`/register` or click "Enroll Now" on the homepage).
2. Submit personal information, select a department/course, choose payment method & installments, and upload receipt/photo.
3. Log in as `superadmin`, review the application under **Pending Applications**, and click **Approve Application**.
4. The student can now log in using their approved username and password.

### 📜 4. Public Certificate Verification
- Anyone can verify issued credentials at:
  👉 **[http://localhost:5000/verify](http://localhost:5000/verify)**
- Sample verification codes to test:
  - `CERT-IVT-IT-9821` (Muhammad Ali)
  - `CERT-IVT-COOK-4310` (Sara Khan)
  - `CERT-IVT-BEAUTY-7712` (Ayesha Tariq)

---

## 📁 Key Project Directory Structure

```text
institute_lms/
├── app.py                      # Main application entry point & factory
├── config.py                   # App configurations (secret keys, upload limits)
├── models.py                   # SQLAlchemy database models & relationships
├── requirements.txt           # Python dependency requirements list
├── RUN_GUIDE.md                # Dedicated setup guide
├── README.md                   # Project overview & quick start
├── inspect_db.py              # Command-line utility to inspect database records
├── passenger_wsgi.py          # WSGI configuration for cPanel deployment
├── routes/                     # Blueprint controllers
│   ├── admin.py               # SuperAdmin & Dept Admin workflows
│   ├── auth.py                # Authentication, sessions, & AJAX login
│   ├── student.py             # Student portal, quizzes, & admissions
│   └── api.py                 # REST APIs for lookups and validation
├── static/                     # Static media & assets
│   ├── css/style.css          # Midnight Navy custom theme
│   ├── js/main.js             # Client-side validation & utilities
│   ├── uploads/               # Student photo & payment uploads
│   ├── logo.png               # Brand logo
│   └── login_bg.png           # Authentication page banner
└── templates/                  # Jinja2 HTML templates
    ├── base.html              # Base layout with navigation and scripts
    ├── admin/                 # Admin dashboards, forms, and approvals
    ├── auth/                  # Unified login & auth pages
    └── student/               # Student portals, registration, & quizzes
```

---

## ❓ Frequently Asked Questions (FAQ)

### Q: Port 5000 is already in use. How do I change the port?
**Answer**: Open `app.py`, scroll to the bottom line:
```python
app.run(host='0.0.0.0', port=5000, debug=True)
```
Change `port=5000` to another port, for example `port=8000` or `port=5050`.

### Q: How do I deploy this on a Linux production server?
**Answer**: You can run it with Gunicorn:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
```

### Q: How do I reset or start with a fresh database?
**Answer**: Simply delete or rename `institute_lms.db`. When you restart the app with `python app.py`, a clean database will be automatically created and seeded.

---

🎉 **Your LMS is ready! Enjoy exploring and extending the platform.**
