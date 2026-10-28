# IVT Institute LMS Project Documentation

This documentation serves as a comprehensive system guide for developers maintaining, extending, or modifying the Learning Management System (LMS) of Islamabad Vocational & Technical Institute.

---

## 1. System Executive Summary

The IVT Institute LMS is a lightweight, responsive web platform designed to streamline student admissions, course departments, assignments, quizzes, and official diploma certifications. The application is built on top of the **Flask** micro-framework, utilizing **SQLite** with **SQLAlchemy ORM** for local data persistence, and is styled using **Bootstrap 5** and a rich, modern dark-navy custom theme.

---

## 2. Core Technical Architecture

The platform follows a modular Python-Flask Blueprint/Route pattern:
- **Backend**: Flask 3.0.x (Python 3)
- **Database ORM**: Flask-SQLAlchemy (relational mapping and cascading delete constraints)
- **Session Management**: Flask-Login (secure cookie session tracking)
- **Styling**: Bootstrap 5 CSS with a Midnight Navy Custom UI Theme (`static/css/style.css`)
- **Security**: Werkzeug helper functions generate secure password hashes (scrypt/pbkdf2) for student users.

---

## 3. Database Schema & Models

Defined in `models.py`:
1. **User (Table: `users`)**: Stores credentials and account roles (`superadmin`, `student`). Linked to certificates, quiz attempts, and enrolled departments.
2. **RegistrationApplication (Table: `registration_applications`)**: Holds submitted online admission applications prior to administrator review. Includes `roll_number`, `payment_mode`, `installments_count`, and `status` fields.
3. **Course (Table: `courses`)**: Contains title, fee, registration_fee, outline, and duration.
4. **Department (Table: `departments`)**: Groups courses and learning materials.
5. **Certificate (Table: `certificates`)**: Contains issued credentials with unique verification codes.

---

## 4. Key Workflows & Custom Logic

### 4.1 Manual Credentials Assignment
Instead of automated account creation on application approval, clicking "Approve" redirects the SuperAdmin to `/admin/applications/<app_id>/approve` where they must manually enter a custom username (blank by default) and password. Once approved, the student `User` account is created, copies their `cnic`, sets `is_approved=True`, and has their password securely hashed.

### 4.2 Duration-Based Installment Limits
Installment plans are automatically restricted based on the course duration:
- **2-3 Months Courses**: Only 'Full' payment allowed (installments count is forced to 1).
- **6 Months Courses**: Maximum of 2 installments allowed.
- **12 Months (1 Year) Courses**: Maximum of 3 installments allowed.
This logic is implemented dynamically via JavaScript in `online_registration.html` and validated on the backend inside `routes/student.py`.

### 4.3 Universal Scroll Position Preservation
To prevent page jumps and viewport scrolling to the top during form submissions or page reloads:
- `templates/base.html` includes a scroll listener that saves the page's current scroll coordinate (`window.scrollY`) in `localStorage` on submit or before unload.
- On page load (`DOMContentLoaded`), it reads the saved value and instantly scrolls the page back to its exact position.

### 4.4 AJAX Unified Login Validation
The unified login page intercepts submit events using JavaScript Fetch. If the input is invalid, only that field is cleared, its border turns red, and a dynamic text error displays inline underneath it without page reloads or viewport scrolling.

---

## 5. Directory Layout & Files

```text
institute_lms/
 |--- app.py                     # Entrypoint & Configurations
 |--- models.py                  # Database Models & ORM Schema
 |--- routes/
 |     |--- auth.py              # Login/Logout & AJAX Handlers
 |     |--- admin.py             # SuperAdmin Dashboard & Approvals
 |     |--- student.py           # Student Dashboard & Registration
 |--- static/
 |     |--- css/style.css        # Core Modern Theme Styling
 |     |--- js/main.js           # Core Helper Scripts
 |--- templates/                 # Jinja2 Layout Files
```
