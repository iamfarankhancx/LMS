import os
import re
import secrets
import time
import uuid
from datetime import datetime

from flask import render_template, redirect, url_for, flash, request, send_from_directory, current_app, session, jsonify
from flask_login import login_required, current_user

from models import (db, User, Department, Course, Material, Quiz, QuizResult, Assignment, Submission,
                    RegistrationApplication, CertificateVerification, FeeConfiguration, HarassmentComplaint,
                    ContactMessage)
from routes import student_bp
from routes.helpers import digits, has_department_access, is_blocked, is_staff, phone_digits, record_failure, save_image
from routes.quiz_logic import grade_quiz, save_result


# Define route handler for main landing page at URL endpoint '/'
@student_bp.route('/')
def index():
    # Fetch all university departments from database for department cards showcase
    departments = Department.query.all()
    courses = Course.query.all()
    # Render index.html landing page template with departments list
    return render_template('index.html', departments=departments, courses=courses)


# Route for dedicated About LMS Information & Leadership Page (Separate sections supported)
@student_bp.route('/about', methods=['GET', 'POST'])
@student_bp.route('/about/<section>', methods=['GET', 'POST'])
def about(section='overview'):
    valid_sections = ['overview', 'vc-message', 'organization', 'policies', 'anti-harassment', 'affiliated-colleges', 'affiliated-madaris', 'official-portals', 'services']
    active_section = request.args.get('section', section).lower().strip()
    if active_section == 'services':
        active_section = 'official-portals'
    if active_section not in valid_sections:
        active_section = 'overview'
    
    madaris_tab = request.args.get('tab', 'about').lower().strip()
    departments = Department.query.all()
    
    submitted_code = None
    if request.method == 'POST' and (active_section == 'anti-harassment' or request.form.get('action') == 'submit_harassment'):
        is_anon = True if request.form.get('is_anonymous') else False
        comp_name = "Anonymous Student" if is_anon else request.form.get('complainant_name', '').strip()
        comp_email = "Confidential (Not Provided)" if is_anon and not request.form.get('complainant_email') else request.form.get('complainant_email', '').strip()
        comp_phone = request.form.get('complainant_phone', '').strip()
        student_id = request.form.get('student_id', '').strip()
        dept_name = request.form.get('department', '').strip()
        campus_val = request.form.get('campus', 'Islamabad Campus').strip()
        focal_person = request.form.get('focal_person_recipient', 'Dr. Marium Sultana (Focal Person)').strip()
        incident_date = request.form.get('incident_date', '').strip()
        incident_loc = request.form.get('incident_location', '').strip()
        cat_val = request.form.get('complaint_category', 'Harassment Incident').strip()
        alleged = request.form.get('alleged_person', '').strip()
        desc = request.form.get('description', '').strip()
        
        if not desc:
            flash("Please provide incident details in the report description.", "danger")
        else:
            tracking_code = f"FUUAST-AHC-{datetime.utcnow().strftime('%y%m%d')}-{secrets.randbelow(900000) + 100000}"
            complaint = HarassmentComplaint(
                tracking_code=tracking_code,
                is_anonymous=is_anon,
                complainant_name=comp_name,
                complainant_email=comp_email,
                complainant_phone=comp_phone,
                student_id=student_id,
                department=dept_name,
                campus=campus_val,
                focal_person_recipient=focal_person,
                incident_date=incident_date,
                incident_location=incident_loc,
                complaint_category=cat_val,
                alleged_person=alleged,
                description=desc
            )
            db.session.add(complaint)
            db.session.commit()
            submitted_code = tracking_code
            flash(f"Your report was saved and can be read only by the portal super administrator. Your Tracking Code is: {tracking_code}. Please also contact the committee directly at the address shown on this page.", "success")
            active_section = 'anti-harassment'

    return render_template('about.html', departments=departments, active_section=active_section, madaris_tab=madaris_tab, submitted_code=submitted_code)


# Route for University Admissions Information Page (Morning, Evening, Fee, Foreign, etc.)
@student_bp.route('/admissions')
@student_bp.route('/admissions/<section>')
def admissions(section='overview'):
    valid_sections = ['overview', 'morning', 'evening', 'postgraduate', 'fee-structure', 'private', 'foreign-students']
    active_section = request.args.get('section', section).lower().strip()
    if active_section not in valid_sections:
        active_section = 'overview'
    departments = Department.query.all()
    courses = Course.query.all()
    fee_config = FeeConfiguration.query.first()
    return render_template('admissions.html', departments=departments, courses=courses, active_section=active_section, fee_config=fee_config)


# Route for University Research & Publications Portal (MSRC, Publications, Journals, Karoonjhar)
@student_bp.route('/research')
@student_bp.route('/research/<section>')
def research(section='overview'):
    valid_sections = ['overview', 'msrc', 'mini-projects', 'funding', 'science-publications', 'arts-publications', 'journals', 'karoonjhar', 'biology-journal']
    active_section = request.args.get('section', section).lower().strip()
    if active_section not in valid_sections:
        active_section = 'overview'
    departments = Department.query.all()
    return render_template('research.html', departments=departments, active_section=active_section)


# Route for University Administration Directorate
@student_bp.route('/administration')
@student_bp.route('/administration/<section>')
def administration(section='overview'):
    valid_sections = ['overview', 'registrar', 'treasurer', 'it-dept', 'oric', 'qec', 'examination', 'pnd', 'medical-audit']
    active_section = request.args.get('section', section).lower().strip()
    if active_section not in valid_sections:
        active_section = 'overview'
    return render_template('administration.html', active_section=active_section)


# Route for Student Affairs, Welfare & Scholarships
@student_bp.route('/students')
@student_bp.route('/students/<section>')
@student_bp.route('/student-affairs')
@student_bp.route('/student-affairs/<section>')
@student_bp.route('/students-portal')
@student_bp.route('/students-portal/<section>')
def students_portal(section='overview'):
    valid_sections = ['overview', 'scholarships', 'hec-need-based', 'ehsaas', 'rules', 'alumni', 'dlsei']
    active_section = request.args.get('section', section).lower().strip()
    if active_section not in valid_sections:
        active_section = 'overview'
    return render_template('students_portal.html', active_section=active_section)


# Route for Official Campus Portal & University Directory Hub
@student_bp.route('/campus-hub')
@student_bp.route('/university-portal')
@student_bp.route('/portal-hub')
def campus_hub():
    departments = Department.query.all()
    courses = Course.query.all()
    return render_template('campus_hub.html', departments=departments, courses=courses)


# Route for Contact Page
@student_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()[:120]
        email = request.form.get('email', '').strip()[:120]
        message = request.form.get('message', '').strip()[:5000]
        if not full_name or '@' not in email or not message:
            flash('Please fill in your name, a valid email address and your message.', 'danger')
        elif is_blocked('contact'):
            flash('Too many messages from this computer. Please try again later.', 'danger')
        else:
            record_failure('contact')
            db.session.add(ContactMessage(full_name=full_name, email=email, message=message))
            db.session.commit()
            flash(f'Thank you, {full_name}! Your message has been received. Our team will contact you shortly.',
                  'success')
        return redirect(url_for('student.contact'))
    return render_template('contact.html')


# Route for Our Courses Catalog Page / Academic Faculties
@student_bp.route('/our-courses')
@student_bp.route('/academics')
@student_bp.route('/academic-faculties')
def our_courses():
    departments = Department.query.all()
    selected_dept_id = request.args.get('dept_id', type=int)
    selected_faculty = request.args.get('faculty', '').lower().strip()
    
    # Faculty code mappings matching official FUUAST academic structure
    faculty_map = {
        'computing': ['CS_SE'],
        'cs': ['CS_SE'],
        'it': ['CS_SE'],
        'engineering': ['ENG'],
        'business': ['BBA', 'COMM', 'ECON'],
        'management': ['BBA', 'COMM', 'ECON'],
        'commerce': ['COMM'],
        'economics': ['ECON'],
        'pharmacy': ['PHARM'],
        'science': ['PHYS', 'MATH', 'CS_SE', 'ENG'],
        'sciences': ['PHYS', 'MATH'],
        'arts': ['ENG_LIT', 'IR', 'MASSCOMM', 'URDU'],
        'humanities': ['ENG_LIT', 'IR', 'MASSCOMM', 'URDU'],
        'education': ['ENG_LIT', 'MASSCOMM', 'URDU'],
        'law': ['IR'],
        'islamic': ['ISLAM']
    }

    if selected_dept_id:
        courses = Course.query.filter_by(department_id=selected_dept_id).all()
        filtered_departments = [d for d in departments if d.id == selected_dept_id]
    elif selected_faculty and selected_faculty in faculty_map:
        codes = faculty_map[selected_faculty]
        filtered_departments = [d for d in departments if d.code in codes]
        dept_ids = [d.id for d in filtered_departments]
        courses = Course.query.filter(Course.department_id.in_(dept_ids)).all()
    else:
        courses = Course.query.all()
        filtered_departments = departments

    return render_template(
        'our_courses.html',
        departments=departments,
        filtered_departments=filtered_departments,
        courses=courses,
        selected_dept_id=selected_dept_id,
        selected_faculty=selected_faculty
    )


# Route for Online Course Registration Form
@student_bp.route('/online-registration', methods=['GET', 'POST'])
def online_registration():
    departments = Department.query.all()
    courses = Course.query.all()
    fee_config = FeeConfiguration.query.first()
    admission_fee = fee_config.base_admission_fee if fee_config else 2000
    surcharge_percent = fee_config.installment_surcharge_percent if (fee_config and fee_config.apply_surcharge) else 0
    max_installments = fee_config.max_installments if fee_config else 3
    page = dict(departments=departments, courses=courses, admission_fee=admission_fee,
                surcharge_percent=surcharge_percent, max_installments=max_installments)

    if request.method != 'POST':
        return render_template('online_registration.html', **page)

    form = {name: request.form.get(name, '').strip() for name in (
        'full_name', 'father_name', 'dob', 'email', 'phone', 'emergency_no', 'cnic', 'preferred_shift', 'address',
        'qualification', 'job')}
    form['email'] = form['email'].lower()
    form['preferred_shift'] = form['preferred_shift'] or 'Morning'
    department = db.session.get(Department, request.form.get('department_id', type=int) or 0)
    course_id = request.form.get('course_id', type=int)
    course = db.session.get(Course, course_id) if course_id else None
    payment_mode = request.form.get('payment_mode_select') or request.form.get('payment_mode') or 'Full'
    installments = request.form.get('installments_count_select', type=int) or 1
    photo_file = request.files.get('student_photo')
    screenshot_file = request.files.get('payment_screenshot')

    # ---- Checks ----
    error_field = error_msg = None
    required = (('full_name', 'your full name'), ('father_name', "your father's or husband's name"),
                ('dob', 'your date of birth'), ('cnic', 'your CNIC'), ('email', 'your email address'),
                ('phone', 'your phone number'), ('emergency_no', 'an emergency number'),
                ('qualification', 'your education level'), ('address', 'your address'))
    for name, label in required:
        if not form[name]:
            error_field, error_msg = name, f'Please enter {label}.'
            break
    if not error_field:
        same_course = RegistrationApplication.query.filter(
            RegistrationApplication.course_id == (course.id if course else None),
            RegistrationApplication.status != 'rejected')
        if len(digits(form['cnic'])) != 13:
            error_field, error_msg = 'cnic', 'Please enter a valid 13-digit CNIC/B-Form number.'
        elif not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', form['email']):
            error_field, error_msg = 'email', 'Please enter a valid email address.'
        elif len(phone_digits(form['phone'])) != 10:
            error_field, error_msg = 'phone', 'Please enter a valid phone number.'
        elif not department:
            error_field, error_msg = 'department_id', 'Please select a department.'
        elif course_id and (not course or course.department_id != department.id):
            error_field, error_msg = 'course_id', 'Please select a program of the chosen department.'
        elif same_course.filter(db.func.lower(RegistrationApplication.email) == form['email']).first():
            error_field, error_msg = 'email', 'You have already applied for this course.'
        elif same_course.filter_by(cnic=form['cnic']).first():
            error_field, error_msg = 'cnic', 'This CNIC number is already registered for this course.'
        elif not photo_file or not photo_file.filename:
            error_field, error_msg = 'student_photo', 'Please upload your passport size photo.'

    photo_filename = screenshot_filename = None
    if not error_field:
        photo_filename, error_msg = save_image(photo_file, 'photo', 8)
        if error_msg:
            error_field = 'student_photo'
        elif screenshot_file and screenshot_file.filename:
            screenshot_filename, error_msg = save_image(screenshot_file, 'payment', 8)
            if error_msg:
                error_field = 'payment_screenshot'

    if error_field:
        flash(error_msg, 'danger')
        return render_template('online_registration.html', **page, **form,
                               selected_dept_id=department.id if department else None,
                               selected_course_id=course.id if course else None,
                               payment_mode=payment_mode, installments_count=installments, error_field=error_field)

    # ---- Fees are calculated on the server with the same rules as on the page ----
    duration = (course.duration or '').lower() if course else ''
    allowed = 2 if '6 month' in duration else (3 if '1 year' in duration or '12 month' in duration else 1)
    if payment_mode != 'Installment' or allowed == 1:
        payment_mode, installments = 'Full', 1
    else:
        installments = max(2, min(installments, allowed))
    course_fee = (course.fee or 0) if course else 0
    if payment_mode == 'Installment':
        course_fee += round(course_fee * surcharge_percent / 100)

    last = db.session.query(db.func.max(RegistrationApplication.id)).scalar() or 0
    number = 1001 + last
    prefix = f"FUUAST-{datetime.utcnow().strftime('%y')}-{department.code.upper()}-"
    while RegistrationApplication.query.filter_by(roll_number=f'{prefix}{number}').first():
        number += 1

    app_record = RegistrationApplication(
        **form,
        department_id=department.id,
        course_id=course.id if course else None,
        roll_number=f'{prefix}{number}',
        admission_date=datetime.utcnow().strftime('%d-%m-%Y'),
        admission_time="10:00 AM",
        admission_fee=admission_fee,
        course_fee=course_fee,
        # advance_fee is the money received. It grows when the office records a payment.
        advance_fee=0,
        balance_fee=admission_fee + course_fee,
        payment_mode=payment_mode,
        installments_count=installments,
        student_photo=photo_filename,
        payment_screenshot=screenshot_filename,
        status='pending'
    )
    db.session.add(app_record)
    db.session.commit()
    session['my_applications'] = (session.get('my_applications') or [])[-4:] + [app_record.id]
    flash('Your online course registration application has been submitted successfully! Please wait for admin approval.',
          'success')
    return redirect(url_for('student.registration_preview', app_id=app_record.id))


# Helper functions for physical-style boxed character layouts
def get_boxed_chars(text, max_len=24):
    text = (text or '').upper()
    chars = list(text)
    # Pad to max_len
    chars += [' '] * (max_len - len(chars))
    return chars[:max_len]

def get_boxed_cnic(cnic):
    # CNIC format is xxxxx-xxxxxxx-x (13 digits + 2 dashes)
    cnic_clean = "".join([c for c in (cnic or '') if c.isdigit()])
    cnic_clean = cnic_clean.ljust(13, ' ')
    formatted = list(cnic_clean[:5]) + ['-'] + list(cnic_clean[5:12]) + ['-'] + [cnic_clean[12]]
    return formatted

def get_boxed_whatsapp(phone):
    phone_clean = "".join([c for c in (phone or '') if c.isdigit()])
    phone_clean = phone_clean.ljust(11, ' ')
    return list(phone_clean)


# API: Enrolled student lookup for Certificate Form autofill
# The roll number alone is not secret, so the CNIC of the same record is needed as well
def find_student_record(roll_number, cnic):
    record = RegistrationApplication.query.filter_by(roll_number=(roll_number or '').strip(), status='approved').first()
    if record and len(digits(cnic)) == 13 and digits(record.cnic) == digits(cnic):
        return record
    return None


@student_bp.route('/api/student-lookup/<roll_number>', methods=['POST'])
def student_lookup(roll_number):
    if is_blocked('lookup'):
        return jsonify({'success': False, 'message': 'Too many attempts. Please try again in 15 minutes.'}), 429
    app_record = find_student_record(roll_number, request.form.get('cnic'))
    if not app_record:
        record_failure('lookup')
        return jsonify({'success': False, 'message': 'Roll Number and CNIC do not match an approved registration.'}), 404

    certs = CertificateVerification.query.filter_by(roll_number=app_record.roll_number).all()
    if app_record.student_photo:
        session['shown_files'] = [app_record.student_photo]
    return jsonify({
        'success': True,
        'full_name': app_record.full_name,
        'father_name': app_record.father_name,
        'cnic': app_record.cnic,
        'phone': app_record.phone,
        'course_id': app_record.course_id,
        'course_title': app_record.course.title if app_record.course else 'General Course',
        'photo_filename': app_record.student_photo,
        # One entry for each certificate category that was already requested
        'requested': {c.certificate_type: c.status for c in certs if c.certificate_type}
    })


# Route for Student public Certificate Application Form & Degree Clearance Desk
CERTIFICATE_TYPES = (
    'FUUAST Degree Clearance Certificate', 'FUUAST Official Transcript', 'FUUAST Provisional Certificate',
    'FUUAST Postgraduate Degree Certificate', 'Government Certificate', 'Government Diploma',
    'International Certificate', 'International Diploma')


# Certificate / degree clearance application form
@student_bp.route('/certificate-form', methods=['GET', 'POST'])
@student_bp.route('/degree-clearance', methods=['GET', 'POST'])
def certificate_form():
    if request.method == 'POST':
        # Personal details come from the approved registration, never from the browser
        record = find_student_record(request.form.get('roll_number'), request.form.get('cnic_no'))
        certificate_type = request.form.get('certificate_type', '').strip()
        duration = request.form.get('duration', '').strip()[:50]
        if not record or certificate_type not in CERTIFICATE_TYPES:
            flash('Please load your academic record again and select a certificate category.', 'danger')
            return redirect(url_for('student.certificate_form'))

        if CertificateVerification.query.filter_by(roll_number=record.roll_number,
                                                   certificate_type=certificate_type).first():
            flash(f'An application has already been submitted for Roll Number "{record.roll_number}" under the category '
                  f'"{certificate_type}".', 'warning')
            return redirect(url_for('student.certificate_form'))

        cert_code = f"CERT-FUUAST-{uuid.uuid4().hex[:10].upper()}"
        db.session.add(CertificateVerification(
            roll_number=record.roll_number,
            certificate_code=cert_code,
            student_name=record.full_name,
            course_name=record.course.title if record.course else 'General Course',
            department_name=record.department.name,
            duration=duration or (record.course.duration if record.course else ''),
            grade='Pending',
            percentage='Pending',
            obtain_marks='Pending',
            fees_ready='Pending',
            fees_received='Pending',
            photo_filename=record.student_photo,
            certificate_type=certificate_type,
            sdw_name=record.father_name,
            cnic_no=record.cnic,
            whatsapp_no=record.phone,
            status='PENDING'
        ))
        db.session.commit()
        flash('Your form is submitted successfully. Please wait for approval. After approval, you must visit the site to '
              'take the certificate.', 'success')
        return render_template('certificate_form_success.html', roll_number=record.roll_number, cert_code=cert_code)

    return render_template('certificate_form.html', departments=Department.query.all(), courses=Course.query.all(),
                           datetime=datetime, fee_config=FeeConfiguration.query.first())


# Route for PDF Files & Prospectus Downloads Center
@student_bp.route('/pdf-files')
def pdf_files():
    return redirect(url_for('student.dashboard'))


# Define route handler for student portal dashboard at '/dashboard'
@student_bp.route('/dashboard')
@login_required
def dashboard():
    # Check if user role is administrator or superadmin
    if current_user.role in ['admin', 'superadmin']:
        # Redirect admin user to admin dashboard
        return redirect(url_for('admin.dashboard'))

    # Fetch all approved course registrations for this student
    approved_apps = RegistrationApplication.query.filter_by(email=current_user.email, status='approved').all()
    
    departments = []
    quizzes = []
    assignments = []
    
    # Track unique departments
    seen_depts = set()
    for app in approved_apps:
        if app.department_id and app.department_id not in seen_depts:
            seen_depts.add(app.department_id)
            departments.append(app.department)
            
        # Load quizzes and assignments for enrolled courses
        if app.course_id:
            course_quizzes = Quiz.query.filter_by(course_id=app.course_id).all()
            quizzes.extend(course_quizzes)
            course_assignments = Assignment.query.filter_by(course_id=app.course_id).all()
            assignments.extend(course_assignments)

    # Check if this student has a pending application
    quizzes = list(dict.fromkeys(quizzes))
    assignments = list(dict.fromkeys(assignments))

    pending_app = RegistrationApplication.query.filter_by(email=current_user.email, status='pending').first()

    roll_number = approved_apps[0].roll_number if approved_apps else None

    # Fetch recent quiz results attempted by current student
    quiz_results = QuizResult.query.filter_by(student_id=current_user.id).order_by(QuizResult.attempted_at.desc()).all()
    # Fetch recent assignment submissions submitted by current student
    submissions = Submission.query.filter_by(student_id=current_user.id).order_by(Submission.submitted_at.desc()).all()

    # Query certificates applied by the student
    certificates = []
    if roll_number:
        certificates = CertificateVerification.query.filter_by(roll_number=roll_number).all()

    # Render student dashboard template page
    return render_template('student_dashboard.html',
                           departments=departments,
                           quizzes=quizzes,
                           assignments=assignments,
                           pending_app=pending_app,
                           roll_number=roll_number,
                           approved_apps=approved_apps,
                           quiz_results=quiz_results,
                           submissions=submissions,
                           today=datetime.now().date(),
                           certificates=certificates)


# Route for uploading payment screenshot
@student_bp.route('/upload-payment-screenshot', methods=['POST'])
@login_required
def upload_payment_screenshot():
    app_record = RegistrationApplication.query.filter_by(email=current_user.email, status='approved').order_by(
        RegistrationApplication.id.desc()).first()
    if not app_record:
        flash('Error: No approved admission record found for your account to upload payment receipt.', 'danger')
        return redirect(url_for('student.dashboard'))

    photo_file = request.files.get('payment_screenshot')
    if photo_file and photo_file.filename:
        filename, error = save_image(photo_file, 'payment_slip', 2)
        if error:
            flash(f'Error: {error}', 'danger')
        else:
            app_record.payment_screenshot = filename
            db.session.commit()
            flash('Payment screenshot uploaded successfully! The superadmin will review and verify your payment shortly.',
                  'success')
    else:
        flash('Error: Please select a valid image file to upload.', 'danger')
    return redirect(url_for('student.dashboard'))


# Define route handler for viewing department field contents at '/department/<int:dept_id>'
@student_bp.route('/department/<int:dept_id>')
def view_department(dept_id):
    # Enforce enrollment and fee checks only if the student is logged in
    if current_user.is_authenticated and current_user.role not in ['admin', 'superadmin']:
        if not current_user.is_fees_paid:
            flash('Access Denied: Please pay your admission/course fees to unlock your department details, courses, and resources.', 'danger')
            return redirect(url_for('student.dashboard'))
        if current_user.department_id != dept_id:
            flash('Access Denied: You are not enrolled in this department.', 'danger')
            return redirect(url_for('student.dashboard'))

    department = Department.query.get_or_404(dept_id)
    courses = Course.query.filter_by(department_id=dept_id).all()
    materials = Material.query.filter_by(department_id=dept_id).order_by(Material.uploaded_at.desc()).all()
    quizzes = Quiz.query.filter_by(department_id=dept_id).all()

    return render_template('department_detail.html',
                           department=department,
                           courses=courses,
                           materials=materials,
                           quizzes=quizzes)


# Define route handler for viewing detailed course page at '/course/<int:course_id>'
@student_bp.route('/course/<int:course_id>')
def view_course(course_id):
    if current_user.is_authenticated and current_user.role not in ['admin', 'superadmin']:
        if not current_user.is_fees_paid:
            flash('Access Denied: Please pay your admission/course fees to unlock course details, study materials, and assignments.', 'danger')
            return redirect(url_for('student.dashboard'))
            
    course = Course.query.get_or_404(course_id)
    
    materials = Material.query.filter_by(course_id=course_id).all()
    quizzes = Quiz.query.filter_by(course_id=course_id).all()
    assignments = Assignment.query.filter_by(course_id=course_id).all()

    return render_template('course_detail.html',
                           course=course,
                           materials=materials,
                           quizzes=quizzes,
                           assignments=assignments)


# Define route handler for downloading attached PDF/PPT study materials at '/download/<int:material_id>'
@student_bp.route('/download/<int:material_id>')
@login_required
def download_material(material_id):
    material = Material.query.get_or_404(material_id)
    denied = student_denied(material.department_id, 'download or view study materials')
    if denied:
        return denied

    upload_folder = current_app.config['UPLOAD_FOLDER']
    if not os.path.exists(os.path.join(upload_folder, material.stored_filename)):
        flash('The requested file attachment could not be found on the server disk.', 'danger')
        return redirect(url_for('student.view_course', course_id=material.course_id))
    return send_from_directory(upload_folder, material.stored_filename, as_attachment=True,
                               download_name=material.original_filename)


# Define route handler for student taking a quiz at '/quiz/<int:quiz_id>/take'
# Redirect for students who may not use the resources of a department. None means access is allowed.
def student_denied(department_id, action):
    if has_department_access(department_id):
        return None
    if is_staff():
        flash('Access Denied: This belongs to another department.', 'danger')
        return redirect(url_for('admin.dashboard'))
    if not current_user.is_fees_paid:
        flash(f'Access Denied: Please pay your admission/course fees to {action}.', 'danger')
    else:
        flash('Access Denied: You are not enrolled in this department.', 'danger')
    return redirect(url_for('student.dashboard'))


@student_bp.route('/quiz/<int:quiz_id>/take', methods=['GET', 'POST'])
@login_required
def take_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    denied = student_denied(quiz.department_id, 'attempt quizzes')
    if denied:
        return denied
    if not quiz.questions:
        flash('This quiz has no questions yet.', 'warning')
        return redirect(url_for('student.dashboard'))

    limit = (quiz.time_limit_mins or 15) * 60
    key = f'quiz_{quiz.id}'
    started = session.get(key)
    now = int(time.time())

    if request.method == 'POST':
        if is_staff():
            flash('Preview only: results of administrators are not recorded.', 'info')
            return redirect(url_for('admin.view_quiz', quiz_id=quiz.id))
        if not started:
            flash('Please open the quiz again before you submit it.', 'warning')
            return redirect(url_for('student.take_quiz', quiz_id=quiz.id))
        # 30 seconds are added for slow internet connections
        in_time = now - started <= limit + 30
        score, total = grade_quiz(quiz, lambda q: request.form.get(f'question_{q.id}', '') if in_time else '')
        result = save_result(quiz, score, total)
        session.pop(key, None)
        note = '' if in_time else ' The time limit was over, so the answers were not counted.'
        flash(f'Quiz completed! Your score: {score}/{total} ({result.status}).{note}',
              'success' if result.status == 'PASSED' else 'warning')
        return redirect(url_for('student.dashboard'))

    if not started or now - started > limit:
        started = session[key] = now
    return render_template('quiz_take.html', quiz=quiz, questions=quiz.questions, seconds_left=limit - (now - started))


# Route for Registration Preview after application submission
@student_bp.route('/registration-preview/<int:app_id>')
def registration_preview(app_id):
    app_rec = RegistrationApplication.query.get_or_404(app_id)
    own = app_id in (session.get('my_applications') or []) or (
        current_user.is_authenticated and current_user.email.lower() == app_rec.email.lower())
    if not own and not is_staff():
        return redirect(url_for('student.track_admission'))
    department = Department.query.get_or_404(app_rec.department_id)
    return render_template('registration_preview.html',
                           application=app_rec,
                           department=department,
                           courses=Course.query.filter_by(department_id=department.id).all(),
                           materials=Material.query.filter_by(department_id=department.id).all(),
                           quizzes=Quiz.query.filter_by(department_id=department.id).all(),
                           assignments=Assignment.query.filter_by(department_id=department.id).all())


# Route for Student submitting an Assignment
@student_bp.route('/assignment/<int:assignment_id>/submit', methods=['POST'])
@login_required
def submit_assignment(assignment_id):
    assignment = Assignment.query.get_or_404(assignment_id)
    denied = student_denied(assignment.department_id, 'submit assignments')
    if denied:
        return denied
    if is_staff():
        flash('Only students can submit assignments.', 'warning')
        return redirect(url_for('admin.view_assignment', assignment_id=assignment.id))
    # The due date itself is still open
    if assignment.due_date and datetime.now().date() > assignment.due_date.date():
        flash('The due date of this assignment is over.', 'danger')
        return redirect(url_for('student.dashboard'))

    submission_text = request.form.get('submission_text', '').strip()[:20000]
    if not submission_text:
        flash('Submission content cannot be empty.', 'danger')
        return redirect(url_for('student.dashboard'))

    existing_sub = Submission.query.filter_by(assignment_id=assignment.id, student_id=current_user.id).first()
    if existing_sub and existing_sub.grade:
        flash('This assignment is already graded and cannot be changed.', 'warning')
    elif existing_sub:
        existing_sub.submission_text = submission_text
        existing_sub.submitted_at = datetime.utcnow()
        db.session.commit()
        flash('Assignment submission updated successfully!', 'success')
    else:
        db.session.add(Submission(assignment_id=assignment.id, student_id=current_user.id,
                                  submission_text=submission_text))
        db.session.commit()
        flash('Assignment submitted successfully!', 'success')
    return redirect(url_for('student.dashboard'))


# Route for student to view and print their official admission form matching the physical IVT layout
@student_bp.route('/print-admission-form')
@login_required
def print_admission_form():
    if is_staff():
        app_id = request.args.get('application_id', type=int)
        email = (request.args.get('email') or '').strip()
        if app_id:
            application = RegistrationApplication.query.get_or_404(app_id)
        elif email:
            application = RegistrationApplication.query.filter_by(email=email).order_by(
                RegistrationApplication.id.desc()).first()
            if not application:
                user = User.query.filter_by(email=email).first()
                if not user:
                    flash('No student user or application found for this email address.', 'danger')
                    return redirect(url_for('admin.dashboard'))
                application = empty_application(user)
        else:
            application = RegistrationApplication.query.first()
            if not application:
                flash('No registration applications found in database to display.', 'info')
                return redirect(url_for('admin.dashboard'))
        if current_user.role == 'admin' and application.department_id != current_user.department_id:
            flash('Access Denied: This student belongs to another department.', 'danger')
            return redirect(url_for('admin.dashboard'))
    else:
        application = RegistrationApplication.query.filter_by(email=current_user.email).order_by(
            RegistrationApplication.id.desc()).first() or empty_application(current_user)

    dept = db.session.get(Department, application.department_id) if application.department_id else None
    course = db.session.get(Course, application.course_id) if application.course_id else None
    return render_template('print_admission_form.html', application=application, department=dept, course=course)


# A blank form for a student without an application. It is only shown and never saved.
def empty_application(user):
    return RegistrationApplication(
        full_name=user.full_name, father_name='', dob='', email=user.email, phone='', emergency_no='',
        cnic=user.cnic or '', department_id=user.department_id, course_id=None, preferred_shift='', address='',
        qualification='', job='', roll_number='FUUAST-PENDING', admission_date='', admission_time='',
        admission_fee=0, course_fee=0, advance_fee=0, balance_fee=0, payment_mode='Full', installments_count=1,
        status='pending')


# Route for public certificate attestation / verification
@student_bp.route('/verify')
@student_bp.route('/verify-certificate')
@student_bp.route('/degree-verification')
def verify_certificate():
    query = request.args.get('query', '').strip()
    certificate = None
    if query:
        # Search by roll number or certificate code
        certificate = CertificateVerification.query.filter(
            (CertificateVerification.certificate_code == query) |
            (CertificateVerification.roll_number == query),
            CertificateVerification.status == 'VALID'
        ).order_by(CertificateVerification.issue_date.desc()).first()
    return render_template('verify_certificate.html', query=query, certificate=certificate)


# Route for tracking online admission registration status
@student_bp.route('/track-admission')
def track_admission():
    query = request.args.get('query', '').strip()
    application = None
    if query and is_blocked('track'):
        flash('Too many searches. Please try again in 15 minutes.', 'danger')
    elif query:
        # The number is compared without dashes, so both ways of writing it work
        number = digits(query)
        if len(number) == 13:
            application = RegistrationApplication.query.filter(
                db.func.replace(RegistrationApplication.cnic, '-', '') == number
            ).order_by(RegistrationApplication.id.desc()).first()
        if not application:
            record_failure('track')
    return render_template('track_admission.html', query=query, application=application)
