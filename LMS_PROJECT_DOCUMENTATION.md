# IVT Institute LMS: Complete Software System Documentation

---

## 1. Executive Summary & Project Introduction

The **IVT Institute Learning Management System (LMS)** is a web-based educational portal designed for the **Islamabad Vocational and Technical Institute (IVT)**. The platform enables digitalized vocational training management, allowing students to access syllabus course materials, submit assignments, attempt evaluations, and verify certificates online. 

Administrators and the SuperAdmin have unified global control to create departments, assign courses, upload files, generate custom quizzes (Multiple Choice and Written Short-Answer), and issue verified credentials to graduates.

### Key Objectives:
* **Interactive Portal:** Provide a central dashboard for registered students to view courses and grades.
* **Direct Enrollment:** Fast-track student access with an instant auto-approved registration flow.
* **Flexible Assessments:** Allow admins to generate MCQs or 10-question Short Answer evaluation forms.
* **Secure Document Distribution:** Allow admins to upload handouts and homework worksheets safely.
* **Roll Number Verification:** Offer a public lookup database for verifying issued credentials.

---

## 2. Technology Stack & Core Dependencies

The system is built using a modern, lightweight Python web stack optimized for rapid deployment and performance:

* **Core Framework:** Python with **Flask (v3.0.2)** (utilizing app factory architecture, blueprints, routing context, and session engines).
* **Database & ORM:** **SQLAlchemy (v3.1.1)** via Flask-SQLAlchemy, running on an **SQLite3** local serverless relational database engine.
* **User Authentication:** **Flask-Login (v0.6.3)** managing secure session cookies, user validation, and remember-me settings.
* **Security & Utility:** **Werkzeug (v3.0.1)** handling cryptographic password hashing (via SHA-256) and upload filename sanitization.
* **Design & Layout:** Custom vanilla **CSS3** layout stylesheet featuring dynamic fluid spacing, Bootstrap 5 UI widgets, and a media query mobile engine.
* **Interactivity:** Vanilla **JavaScript (ES6+)** running client-side functions (dynamic forms manipulation, AJAX stats loader, confirmation prompts).

---

## 3. Database Schema & ER Diagram

The SQLite database file `institute_lms.db` stores all information in structured tables. The relationship bindings are detailed in the Entity-Relationship (ER) model below.

```mermaid
erDiagram
    USER {
        int id PK
        string username UNIQUE
        string email UNIQUE
        string password_hash
        string full_name
        string role
        int department_id FK
    }
    DEPARTMENT {
        int id PK
        string name UNIQUE
        string code UNIQUE
        string icon
        string description
    }
    COURSE {
        int id PK
        string title
        string description
        int department_id FK
        int created_by_id FK
    }
    MATERIAL {
        int id PK
        string title
        string description
        string original_filename
        string stored_filename
        string file_type
        int course_id FK
        int department_id FK
        int uploaded_by_id FK
    }
    QUIZ {
        int id PK
        string title
        string description
        int time_limit_mins
        int course_id FK
        int department_id FK
        int created_by_id FK
    }
    QUESTION {
        int id PK
        int quiz_id FK
        string question_text
        string option_a
        string option_b
        string option_c
        string option_d
        string correct_option
        int marks
    }
    QUIZ_RESULT {
        int id PK
        int quiz_id FK
        int student_id FK
        int score
        int total_questions
        datetime attempted_at
    }
    ASSIGNMENT {
        int id PK
        string title
        string description
        datetime due_date
        int course_id FK
        int department_id FK
        int created_by_id FK
    }
    SUBMISSION {
        int id PK
        int assignment_id FK
        int student_id FK
        string file_path
        datetime submitted_at
    }
    REGISTRATION_APPLICATION {
        int id PK
        string full_name
        string email
        string phone
        string cnic
        int department_id FK
        int course_id FK
        string preferred_shift
        string address
        string qualification
        string status
        datetime created_at
    }
    CERTIFICATE_VERIFICATION {
        int id PK
        string roll_number UNIQUE
        string certificate_code UNIQUE
        string student_name
        string course_name
        string department_name
        string duration
        string grade
        string status
        datetime issue_date
    }

    DEPARTMENT ||--o{ USER : "has enrolled"
    DEPARTMENT ||--o{ COURSE : "contains"
    COURSE ||--o{ MATERIAL : "contains"
    COURSE ||--o{ QUIZ : "contains"
    QUIZ ||--o{ QUESTION : "contains"
    QUIZ ||--o{ QUIZ_RESULT : "records"
    USER ||--o{ QUIZ_RESULT : "attempts"
    COURSE ||--o{ ASSIGNMENT : "assigned under"
    ASSIGNMENT ||--o{ SUBMISSION : "has"
    USER ||--o{ SUBMISSION : "submits"
    DEPARTMENT ||--o{ REGISTRATION_APPLICATION : "targets"
```

---

## 4. Key Workflows & System Workings

### A. Auto-Approved Admission & Dashboard Access

This flow allows students to register, select a department, and immediately unlock materials and evaluations without manual admin validation.

```mermaid
sequenceDiagram
    actor Student
    participant Auth as Authentication Page
    participant Form as Online Registration Form
    participant DB as SQLite Database
    participant Dash as Student Dashboard

    Student->>Auth: 1. Sign up on `/register` (Unassigned Dept)
    Auth->>DB: Save User credentials
    Student->>Auth: 2. Log in to Portal
    Auth-->>Student: Redirect to Dashboard (Locked State)
    Student->>Form: 3. Fill details on `/online-registration`
    Form->>DB: Save application (Status: 'approved')
    Form->>DB: Update User 'department_id'
    DB-->>Form: Commits data transaction
    Form-->>Student: 4. Redirect to `/dashboard`
    Note over Student,Dash: Shows Congratulations Popup Modal
    Note over Student,Dash: All course lectures, quizzes, and assignments are now unlocked
```

### B. Dynamic Quiz Creation & Formatting

Admins can select Multiple Choice Questions (MCQ) or Written Short-Answer formats.

```mermaid
flowchart TD
    A[Admin opens /admin/quiz/create] --> B{Select Quiz Format}
    B -->|Multiple Choice| C[Generate 1 MCQ Question card default]
    B -->|Short Answer| D[Generate 10 default Short Answer Question cards]
    C --> E[Admin fills: Question, Options A-D, Selects correct option key]
    D --> F[Admin fills: Question, Correct answer text option_a]
    E --> G[Click + Add Question: Generates a new MCQ Card]
    F --> H[Click + Add Question: Generates a new Short Answer Card]
    G --> I[Click Save & Publish]
    H --> I
    I --> J[Save Quiz & Questions to DB]
```

### C. Student Grading Engine

* **MCQ Grading:** Compares student's selected key against `correct_option` ('A', 'B', 'C', or 'D').
* **Short Answer Grading:** Compares student's typed text case-insensitively (`user_ans.lower() == q.option_a.lower().strip()`) against the correct answer stored in `option_a`.

---

## 5. Directory Mapping & File-by-File Breakdown

The application folder structure is organized cleanly to separate data, logic, static assets, and templates:

```text
institute_lms/
│
├── app.py                       # Application Entry Point & DB Seeder
├── config.py                    # Application Global Configurations
├── models.py                    # SQLAlchemy Database Schema Models
├── requirements.txt             # Python Library Dependencies
│
├── routes/                      # Business Logic Route Controllers
│   ├── __init__.py              # Blueprint Registrations
│   ├── auth.py                  # Login/Signup Controller
│   ├── student.py               # Student Views, Quiz Player & Submissions
│   ├── admin.py                 # Admin dashboard, Quiz & Assignment Manager
│   └── api.py                   # REST APIs (system stats counting)
│
├── static/                      # Web Assets & File Uploads
│   ├── css/
│   │   └── style.css            # Stylesheet & Media Responsive queries
│   ├── js/
│   │   └── main.js              # Quiz dynamic generator logic
│   └── uploads/                 # Storage for student assignments & PDFs
│
└── templates/                   # HTML Layout Templates
    ├── base.html                # Master layout wrapper
    ├── index.html               # Main landing page
    ├── ... (and other student pages)
    └── admin/                   # Subfolder for admin pages
        ├── dashboard.html       # Master administration panel
        └── ... (and other admin generator forms)
```

---

## 6. Security Implementation

The system implements security best practices to protect institutional data:

1. **Password Security:** Student and admin passwords are encrypted and hashed before being stored in the database.
2. **Access Control Decorators:** Custom permission wrappers (`@admin_required`) prevent non-admin users from accessing or modifying portal data.
3. **Safe File Uploads:** Uploaded filenames are sanitized (`secure_filename`) and prefixed with unique UUID keys to prevent directory traversal attacks.
4. **Access Boundaries:** Enforced department filters ensure that students can only view or download materials for the department in which they are enrolled.

---

## 7. Operations Manual & Step-by-Step Guide

### A. For SuperAdmin:
1. Log in on `/login` using username `superadmin` and password `admin123`.
2. Access the **Admin Panel** via the top navigation bar.
3. Use the management buttons to **Add Department**, **Add Course**, **Assign Assignment**, **Create Quiz**, or **Upload Materials**.
4. Access the **Certificates** panel to issue verification codes.

### B. For Department Admins:
1. Log in with department credentials (e.g., username `comp_admin` / password `admin123`).
2. The dashboard will display all academic data across the LMS.
3. Select any course to **Add Quiz** or **Add Assignment**.

### C. For Students:
1. Sign up on `/register` by creating a student username.
2. Log in and select the **Apply for Online Admission** button.
3. Select your department and submit the form. The portal will unlock instantly.
4. Click on your course card to access files, attempt quizzes, and submit assignments.
