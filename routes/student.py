# Import os module for checking file existence on local storage
import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename

# Import render_template, redirect, url_for, flash, request, send_from_directory, current_app, session, jsonify from Flask
from flask import render_template, redirect, url_for, flash, request, send_from_directory, current_app, session, jsonify

# Import login_required, current_user, and login_user from Flask-Login
from flask_login import login_required, current_user, login_user

# Import db instance and models
from models import db, User, Department, Course, Material, Quiz, Question, QuizResult, Assignment, Submission, RegistrationApplication, CertificateVerification, FeeConfiguration, HarassmentComplaint

# Import student blueprint from routes package
from routes import student_bp


# Define route handler for main landing page at URL endpoint '/'
@student_bp.route('/')
def index():
    # Fetch all institute departments from database for department cards showcase
    departments = Department.query.all()
    courses = Course.query.all()
    # Render index.html landing page template with departments list
    return render_template('index.html', departments=departments, courses=courses)


# Route for dedicated About LMS Information & Leadership Page (Separate sections supported)
@student_bp.route('/about', methods=['GET', 'POST'])
@student_bp.route('/about/<section>', methods=['GET', 'POST'])
def about(section='overview'):
    import random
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
            tracking_code = f"FUUAST-AHC-{datetime.utcnow().strftime('%y%m%d')}-{random.randint(1000, 9999)}"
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
            flash(f"Harassment report submitted confidentially to {focal_person}. Your Tracking Code is: {tracking_code}. Full privacy & protection are guaranteed under statutory university regulations.", "success")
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
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        message = request.form.get('message')
        flash(f'Thank you, {full_name}! Your message has been received. Our team will contact you shortly.', 'success')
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
    # Render the online registration form normally for all roles
    departments = Department.query.all()
    courses = Course.query.all()

    # Load global settings from FeeConfiguration
    fee_config = FeeConfiguration.query.first()
    admission_fee = fee_config.base_admission_fee if fee_config else 2000
    surcharge_percent = fee_config.installment_surcharge_percent if (fee_config and fee_config.apply_surcharge) else 0
    max_installments = fee_config.max_installments if fee_config else 3

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        father_name = request.form.get('father_name', '').strip()
        dob = request.form.get('dob', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        emergency_no = request.form.get('emergency_no', '').strip()
        cnic = request.form.get('cnic', '').strip()
        department_id = request.form.get('department_id')
        course_id = request.form.get('course_id') or None
        preferred_shift = request.form.get('preferred_shift') or 'Morning'
        address = request.form.get('address', '').strip()
        qualification = request.form.get('qualification', '').strip()
        job = request.form.get('job', '').strip()

        # Check validation errors
        error_field = None
        error_msg = None

        existing_user = User.query.filter_by(email=email).first()
        existing_app_course = RegistrationApplication.query.filter_by(email=email, course_id=course_id).first()
        existing_app_cnic_course = RegistrationApplication.query.filter_by(cnic=cnic, course_id=course_id).first()
        photo_file = request.files.get('student_photo')

        if existing_app_course:
            error_field = 'email'
            error_msg = 'You have already applied for this course.'
        elif existing_app_cnic_course:
            error_field = 'cnic'
            error_msg = 'This CNIC number is already registered for this course.'
        elif not photo_file or not photo_file.filename:
            error_field = 'student_photo'
            error_msg = 'Please upload your passport size photo.'

        payment_mode_val = request.form.get('payment_mode_select') or request.form.get('payment_mode') or 'Full'
        installments_count_val = request.form.get('installments_count_select') or request.form.get('installments_count') or '1'

        if error_field:
            flash(error_msg, 'danger')
            return render_template(
                'online_registration.html',
                departments=departments,
                courses=courses,
                admission_fee=admission_fee,
                surcharge_percent=surcharge_percent,
                max_installments=max_installments,
                full_name=full_name,
                father_name=father_name,
                dob=dob,
                email=email,
                phone=phone,
                emergency_no=emergency_no,
                cnic=cnic,
                selected_dept_id=int(department_id) if department_id else None,
                selected_course_id=int(course_id) if course_id else None,
                preferred_shift=preferred_shift,
                address=address,
                qualification=qualification,
                job=job,
                payment_mode=payment_mode_val,
                installments_count=int(installments_count_val) if installments_count_val.isdigit() else 1,
                error_field=error_field
            )

        # Handle student photo upload
        photo_filename = None
        if photo_file and photo_file.filename:
            # Generate unique name to prevent collisions
            ext = os.path.splitext(secure_filename(photo_file.filename))[1]
            photo_filename = f"photo_{uuid.uuid4().hex}{ext}"
            photo_path = os.path.join(current_app.config['UPLOAD_FOLDER'], photo_filename)
            # Ensure UPLOAD_FOLDER directory exists
            os.makedirs(os.path.dirname(photo_path), exist_ok=True)
            photo_file.save(photo_path)

        # Handle payment screenshot upload (Optional)
        screenshot_file = request.files.get('payment_screenshot')
        screenshot_filename = None
        if screenshot_file and screenshot_file.filename:
            ext = os.path.splitext(secure_filename(screenshot_file.filename))[1]
            screenshot_filename = f"payment_{uuid.uuid4().hex}{ext}"
            screenshot_path = os.path.join(current_app.config['UPLOAD_FOLDER'], screenshot_filename)
            os.makedirs(os.path.dirname(screenshot_path), exist_ok=True)
            screenshot_file.save(screenshot_path)

        # Auto-generate roll number and mock fee values matching physical layout
        dept_obj = Department.query.get(department_id)
        dept_code = dept_obj.code.upper() if dept_obj else "GEN"
        short_year = datetime.utcnow().strftime('%y')
        next_id = (RegistrationApplication.query.count() or 0) + 1
        generated_roll = f"FUUAST-{short_year}-{dept_code}-{1000 + next_id}"
        current_date = datetime.utcnow().strftime('%d-%m-%Y')

        admission_fee_val = int(request.form.get('admission_fee', '2500'))
        course_fee_val = int(request.form.get('course_fee', '0'))
        advance_fee_val = int(request.form.get('advance_fee', '2500'))
        balance_fee_val = int(request.form.get('balance_fee', '0'))
        payment_mode_val = request.form.get('payment_mode', 'Full')
        installments_count_val = int(request.form.get('installments_count', '1'))

        # Enforce duration constraints on installments on backend
        if course_id:
            sel_course = Course.query.get(course_id)
            if sel_course:
                dur_str = (sel_course.duration or '').lower()
                if '6 month' in dur_str:
                    if payment_mode_val == 'Installment':
                        installments_count_val = min(installments_count_val, 2)
                    else:
                        installments_count_val = 1
                elif '1 year' in dur_str or '12 month' in dur_str:
                    if payment_mode_val == 'Installment':
                        installments_count_val = min(installments_count_val, 3)
                    else:
                        installments_count_val = 1
                else:
                    # Short course (< 6 months duration) -> Force full payment
                    payment_mode_val = 'Full'
                    installments_count_val = 1
                    # Recalculate fees to match Full Payment
                    advance_fee_val = admission_fee_val + course_fee_val
                    balance_fee_val = 0
        else:
            payment_mode_val = 'Full'
            installments_count_val = 1

        app_record = RegistrationApplication(
            full_name=full_name,
            father_name=father_name,
            dob=dob,
            email=email,
            phone=phone,
            emergency_no=emergency_no,
            cnic=cnic,
            department_id=department_id,
            course_id=course_id,
            preferred_shift=preferred_shift,
            address=address,
            qualification=qualification,
            job=job,
            roll_number=generated_roll,
            admission_date=current_date,
            admission_time="10:00 AM",
            admission_fee=admission_fee_val,
            course_fee=course_fee_val,
            advance_fee=advance_fee_val,
            balance_fee=balance_fee_val,
            payment_mode=payment_mode_val,
            installments_count=installments_count_val,
            student_photo=photo_filename,
            payment_screenshot=screenshot_filename,
            status='pending'
        )
        db.session.add(app_record)
        db.session.commit()

        flash('Your online course registration application has been submitted successfully! Please wait for admin approval.', 'success')
        return redirect(url_for('student.dashboard'))

    return render_template('online_registration.html', departments=departments, courses=courses, admission_fee=admission_fee, surcharge_percent=surcharge_percent, max_installments=max_installments)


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
@student_bp.route('/api/student-lookup/<roll_number>', methods=['GET'])
def student_lookup(roll_number):
    # Search for approved registration applications with the given roll number
    app_record = RegistrationApplication.query.filter_by(roll_number=roll_number, status='approved').first()
    if not app_record:
        return jsonify({'success': False, 'message': 'Roll Number not found or registration is not approved yet.'}), 404
        
    # Check if they have an existing certificate request
    certs = CertificateVerification.query.filter_by(roll_number=roll_number).all()
    cert_status = None
    cert_msg = None
    
    if certs:
        # Check if any is valid
        valid_certs = [c for c in certs if c.status == 'VALID']
        pending_certs = [c for c in certs if c.status == 'PENDING']
        
        if valid_certs:
            cert_status = 'VALID'
            cert_msg = f"Your certificate ({valid_certs[0].certificate_type}) has been officially approved and issued! You can now verify it on our portal or visit the FUUAST Islamabad campus to collect your copy."
        elif pending_certs:
            cert_status = 'PENDING'
            cert_msg = "Your certificate request has been received and is currently pending review. Please wait or visit the campus for verification."

    return jsonify({
        'success': True,
        'full_name': app_record.full_name,
        'father_name': app_record.father_name,
        'cnic': app_record.cnic,
        'phone': app_record.phone,
        'course_id': app_record.course_id,
        'course_title': app_record.course.title if app_record.course else '',
        'photo_filename': app_record.student_photo,
        'cert_status': cert_status,
        'cert_message': cert_msg
    })


# Route for Student public Certificate Application Form & Degree Clearance Desk
@student_bp.route('/certificate-form', methods=['GET', 'POST'])
@student_bp.route('/degree-clearance', methods=['GET', 'POST'])
def certificate_form():
    departments = Department.query.all()
    courses = Course.query.all()
    
    from models import FeeConfiguration
    fee_config = FeeConfiguration.query.first()
    
    if request.method == 'POST':
        roll_number = request.form.get('roll_number', '').strip()
        student_name = request.form.get('student_name', '').strip()
        sdw_name = request.form.get('sdw_name', '').strip()
        cnic_no = request.form.get('cnic_no', '').strip()
        whatsapp_no = request.form.get('whatsapp_no', '').strip()
        course_id = request.form.get('course_id', type=int)
        duration = request.form.get('duration', '2 Months').strip()
        certificate_type = request.form.get('certificate_type', 'FUUAST Degree / Certificate').strip()
        existing_photo = request.form.get('existing_photo_filename', '').strip()
        
        # Resolve course and department names
        course_obj = Course.query.get(course_id) if course_id else None
        course_name = course_obj.title if course_obj else 'General Course'
        department_name = course_obj.department.name if course_obj else 'IT Department'
        
        # Handle student photo upload with size limit check (Max 1MB)
        photo_file = request.files.get('student_photo')
        photo_filename = existing_photo if existing_photo else None
        
        if photo_file and photo_file.filename:
            # Check size
            photo_file.seek(0, 2)  # Seek to end
            file_size = photo_file.tell()
            photo_file.seek(0)     # Reset
            
            if file_size > 1024 * 1024:  # 1MB
                flash('Error: The uploaded passport photo must be less than 1MB in size.', 'danger')
                return redirect(url_for('student.certificate_form'))
                
            ext = os.path.splitext(secure_filename(photo_file.filename))[1]
            photo_filename = f"cert_photo_{uuid.uuid4().hex}{ext}"
            photo_path = os.path.join(current_app.config['UPLOAD_FOLDER'], photo_filename)
            os.makedirs(os.path.dirname(photo_path), exist_ok=True)
            photo_file.save(photo_path)
            
        # Verify duplicate requests to avoid integrity errors
        existing_request = CertificateVerification.query.filter_by(roll_number=roll_number, certificate_type=certificate_type).first()
        if existing_request:
            flash(f'An application has already been submitted for Roll Number "{roll_number}" under the category "{certificate_type}".', 'warning')
            return redirect(url_for('student.certificate_form'))

        cert_code = f"CERT-FUUAST-{uuid.uuid4().hex[:6].upper()}"
        
        new_cert = CertificateVerification(
            roll_number=roll_number,
            certificate_code=cert_code,
            student_name=student_name,
            course_name=course_name,
            department_name=department_name,
            duration=duration,
            grade='Pending',
            percentage='Pending',
            obtain_marks='Pending',
            fees_ready='Pending',
            fees_received='Pending',
            photo_filename=photo_filename,
            certificate_type=certificate_type,
            sdw_name=sdw_name,
            cnic_no=cnic_no,
            whatsapp_no=whatsapp_no,
            status='PENDING'
        )
        
        db.session.add(new_cert)
        db.session.commit()
        
        # User Flash Notification:
        # "your from is submitted sucessfully wait for the approvel after approvel you must vist on the site to take the certifcate"
        flash('Your form is submitted successfully. Please wait for approval. After approval, you must visit the site to take the certificate.', 'success')
        return render_template('certificate_form_success.html', roll_number=roll_number, cert_code=cert_code)
        
    return render_template('certificate_form.html', departments=departments, courses=courses, datetime=datetime, fee_config=fee_config)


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
                           certificates=certificates)


# Route for uploading payment screenshot
@student_bp.route('/upload-payment-screenshot', methods=['POST'])
@login_required
def upload_payment_screenshot():
    app_record = RegistrationApplication.query.filter_by(email=current_user.email, status='approved').first()
    if not app_record:
        flash('Error: No approved admission record found for your account to upload payment receipt.', 'danger')
        return redirect(url_for('student.dashboard'))

    photo_file = request.files.get('payment_screenshot')
    if photo_file and photo_file.filename:
        photo_file.seek(0, 2)
        file_size = photo_file.tell()
        photo_file.seek(0)
        if file_size > 2 * 1024 * 1024:
            flash('Error: The uploaded payment receipt image must be less than 2MB in size.', 'danger')
            return redirect(url_for('student.dashboard'))

        ext = os.path.splitext(secure_filename(photo_file.filename))[1]
        screenshot_filename = f"payment_slip_{uuid.uuid4().hex}{ext}"
        photo_path = os.path.join(current_app.config['UPLOAD_FOLDER'], screenshot_filename)
        os.makedirs(os.path.dirname(photo_path), exist_ok=True)
        photo_file.save(photo_path)

        app_record.payment_screenshot = screenshot_filename
        db.session.commit()
        flash('Payment screenshot uploaded successfully! The superadmin will review and verify your payment shortly.', 'success')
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
def download_material(material_id):
    material = Material.query.get_or_404(material_id)
    
    # Enforce enrollment and fee check only if user is logged in as student
    if current_user.is_authenticated and current_user.role not in ['admin', 'superadmin']:
        if not current_user.is_fees_paid:
            flash('Access Denied: Please pay your admission/course fees to download or view study materials.', 'danger')
            return redirect(url_for('student.dashboard'))
        if current_user.department_id != material.department_id:
            flash('Access Denied: You are not enrolled in this department.', 'danger')
            return redirect(url_for('student.dashboard'))

    upload_folder = current_app.config['UPLOAD_FOLDER']
    file_path = os.path.join(upload_folder, material.stored_filename)

    if not os.path.exists(file_path):
        flash('The requested file attachment could not be found on the server disk.', 'danger')
        return redirect(request.referrer or url_for('student.dashboard'))

    return send_from_directory(
        upload_folder,
        material.stored_filename,
        as_attachment=True,
        download_name=material.original_filename
    )


# Define route handler for student taking a quiz at '/quiz/<int:quiz_id>/take'
@student_bp.route('/quiz/<int:quiz_id>/take', methods=['GET', 'POST'])
@login_required
def take_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Enforce enrollment check and fee payment check
    if current_user.role not in ['admin', 'superadmin']:
        if not current_user.is_fees_paid:
            flash('Access Denied: Please pay your admission/course fees to attempt quizzes.', 'danger')
            return redirect(url_for('student.dashboard'))
        if current_user.department_id != quiz.department_id:
            flash('Access Denied: You are not enrolled in this department.', 'danger')
            return redirect(url_for('student.dashboard'))

    questions = Question.query.filter_by(quiz_id=quiz_id).all()

    if request.method == 'POST':
        score = 0
        total_questions = len(questions)

        for q in questions:
            user_ans = request.form.get(f'question_{q.id}', '').strip()
            if q.correct_option in ['A', 'B', 'C', 'D']:
                if user_ans.upper() == q.correct_option:
                    score += q.marks
            elif q.correct_option in ['S', 'F']:
                if user_ans.lower() == q.option_a.lower().strip():
                    score += q.marks

        status = 'PASSED' if total_questions > 0 and (score / total_questions) >= 0.5 else 'FAILED'

        result = QuizResult(
            quiz_id=quiz.id,
            student_id=current_user.id,
            score=score,
            total_marks=total_questions,
            status=status
        )

        db.session.add(result)
        db.session.commit()

        flash(f'Quiz completed! Your score: {score}/{total_questions} ({status})', 'success' if status == 'PASSED' else 'warning')
        return redirect(url_for('student.dashboard'))

    return render_template('quiz_take.html', quiz=quiz, questions=questions)


# Route for Registration Preview after application submission
@student_bp.route('/registration-preview/<int:app_id>')
def registration_preview(app_id):
    app_rec = RegistrationApplication.query.get_or_404(app_id)
    department = Department.query.get_or_404(app_rec.department_id)
    courses = Course.query.filter_by(department_id=department.id).all()
    materials = Material.query.filter_by(department_id=department.id).all()
    quizzes = Quiz.query.filter_by(department_id=department.id).all()
    assignments = Assignment.query.filter_by(department_id=department.id).all()

    return render_template('registration_preview.html', 
                           application=app_rec, 
                           department=department, 
                           courses=courses,
                           materials=materials,
                           quizzes=quizzes, 
                           assignments=assignments)


# Route for Student submitting an Assignment
@student_bp.route('/assignment/<int:assignment_id>/submit', methods=['POST'])
@login_required
def submit_assignment(assignment_id):
    assignment = Assignment.query.get_or_404(assignment_id)

    # Enforce enrollment check and fee check
    if current_user.role not in ['admin', 'superadmin']:
        if not current_user.is_fees_paid:
            flash('Access Denied: Please pay your admission/course fees to submit assignments.', 'danger')
            return redirect(url_for('student.dashboard'))
        if current_user.department_id != assignment.department_id:
            flash('Access Denied: You are not enrolled in this department.', 'danger')
            return redirect(url_for('student.dashboard'))

    submission_text = request.form.get('submission_text', '').strip()
    if not submission_text:
        flash('Submission content cannot be empty.', 'danger')
        return redirect(url_for('student.dashboard'))

    # Check if student already submitted this assignment
    existing_sub = Submission.query.filter_by(assignment_id=assignment.id, student_id=current_user.id).first()
    if existing_sub:
        existing_sub.submission_text = submission_text
        existing_sub.submitted_at = db.func.now()
        db.session.commit()
        flash('Assignment submission updated successfully!', 'success')
    else:
        new_submission = Submission(
            assignment_id=assignment.id,
            student_id=current_user.id,
            submission_text=submission_text
        )
        db.session.add(new_submission)
        db.session.commit()
        flash('Assignment submitted successfully!', 'success')

    return redirect(url_for('student.dashboard'))


# Route for student to view and print their official admission form matching the physical IVT layout
@student_bp.route('/print-admission-form')
@login_required
def print_admission_form():
    # If the user is an admin or superadmin, we let them view a test application or pass an application_id or email param
    app_id = request.args.get('application_id')
    email_param = request.args.get('email')
    
    if current_user.role in ['admin', 'superadmin']:
        if app_id:
            application = RegistrationApplication.query.get_or_404(app_id)
        elif email_param:
            application = RegistrationApplication.query.filter_by(email=email_param).order_by(RegistrationApplication.id.desc()).first()
            if not application:
                # Find the user record and create a dynamic mock application matching user details
                user_obj = User.query.filter_by(email=email_param).first()
                if not user_obj:
                    flash('No student user or application found for this email address.', 'danger')
                    return redirect(url_for('admin.dashboard'))
                
                # Mock application
                next_id = (RegistrationApplication.query.count() or 0) + 1
                application = RegistrationApplication(
                    full_name=user_obj.full_name,
                    father_name="Muhammad Khan",
                    dob="01-01-2005",
                    email=user_obj.email,
                    phone="03001234567",
                    emergency_no="03007654321",
                    cnic="37405-1234567-1",
                    department_id=user_obj.department_id or 1,
                    course_id=None,
                    preferred_shift="Morning",
                    address="Islamabad, Pakistan",
                    qualification="Matric / Intermediate",
                    job="Student",
                    roll_number=f"FUUAST-2026-{1000 + next_id}",
                    admission_date=datetime.utcnow().strftime('%d-%m-%Y'),
                    admission_time="10:00 AM",
                    admission_fee=2500,
                    course_fee=15000,
                    advance_fee=5000,
                    balance_fee=12500,
                    status='approved'
                )
                db.session.add(application)
                db.session.commit()
        else:
            # Fallback to the first application in DB for preview
            application = RegistrationApplication.query.first()
            if not application:
                flash('No registration applications found in database to display.', 'info')
                return redirect(url_for('admin.dashboard'))
    else:
        # For students, find their application based on email or name
        application = RegistrationApplication.query.filter_by(email=current_user.email).order_by(RegistrationApplication.id.desc()).first()
        if not application:
            # Create a blank application structure showing empty fields for unsubmitted forms
            application = RegistrationApplication(
                full_name=current_user.full_name,
                father_name="",
                dob="",
                email=current_user.email,
                phone="",
                emergency_no="",
                cnic="",
                department_id=current_user.department_id or 1,
                course_id=None,
                preferred_shift="",
                address="",
                qualification="",
                job="",
                roll_number="FUUAST-PENDING",
                admission_date="",
                admission_time="",
                admission_fee=0,
                course_fee=0,
                advance_fee=0,
                balance_fee=0,
                status='pending'
            )

    # Find the department and course names for layout display
    dept = Department.query.get(application.department_id)
    course = Course.query.get(application.course_id) if application.course_id else None
    
    return render_template('print_admission_form.html', application=application, department=dept, course=course)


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
            (CertificateVerification.roll_number == query)
        ).first()
    return render_template('verify_certificate.html', query=query, certificate=certificate)


# Route for tracking online admission registration status
@student_bp.route('/track-admission')
def track_admission():
    query = request.args.get('query', '').strip()
    application = None
    user = None
    if query:
        # Search by CNIC or Email
        application = RegistrationApplication.query.filter(
            (RegistrationApplication.cnic == query) | 
            (RegistrationApplication.email == query)
        ).first()
        if application and application.status == 'approved':
            user = User.query.filter_by(email=application.email).first()
    return render_template('track_admission.html', query=query, application=application, user=user)


