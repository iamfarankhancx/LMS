import os
import subprocess
import sys

# 1. Install fpdf2 if not available
try:
    import fpdf
except ImportError:
    print("Installing fpdf2 library for PDF generation...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "fpdf2"])
    import fpdf

from fpdf import FPDF

class LMSDocPDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            return  # Skip header on cover page
        self.set_text_color(9, 13, 22)  # Primary Navy
        self.set_font("helvetica", "B", 10)
        self.cell(0, 8, "IVT Institute LMS - Developer & Architecture Documentation", border="B", align="L")
        self.ln(12)

    def footer(self):
        self.set_y(-15)
        self.set_text_color(100, 100, 100)
        self.set_font("helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()} of {{nb}}", align="C")

    def page_title(self, label):
        self.set_text_color(13, 148, 136)  # Vibrant Teal
        self.set_font("helvetica", "B", 18)
        self.cell(0, 10, label, new_x="LMARGIN", new_y="NEXT", align="L")
        self.ln(4)

    def section_title(self, label):
        self.set_text_color(9, 13, 22)  # Primary Navy
        self.set_font("helvetica", "B", 14)
        self.cell(0, 10, label, new_x="LMARGIN", new_y="NEXT", align="L")
        self.ln(3)

    def subsection_title(self, label):
        self.set_text_color(14, 116, 144)  # Muted Blue
        self.set_font("helvetica", "B", 11)
        self.cell(0, 8, label, new_x="LMARGIN", new_y="NEXT", align="L")
        self.ln(2)

    def body_text(self, text):
        self.set_text_color(30, 41, 59)  # Slate Gray
        self.set_font("helvetica", "", 10)
        self.multi_cell(0, 6, text)
        self.ln(4)

    def code_text(self, text):
        self.set_fill_color(248, 250, 252)  # Light background
        self.set_text_color(225, 29, 72)    # Pinkish red for code
        self.set_font("courier", "", 9)
        self.multi_cell(0, 5, text, fill=True, border=1)
        self.ln(4)

def generate_pdf():
    pdf = LMSDocPDF()
    pdf.alias_nb_pages()
    
    # ------------------ COVER PAGE ------------------
    pdf.add_page()
    pdf.set_fill_color(9, 13, 22)  # Midnight Navy Background
    pdf.rect(0, 0, 210, 297, "F")
    
    pdf.ln(50)
    pdf.set_text_color(245, 158, 11)  # Warm Gold
    pdf.set_font("helvetica", "B", 26)
    pdf.cell(0, 15, "IVT INSTITUTE LMS", new_x="LMARGIN", new_y="NEXT", align="C")
    
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("helvetica", "B", 16)
    pdf.cell(0, 10, "Complete Developer & System Documentation", new_x="LMARGIN", new_y="NEXT", align="C")
    
    pdf.ln(10)
    pdf.set_draw_color(13, 148, 136)  # Teal accent bar
    pdf.set_line_width(1.5)
    pdf.line(40, pdf.get_y(), 170, pdf.get_y())
    
    pdf.ln(25)
    pdf.set_font("helvetica", "", 11)
    pdf.cell(0, 8, "Islamabad Vocational & Technical Institute (IVT)", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.cell(0, 8, "Platform: Python / Flask / SQLAlchemy / Bootstrap 5", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.cell(0, 8, "Database Engine: SQLite", new_x="LMARGIN", new_y="NEXT", align="C")
    
    pdf.ln(70)
    pdf.set_text_color(148, 163, 184)
    pdf.set_font("helvetica", "I", 9)
    pdf.cell(0, 5, "Generated for Future Developers & System Integrators", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.cell(0, 5, "Date: August 2026 | Version 2.0", new_x="LMARGIN", new_y="NEXT", align="C")

    # ------------------ PAGE 2: TABLE OF CONTENTS & SUMMARY ------------------
    pdf.add_page()
    pdf.page_title("1. System Executive Summary")
    pdf.body_text(
        "The IVT Institute Learning Management System (LMS) is a lightweight, responsive, and robust "
        "web platform designed specifically for managing student admissions, course departments, assignments, "
        "quizzes, and official diploma certifications. The application is built on top of the Flask micro-framework, "
        "utilizing SQLite as the primary database with SQLAlchemy ORM, and is styled using Bootstrap 5 alongside a "
        "rich, modern dark-midnight custom theme.\n\n"
        "This system replaces legacy automatic enrollment logic with a modern administrative control flow. It empowers "
        "super-administrators to review student applications, manually assign credentials (usernames/passwords), "
        "configure global fee structure surcharges, verify credentials, and track student status transparently."
    )
    
    pdf.section_title("2. Core Technical Architecture")
    pdf.body_text(
        "The platform follows a modular Python-Flask Blueprint/Route pattern. All layouts use Jinja2 templating, "
        "offering a unified structure through base.html. Frontend validations, dynamic fee calculations, and AJAX form intercepts "
        "are powered by vanilla JavaScript, ensuring zero dependencies on heavy JavaScript frameworks."
    )
    
    pdf.subsection_title("Key Architecture Specifications:")
    pdf.body_text(
        "- Framework: Flask 3.0.x (WSGI Web Server Gateway Interface)\n"
        "- Database ORM: Flask-SQLAlchemy (relational mapping and cascading delete constraints)\n"
        "- Session Management: Flask-Login (secure cookie session tracking)\n"
        "- Styling: Bootstrap 5 CSS with a Midnight Navy Custom UI Theme (static/css/style.css)\n"
        "- Icons: FontAwesome 6 icons integrated into headers and input fields\n"
        "- Security: Werkzeug helper functions generate password hashes (scrypt/pbkdf2) for student users."
    )

    # ------------------ PAGE 3: DATABASE MODELS ------------------
    pdf.add_page()
    pdf.page_title("3. Database Schema & Models")
    pdf.body_text(
        "The database is designed with SQLite for lightweight deployment and contains relationships and cascading "
        "delete behaviors. The schema is defined inside the models.py file."
    )
    
    pdf.subsection_title("3.1 User Model (Table: users)")
    pdf.body_text(
        "Stores credentials and account roles (superadmin, student). Linked to certificates, quiz attempts, and "
        "enrolled departments.\n"
        "- id (Integer, Primary Key)\n"
        "- username (String, Unique, Nullable for Admin, assigned for Students)\n"
        "- email (String, Unique, Nullable)\n"
        "- password_hash (String)\n"
        "- role (String: 'superadmin' or 'student')\n"
        "- full_name (String)\n"
        "- cnic (String, Nullable, links to Registration Application)"
    )

    pdf.subsection_title("3.2 RegistrationApplication Model (Table: registration_applications)")
    pdf.body_text(
        "Holds submitted online admission applications prior to administrator review.\n"
        "- id, full_name, father_name, dob, email, phone, cnic, address, qualification, job\n"
        "- roll_number (String, Unique, generated automatically on submission)\n"
        "- payment_mode ('Full' or 'Installment')\n"
        "- installments_count (Integer: 1, 2, or 3)\n"
        "- course_id (Integer, Foreign Key linking to courses)\n"
        "- status (String: 'pending', 'approved', or 'rejected')"
    )

    pdf.subsection_title("3.3 Course & Department Models")
    pdf.body_text(
        "Courses contain fields for title, fee, registration_fee, outline, and duration.\n"
        "- duration (String, defaults to '3 Months', used to dynamically configure installment limits)."
    )

    # ------------------ PAGE 4: DETAILED ROUTING & CONTROLLERS ------------------
    pdf.add_page()
    pdf.page_title("4. Detailed Routing & Controllers")
    pdf.body_text(
        "Routing logic is structured across three Blueprint controller files under routes/ directory."
    )
    
    pdf.subsection_title("4.1 Authentication Blueprint (routes/auth.py)")
    pdf.body_text(
        "Handles portal logins, logouts, and password resets. In order to provide a premium user experience:\n"
        "- Unified Login Handler: Intercepts POST requests. If request headers indicate an AJAX (Fetch) call, "
        "returns JSON containing {success: True} or {success: False, error_field: 'field_name', message: 'error_msg'}.\n"
        "- AJAX Login Page (templates/login.html): Intercepts forms and displays inline red borders and validation errors "
        "without triggering page reload or scroll-up jumps. Preserves correctly typed inputs."
    )

    pdf.subsection_title("4.2 Student Blueprint (routes/student.py)")
    pdf.body_text(
        "- Online Registration: Form where prospective students apply for admission, upload photos, and choose payment plans.\n"
        "- Course Duration Installment Rules: Automatically checks the duration of selected courses and enforces constraints:\n"
        "  * Short Courses (2-3 Months): Only 'Full' payment allowed, installments count is forced to 1.\n"
        "  * Semester Courses (6 Months): Max 2 installments allowed.\n"
        "  * Long Courses (1 Year / 12 Months): Max 3 installments allowed.\n"
        "- Dashboard: Displays student data, course status, active assignments, and certificate validation congrats boxes."
    )

    pdf.subsection_title("4.3 Admin Blueprint (routes/admin.py)")
    pdf.body_text(
        "- Manual Credentials Approval: Approved admissions are NOT automated. Clicking Approve redirects SuperAdmin to a "
        "manual credentials page (/admin/applications/<id>/approve) to assign custom usernames (blank by default) and passwords.\n"
        "- Global & Override configurations: Settings page for surcharge percentages, default fees, and course fee overrides."
    )

    # ------------------ PAGE 5: DEVELOPER CHEATSHEET & CUSTOM MECHANISMS ------------------
    pdf.add_page()
    pdf.page_title("5. Custom Developer Cheatsheet")
    pdf.body_text(
        "If you are a developer taking over this project, pay attention to the following design patterns:"
    )
    
    pdf.subsection_title("5.1 Scroll Position Preservation (Global UX Fix)")
    pdf.body_text(
        "To prevent pages from jumping to top (scroll-up) during admin updates, password errors, or page reloads, a "
        "scroll listener script is embedded globally in templates/base.html:\n"
        "- On submit or page exit (beforeunload), scroll location window.scrollY is stored in localStorage.\n"
        "- On page load (DOMContentLoaded), the saved position is retrieved and restored immediately, resulting in a seamless "
        "UX."
    )

    pdf.subsection_title("5.2 Contrast and Theme Visibility Rules")
    pdf.body_text(
        "The CSS theme (static/css/style.css) utilizes strict wildcard styles to manage color variables. Note:\n"
        "- Wildcard rules like .card .bg-light * force dark navy text color. To override these in solid color buttons, we use "
        "custom selectors (e.g. .card .bg-light .btn-navy) with !important color attributes.\n"
        "- Table headers like thead.table-dark are styled in CSS to force pure white text (#ffffff !important) to prevent theme "
        "contrast overrides."
    )

    pdf.subsection_title("5.3 Project Layout Directory:")
    pdf.code_text(
        "institute_lms/\n"
        " |--- app.py                     # Entrypoint & Configurations\n"
        " |--- models.py                  # Database Models & ORM Schema\n"
        " |--- routes/\n"
        " |     |--- auth.py              # Login/Logout & AJAX Handlers\n"
        " |     |--- admin.py             # SuperAdmin Dashboard & Approvals\n"
        " |     |--- student.py           # Student Dashboard & Registration\n"
        " |--- static/\n"
        " |     |--- css/style.css        # Core Modern Theme Styling\n"
        " |     |--- js/main.js           # Core Helper Scripts\n"
        " |--- templates/                 # Jinja2 Layout Files"
    )

    # Save PDF
    pdf_filename = "LMS_DOCUMENTATION.pdf"
    pdf.output(pdf_filename)
    print(f"LMS_DOCUMENTATION.pdf generated successfully in {os.getcwd()}!")

    # Generate Markdown version for reference
    md_content = """# IVT Institute LMS Project Documentation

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
"""

    with open("LMS_DOCUMENTATION.md", "w", encoding="utf-8") as f:
        f.write(md_content)
    print("LMS_DOCUMENTATION.md generated successfully!")

if __name__ == "__main__":
    generate_pdf()
