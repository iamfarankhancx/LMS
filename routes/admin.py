# Import os module for interacting with operating system paths and files
import os

# Import uuid module to generate unique file names for uploaded attachments
import uuid

# Import Werkzeug secure_filename function to sanitize uploaded file names
from werkzeug.utils import secure_filename

# Import render_template, redirect, url_for, flash, request, current_app, jsonify from Flask
from flask import render_template, redirect, url_for, flash, request, current_app, jsonify

# Import login_required and current_user from Flask-Login
from flask_login import login_required, current_user

# Import functools wraps decorator for custom permission protection decorators
from functools import wraps

# Import db database instance and models
from models import db, User, Department, Course, Material, Quiz, Question, QuizResult, Assignment, Submission, RegistrationApplication, CertificateVerification

# Import admin blueprint from routes package
from routes import admin_bp


# Define custom decorator to restrict route access strictly to Admin and SuperAdmin users
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ['admin', 'superadmin']:
            flash('Access denied. Administrator privileges are required to view this page.', 'danger')
            return redirect(url_for('student.dashboard'))
        return f(*args, **kwargs)
    return decorated_function


# Admin Route: Manage Online Course Registration Applications
@admin_bp.route('/admin/applications')
@login_required
@admin_required
def view_applications():
    # Only superadmin can see admission applications desk
    if current_user.role != 'superadmin':
        flash('Access Denied: Only SuperAdmin can manage admission applications.', 'danger')
        return redirect(url_for('admin.dashboard'))

    applications = RegistrationApplication.query.order_by(RegistrationApplication.created_at.desc()).all()
    return render_template('admin/applications.html', applications=applications)


# Admin Route: Approve Application with manual credentials entry
@admin_bp.route('/admin/applications/<int:app_id>/approve', methods=['GET', 'POST'])
@login_required
@admin_required
def approve_application(app_id):
    if current_user.role != 'superadmin':
        flash('Access Denied: Only SuperAdmin can approve applications.', 'danger')
        return redirect(url_for('admin.dashboard'))

    application = RegistrationApplication.query.get_or_404(app_id)
    if application.status == 'approved':
        flash('This application is already approved.', 'warning')
        return redirect(url_for('admin.view_applications'))

    base_username = application.full_name.lower().replace(' ', '_')
    suggested_username = base_username
    counter = 1
    while User.query.filter_by(username=suggested_username).first():
        suggested_username = f"{base_username}_{counter}"
        counter += 1

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if not username or not password:
            flash('Error: Username and Password are required.', 'danger')
            return redirect(url_for('admin.approve_application', app_id=app_id))

        if User.query.filter_by(username=username).first():
            flash(f'Error: Username "{username}" is already taken. Please choose another.', 'danger')
            return render_template('admin/approve_application.html', application=application, suggested_username=username)

        application.status = 'approved'
        db.session.commit()

        existing_user = User.query.filter_by(email=application.email).first()
        if not existing_user:
            new_student = User(
                username=username,
                email=application.email,
                full_name=application.full_name,
                role='student',
                cnic=application.cnic,
                is_approved=True,
                department_id=application.department_id,
                is_fees_paid=False
            )
            new_student.set_password(password)
            db.session.add(new_student)
            db.session.commit()
            flash(f'Application approved and account created successfully! Username: {username}, Password: {password}.', 'success')
        else:
            existing_user.username = username
            existing_user.set_password(password)
            existing_user.role = 'student'
            existing_user.cnic = application.cnic
            existing_user.is_approved = True
            existing_user.department_id = application.department_id
            existing_user.is_fees_paid = existing_user.is_fees_paid if existing_user.is_fees_paid is not None else False
            db.session.commit()
            flash(f'Application approved and existing student account updated! Username: {username}, Password: {password}.', 'success')

        return redirect(url_for('admin.view_applications'))

    return render_template('admin/approve_application.html', application=application, suggested_username=suggested_username)


# Admin Route: Approve or Reject Application
@admin_bp.route('/admin/applications/<int:app_id>/status/<string:new_status>')
@login_required
@admin_required
def update_application_status(app_id, new_status):
    # Only superadmin can manage admission applications status
    if current_user.role != 'superadmin':
        flash('Access Denied: Only SuperAdmin can manage admission applications.', 'danger')
        return redirect(url_for('admin.dashboard'))

    app_rec = RegistrationApplication.query.get_or_404(app_id)

    if new_status in ['approved', 'rejected', 'pending']:
        app_rec.status = new_status
        db.session.commit()

        # If approved, automatically create student user account if it doesn't exist
        if new_status == 'approved':
            existing_user = User.query.filter_by(email=app_rec.email).first()
            if not existing_user:
                # Generate username from name
                base_username = app_rec.full_name.lower().replace(' ', '_')
                username = base_username
                counter = 1
                while User.query.filter_by(username=username).first():
                    username = f"{base_username}_{counter}"
                    counter += 1

                new_student = User(
                    username=username,
                    email=app_rec.email,
                    full_name=app_rec.full_name,
                    role='student',
                    department_id=app_rec.department_id,
                    is_fees_paid=False
                )
                new_student.set_password('student123')
                db.session.add(new_student)
                db.session.commit()
                flash(f'Application approved! Student account created (Username: {username}, Password: student123).', 'success')
            else:
                existing_user.department_id = app_rec.department_id
                existing_user.is_fees_paid = existing_user.is_fees_paid if existing_user.is_fees_paid is not None else False
                db.session.commit()
                flash(f'Application approved! Student account updated with enrolled department: {app_rec.department.name}.', 'success')
        else:
            flash(f'Application marked as {new_status}.', 'warning')

    return redirect(url_for('admin.view_applications'))


# Admin Route: Manage & Issue Certificates
@admin_bp.route('/admin/certificates', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_certificates():
    if current_user.role != 'superadmin':
        flash('Access Denied: Only SuperAdmin can manage certificates.', 'danger')
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        roll_number = request.form.get('roll_number').strip()
        student_name = request.form.get('student_name').strip()
        course_name = request.form.get('course_name').strip()
        department_name = request.form.get('department_name').strip()
        duration = request.form.get('duration', '3 Months').strip()
        grade = request.form.get('grade', 'Grade A').strip()

        # Capture physical-style form fields
        sdw_name = request.form.get('sdw_name', '').strip()
        cnic_no = request.form.get('cnic_no', '').strip()
        whatsapp_no = request.form.get('whatsapp_no', '').strip()
        percentage = request.form.get('percentage', '').strip()
        obtain_marks = request.form.get('obtain_marks', '').strip()
        fees_ready = request.form.get('fees_ready', '').strip()
        fees_received = request.form.get('fees_received', '').strip()

        # Handle student photo upload with size limit check (Max 1MB)
        photo_file = request.files.get('student_photo')
        photo_filename = None
        if photo_file and photo_file.filename:
            # Check file size before saving
            photo_file.seek(0, 2)  # Seek to end
            file_size = photo_file.tell()
            photo_file.seek(0)     # Reset seek pointer
            
            if file_size > 1024 * 1024:  # 1MB
                flash('Error: The uploaded passport photo must be less than 1MB in size.', 'danger')
                return redirect(url_for('admin.manage_certificates'))
                
            ext = os.path.splitext(secure_filename(photo_file.filename))[1]
            photo_filename = f"cert_photo_{uuid.uuid4().hex}{ext}"
            photo_path = os.path.join(current_app.config['UPLOAD_FOLDER'], photo_filename)
            os.makedirs(os.path.dirname(photo_path), exist_ok=True)
            photo_file.save(photo_path)

        # Check if roll number already has this certificate type issued to avoid duplicate conflicts
        certificate_type = request.form.get('certificate_type', 'IVT Institute Certificate').strip()
        existing_cert = CertificateVerification.query.filter_by(roll_number=roll_number, certificate_type=certificate_type).first()
        if existing_cert:
            flash(f'Error: A certificate of category "{certificate_type}" has already been issued for Roll Number "{roll_number}".', 'danger')
            return redirect(url_for('admin.manage_certificates'))

        cert_code = f"CERT-IVT-{uuid.uuid4().hex[:6].upper()}"

        new_cert = CertificateVerification(
            roll_number=roll_number,
            certificate_code=cert_code,
            student_name=student_name,
            course_name=course_name,
            department_name=department_name,
            duration=duration,
            grade=grade,
            sdw_name=sdw_name,
            cnic_no=cnic_no,
            whatsapp_no=whatsapp_no,
            percentage=percentage,
            obtain_marks=obtain_marks,
            fees_ready=fees_ready,
            fees_received=fees_received,
            photo_filename=photo_filename,
            certificate_type=certificate_type,
            status='VALID'
        )
        db.session.add(new_cert)
        db.session.commit()
        flash(f'Certificate issued successfully for Roll No {roll_number} (Code: {cert_code})!', 'success')
        return redirect(url_for('admin.manage_certificates'))

    certificates = CertificateVerification.query.order_by(CertificateVerification.issue_date.desc()).all()
    departments = Department.query.all()
    return render_template('admin/certificates.html', certificates=certificates, departments=departments)


@admin_bp.route('/admin/certificates/<int:cert_id>/approve', methods=['GET', 'POST'])
@login_required
@admin_required
def approve_certificate(cert_id):
    if current_user.role != 'superadmin':
        flash('Access Denied: Only SuperAdmin can approve certificates.', 'danger')
        return redirect(url_for('admin.dashboard'))

    cert = CertificateVerification.query.get_or_404(cert_id)
    
    if request.method == 'POST':
        cert.percentage = request.form.get('percentage', '').strip()
        cert.obtain_marks = request.form.get('obtain_marks', '').strip()
        cert.grade = request.form.get('grade', '').strip()
        cert.fees_ready = request.form.get('fees_ready', '').strip()
        cert.fees_received = request.form.get('fees_received', '').strip()
        cert.status = 'VALID'
        
        db.session.commit()
        flash(f'Certificate for {cert.student_name} (Roll No: {cert.roll_number}) approved and issued successfully!', 'success')
        return redirect(url_for('admin.manage_certificates'))
        
    return render_template('admin/approve_certificate.html', certificate=cert)


@admin_bp.route('/admin/certificates/<int:cert_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_certificate(cert_id):
    if current_user.role != 'superadmin':
        flash('Access Denied: Only SuperAdmin can delete certificates.', 'danger')
        return redirect(url_for('admin.dashboard'))

    cert = CertificateVerification.query.get_or_404(cert_id)
    name = cert.student_name
    roll = cert.roll_number
    
    db.session.delete(cert)
    db.session.commit()
    
    flash(f'Certificate request for {name} (Roll No: {roll}) has been deleted/rejected.', 'warning')
    return redirect(url_for('admin.manage_certificates'))



# Helper function to check if an uploaded file filename has an allowed extension
def allowed_file(filename):
    # Check if filename contains a dot extension separator
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


# Define route handler for Department Admin Dashboard at URL endpoint '/admin/dashboard'
@admin_bp.route('/admin/dashboard')
# Require authenticated user session
@login_required
# Enforce admin permission decorator
@admin_required
def dashboard():
    # SuperAdmin sees everything, manages fees, users, and registrations
    if current_user.role == 'superadmin':
        # Retrieve all department records from SQL database
        departments = Department.query.all()
        # Retrieve all course records from database ordered by department
        courses = Course.query.order_by(Course.department_id.asc(), Course.id.asc()).all()
        # Retrieve all uploaded study materials (PDFs/PPTs)
        materials = Material.query.all()
        # Retrieve all generated quizzes
        quizzes = Quiz.query.all()
        # Retrieve all assignments
        assignments = Assignment.query.all()
        # Retrieve all quiz results
        quiz_results = QuizResult.query.order_by(QuizResult.attempted_at.desc()).all()
        # Retrieve all registered admin users
        admin_users = User.query.filter_by(role='admin').all()
        # Retrieve all registered users for SuperAdmin to manage
        all_users = User.query.all()
        pending_students = [u for u in all_users if u.role == 'student' and not u.is_approved]

        # Retrieve all student registration applications
        applications = RegistrationApplication.query.order_by(RegistrationApplication.created_at.desc()).all()
        new_apps = [app for app in applications if app.status == 'pending']
        approved_apps = [app for app in applications if app.status == 'approved']
        
        # Retrieve all certificates
        certificates = CertificateVerification.query.order_by(CertificateVerification.issue_date.desc()).all()
        pending_certs = [cert for cert in certificates if cert.status == 'pending']

        # Load global settings from FeeConfiguration model
        from models import FeeConfiguration
        fee_config = FeeConfiguration.query.first()
        if not fee_config:
            fee_config = FeeConfiguration(
                base_admission_fee=2000,
                institute_certificate_fee=1500,
                government_certificate_fee=2500,
                international_certificate_fee=5000,
                max_installments=3,
                installment_surcharge_percent=10,
                apply_surcharge=True
            )
            db.session.add(fee_config)
            db.session.commit()

        user_fee_status = {u.email.lower(): u.is_fees_paid for u in all_users if u.email}

        # Render admin dashboard view with complete institute data overview
        return render_template('admin/dashboard.html',
                               is_superadmin=True,
                               departments=departments,
                               courses=courses,
                               materials=materials,
                               quizzes=quizzes,
                               assignments=assignments,
                               quiz_results=quiz_results,
                               admin_users=admin_users,
                               all_users=all_users,
                               pending_students=pending_students,
                               applications=applications,
                               new_apps=new_apps,
                               approved_apps=approved_apps,
                               certificates=certificates,
                               pending_certs=pending_certs,
                               fee_config=fee_config,
                               admission_fee=fee_config.base_admission_fee,
                               user_fee_status=user_fee_status,
                               active_department=None)

    # For Department Admins, retrieve their assigned department ID
    dept_id = current_user.department_id

    # If department admin has no assigned department ID yet
    if not dept_id:
        # Display warning message requesting SuperAdmin configuration
        flash('You have not been assigned to an institute department yet. Please contact SuperAdmin.', 'warning')
        # Render admin dashboard with empty records list
        return render_template('admin/dashboard.html',
                               is_superadmin=False,
                               departments=[],
                               courses=[],
                               materials=[],
                               quizzes=[],
                               quiz_results=[],
                               active_department=None)

    # Fetch assigned department record from database using department ID
    department = Department.query.get_or_404(dept_id)
    # Fetch courses belonging strictly to this admin's assigned department
    courses = Course.query.filter_by(department_id=dept_id).all()
    # Fetch study materials (PDFs/PPTs) belonging to this department
    materials = Material.query.filter_by(department_id=dept_id).all()
    # Fetch quizzes created under this department
    quizzes = Quiz.query.filter_by(department_id=dept_id).all()
    # Fetch assignments created under this department
    assignments = Assignment.query.filter_by(department_id=dept_id).all()
    # Fetch student quiz results in this department
    quiz_results = QuizResult.query.join(Quiz).filter(Quiz.department_id == dept_id).order_by(QuizResult.attempted_at.desc()).all()

    # Render department admin dashboard template with field-specific data
    return render_template('admin/dashboard.html',
                           is_superadmin=False,
                           active_department=department,
                           courses=courses,
                           materials=materials,
                           quizzes=quizzes,
                           assignments=assignments,
                           quiz_results=quiz_results)


# Define route handler for creating a new course in admin's field at '/admin/course/create'
@admin_bp.route('/admin/course/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_course():
    # All admins can create courses
    if current_user.role not in ['admin', 'superadmin']:
        flash('Access Denied: Only SuperAdmin can create new courses.', 'danger')
        return redirect(url_for('admin.dashboard'))

    # Determine admin's department ID
    dept_id = current_user.department_id

    # Check if request method is HTTP POST form submission
    if request.method == 'POST':
        # Retrieve course details from submitted form
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        fee = request.form.get('fee', type=int) or 15000
        registration_fee = request.form.get('registration_fee', type=int) or 2000
        duration = request.form.get('duration', '').strip() or '3 Months'
        outline = request.form.get('outline', '').strip()
        selected_dept_id = request.form.get('department_id', type=int) or dept_id

        # Validate that course title and department ID exist
        if not title or not selected_dept_id:
            flash('Course title and department selection are required.', 'danger')
            return redirect(url_for('admin.create_course', next=request.args.get('next')))

        # Instantiate new Course database model record
        new_course = Course(
            title=title,
            description=description,
            fee=fee,
            registration_fee=registration_fee,
            duration=duration,
            outline=outline,
            department_id=selected_dept_id,
            created_by_id=current_user.id
        )

        # Add new course to current database transaction session
        db.session.add(new_course)
        # Commit database transaction session to persist course in database
        db.session.commit()

        # Display success message to admin user
        flash(f'Course "{title}" created successfully in your department field!', 'success')
        
        # Redirect back to next page if specified, otherwise dashboard
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        # Redirect admin back to admin dashboard page
        return redirect(url_for('admin.dashboard'))

    # Retrieve department list for dropdown options
    departments = Department.query.all() if current_user.role in ['admin', 'superadmin'] else []
    # Fetch admin's assigned department object
    assigned_dept = Department.query.get(dept_id) if dept_id else None

    # Render course creation HTML template
    return render_template('admin/create_course.html', departments=departments, assigned_dept=assigned_dept)


# Define route handler for editing a course at '/admin/course/<int:course_id>/edit'
@admin_bp.route('/admin/course/<int:course_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_course(course_id):
    course = Course.query.get_or_404(course_id)
    if current_user.role != 'superadmin' and current_user.department_id != course.department_id:
        flash('Access Denied: You can only edit course details for your assigned department.', 'danger')
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        fee = request.form.get('fee', type=int) or 15000
        registration_fee = request.form.get('registration_fee', type=int) or 2000
        duration = request.form.get('duration', '').strip() or '3 Months'
        outline = request.form.get('outline', '').strip()
        selected_dept_id = request.form.get('department_id', type=int) or course.department_id

        if not title:
            flash('Course title is required.', 'danger')
            return redirect(url_for('admin.edit_course', course_id=course.id))

        course.title = title
        course.description = description
        course.fee = fee
        course.registration_fee = registration_fee
        course.duration = duration
        course.outline = outline
        if current_user.role == 'superadmin':
            course.department_id = selected_dept_id

        db.session.commit()
        flash(f'Course "{title}" updated successfully!', 'success')
        return redirect(url_for('admin.dashboard'))

    departments = Department.query.all() if current_user.role == 'superadmin' else []
    return render_template('admin/edit_course.html', course=course, departments=departments)


# Define route handler for deleting a course at '/admin/course/<int:course_id>/delete'
@admin_bp.route('/admin/course/<int:course_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_course(course_id):
    course = Course.query.get_or_404(course_id)
    if current_user.role != 'superadmin' and current_user.department_id != course.department_id:
        flash('Access Denied: You can only delete courses in your assigned department.', 'danger')
        return redirect(url_for('admin.dashboard'))

    title = course.title
    # Clean up associated materials, quizzes, and assignments
    Material.query.filter_by(course_id=course.id).delete()
    Quiz.query.filter_by(course_id=course.id).delete()
    Assignment.query.filter_by(course_id=course.id).delete()

    db.session.delete(course)
    db.session.commit()
    flash(f'Course "{title}" deleted successfully from catalog.', 'warning')
    return redirect(url_for('admin.dashboard'))



# Define route handler for uploading study attachments (PDF/PPT) at '/admin/material/upload'
@admin_bp.route('/admin/material/upload', methods=['GET', 'POST'])
@login_required
@admin_required
def upload_material():
    # Determine admin's department ID
    dept_id = current_user.department_id

    # Check if incoming request method is HTTP POST
    if request.method == 'POST':
        # Retrieve material title from submitted form
        title = request.form.get('title', '').strip()
        # Retrieve material description from form
        description = request.form.get('description', '').strip()
        # Retrieve selected course ID from form dropdown
        course_id = request.form.get('course_id', type=int)

        # Validate that course ID and title are provided
        if not title or not course_id:
            flash('Title and Course selection are required.', 'danger')
            return redirect(url_for('admin.upload_material'))

        # Fetch course to identify department ID
        course = Course.query.get_or_404(course_id)

        # Department boundary check
        if current_user.role != 'superadmin' and course.department_id != dept_id:
            flash('Access Denied: You can only upload materials to your own department\'s courses.', 'danger')
            return redirect(url_for('admin.upload_material'))

        # Check if file object was submitted in request files dictionary
        if 'file' not in request.files:
            flash('No file attachment uploaded. Please select a file.', 'danger')
            return redirect(url_for('admin.upload_material'))

        # Retrieve file object from request files dictionary
        file = request.files['file']

        # Check if user selected an empty file without filename
        if file.filename == '':
            flash('No selected file. Please choose a PDF, PPT, or document file.', 'danger')
            return redirect(url_for('admin.upload_material'))

        # Validate file extension against allowed format whitelist (pdf, ppt, pptx, doc, docx)
        if file and allowed_file(file.filename):
            original_filename = secure_filename(file.filename)
            file_ext = original_filename.rsplit('.', 1)[1].lower()
            stored_filename = f"{uuid.uuid4().hex}_{original_filename}"

            upload_dir = current_app.config['UPLOAD_FOLDER']
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir)

            file_path = os.path.join(upload_dir, stored_filename)
            file.save(file_path)

            # Instantiate new Material model record with file metadata
            new_material = Material(
                title=title,
                description=description,
                original_filename=original_filename,
                stored_filename=stored_filename,
                file_type=file_ext,
                course_id=course.id,
                department_id=course.department_id,
                uploaded_by_id=current_user.id
            )

            # Add material record to SQLAlchemy session
            db.session.add(new_material)
            db.session.commit()

            # Display success message to admin user
            flash(f'File "{original_filename}" uploaded successfully for student downloads!', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid file type! Only PDF, PPT, PPTX, DOC, and DOCX files are allowed.', 'danger')
            return redirect(url_for('admin.upload_material'))

    # For GET request, fetch courses available to this department admin
    if current_user.role == 'superadmin':
        courses = Course.query.all()
    else:
        courses = Course.query.filter_by(department_id=dept_id).all()

    preselected_course_id = request.args.get('course_id', type=int)
    # Render attachment upload HTML template page
    return render_template('admin/upload_material.html', courses=courses, preselected_course_id=preselected_course_id)


# Admin Route: Delete Material (PDF/Word/PPT) at '/admin/material/<int:material_id>/delete'
@admin_bp.route('/admin/material/<int:material_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_material(material_id):
    material = Material.query.get_or_404(material_id)
    
    # Enforce boundary: department admins can only delete materials in their own department
    if current_user.role != 'superadmin' and current_user.department_id != material.department_id:
        flash('Access Denied: You do not have permission to delete this material.', 'danger')
        return redirect(url_for('admin.dashboard'))

    # Delete physical file from uploads folder if it exists
    upload_folder = current_app.config['UPLOAD_FOLDER']
    file_path = os.path.join(upload_folder, material.stored_filename)
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except OSError as e:
            print(f"Error removing physical file: {e}")

    db.session.delete(material)
    db.session.commit()
    flash(f'Material "{material.title}" deleted successfully!', 'success')
    return redirect(url_for('admin.dashboard'))


# Define route handler for creating a new Quiz and adding questions at '/admin/quiz/create'
@admin_bp.route('/admin/quiz/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_quiz():
    if current_user.role == 'superadmin':
        flash('Access Denied: SuperAdmin can only view quizzes and results.', 'danger')
        return redirect(url_for('admin.dashboard'))
    # Determine admin's assigned department ID
    dept_id = current_user.department_id

    # Check if request method is HTTP POST form submission
    if request.method == 'POST':
        # Retrieve quiz title from form
        title = request.form.get('title', '').strip()
        # Retrieve quiz description from form
        description = request.form.get('description', '').strip()
        # Retrieve quiz time limit in minutes
        time_limit = request.form.get('time_limit_mins', type=int) or 15
        # Retrieve selected course ID
        course_id = request.form.get('course_id', type=int)

        # Validate that title and course selection exist
        if not title or not course_id:
            # Display error message
            flash('Quiz title and course selection are required.', 'danger')
            # Redirect back to quiz creation page
            return redirect(url_for('admin.create_quiz'))

        # Fetch course to identify department ID
        course = Course.query.get_or_404(course_id)

        # Department boundary check
        if current_user.role != 'superadmin' and course.department_id != dept_id:
            flash('Access Denied: You can only create quizzes for courses in your own department.', 'danger')
            return redirect(url_for('admin.create_quiz'))

        # Instantiate new Quiz database model record
        new_quiz = Quiz(
            title=title,
            description=description,
            time_limit_mins=time_limit,
            course_id=course.id,
            department_id=course.department_id,
            created_by_id=current_user.id
        )

        # Add quiz record to SQLAlchemy database session
        db.session.add(new_quiz)
        # Flush session to generate primary key ID for new_quiz
        db.session.flush()

        # Parse submitted questions form dynamic fields (question_1, opt_a_1, etc.)
        q_index = 1
        # Loop through questions submitted in form payload
        while f'question_{q_index}' in request.form:
            # Extract question text string
            q_text = request.form.get(f'question_{q_index}', '').strip()
            # Extract option A choice
            opt_a = request.form.get(f'opt_a_{q_index}', '').strip()
            # Extract option B choice
            opt_b = request.form.get(f'opt_b_{q_index}', '').strip()
            # Extract option C choice
            opt_c = request.form.get(f'opt_c_{q_index}', '').strip()
            # Extract option D choice
            opt_d = request.form.get(f'opt_d_{q_index}', '').strip()
            # Extract correct answer key choice ('A', 'B', 'C', or 'D')
            correct = request.form.get(f'correct_{q_index}', 'A').strip().upper()

            # Ensure question text and choices are non-empty
            if q_text and opt_a and (correct in ['S', 'F'] or (opt_b and opt_c and opt_d)):
                # Instantiate new Question model record for current quiz
                question = Question(
                    quiz_id=new_quiz.id,
                    question_text=q_text,
                    option_a=opt_a,
                    option_b=opt_b if correct not in ['S', 'F'] else "",
                    option_c=opt_c if correct not in ['S', 'F'] else "",
                    option_d=opt_d if correct not in ['S', 'F'] else "",
                    correct_option=correct,
                    marks=1
                )
                # Add question to database session
                db.session.add(question)

            # Increment question index counter for next iteration
            q_index += 1

        # Commit transaction session to persist quiz and all questions into database
        db.session.commit()

        # Display success message to admin user
        flash(f'Quiz "{title}" created with questions for your department!', 'success')
        # Redirect admin to admin dashboard page
        return redirect(url_for('admin.dashboard'))

    # Fetch courses for dropdown list
    courses = Course.query.all() if current_user.role == 'superadmin' else Course.query.filter_by(department_id=dept_id).all()
    
    preselected_course_id = request.args.get('course_id', type=int)

    # Render quiz creation HTML template page
    return render_template('admin/create_quiz.html', courses=courses, preselected_course_id=preselected_course_id)


# Admin Route: Edit Quiz at '/admin/quiz/<int:quiz_id>/edit'
@admin_bp.route('/admin/quiz/<int:quiz_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_quiz(quiz_id):
    if current_user.role == 'superadmin':
        flash('Access Denied: SuperAdmin can only view quizzes and results.', 'danger')
        return redirect(url_for('admin.dashboard'))
    # Fetch quiz object
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Enforce boundary: department admins can only edit quizzes in their own department
    if current_user.role != 'superadmin' and current_user.department_id != quiz.department_id:
        flash('Access Denied: You do not have permission to edit this quiz.', 'danger')
        return redirect(url_for('admin.dashboard'))

    # Check if request method is HTTP POST form submission
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        time_limit = request.form.get('time_limit_mins', type=int) or 15
        course_id = request.form.get('course_id', type=int)

        if not title or not course_id:
            flash('Quiz title and course selection are required.', 'danger')
            return redirect(url_for('admin.edit_quiz', quiz_id=quiz.id))

        # Fetch course to identify department ID
        course = Course.query.get_or_404(course_id)

        # Update quiz fields
        quiz.title = title
        quiz.description = description
        quiz.time_limit_mins = time_limit
        quiz.course_id = course.id
        quiz.department_id = course.department_id

        # Delete all existing questions for this quiz to do a clean overwrite
        Question.query.filter_by(quiz_id=quiz.id).delete()

        # Parse and insert updated questions from form payload
        q_index = 1
        while f'question_{q_index}' in request.form:
            q_text = request.form.get(f'question_{q_index}', '').strip()
            opt_a = request.form.get(f'opt_a_{q_index}', '').strip()
            opt_b = request.form.get(f'opt_b_{q_index}', '').strip()
            opt_c = request.form.get(f'opt_c_{q_index}', '').strip()
            opt_d = request.form.get(f'opt_d_{q_index}', '').strip()
            correct = request.form.get(f'correct_{q_index}', 'A').strip().upper()

            if q_text and opt_a and (correct in ['S', 'F'] or (opt_b and opt_c and opt_d)):
                question = Question(
                    quiz_id=quiz.id,
                    question_text=q_text,
                    option_a=opt_a,
                    option_b=opt_b if correct not in ['S', 'F'] else "",
                    option_c=opt_c if correct not in ['S', 'F'] else "",
                    option_d=opt_d if correct not in ['S', 'F'] else "",
                    correct_option=correct,
                    marks=1
                )
                db.session.add(question)

            q_index += 1

        db.session.commit()
        flash(f'Quiz "{title}" changes saved and published successfully!', 'success')
        return redirect(url_for('admin.dashboard'))

    # Retrieve courses dropdown list
    courses = Course.query.all() if current_user.role == 'superadmin' else Course.query.filter_by(department_id=current_user.department_id).all()

    return render_template('admin/edit_quiz.html', quiz=quiz, courses=courses)


# Admin Route: Delete Quiz at '/admin/quiz/<int:quiz_id>/delete'
@admin_bp.route('/admin/quiz/<int:quiz_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_quiz(quiz_id):
    if current_user.role == 'superadmin':
        flash('Access Denied: SuperAdmin can only view quizzes and results.', 'danger')
        return redirect(url_for('admin.dashboard'))
    # Fetch quiz object
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Enforce boundary: department admins can only delete quizzes in their own department
    if current_user.role != 'superadmin' and current_user.department_id != quiz.department_id:
        flash('Access Denied: You do not have permission to delete this quiz.', 'danger')
        return redirect(url_for('admin.dashboard'))

    title = quiz.title
    db.session.delete(quiz)
    db.session.commit()

    flash(f'Quiz "{title}" deleted successfully.', 'warning')
    return redirect(url_for('admin.dashboard'))


# Admin Route: View Quiz Details & Questions (Read-Only for SuperAdmin & Admins)
@admin_bp.route('/admin/quiz/<int:quiz_id>/view')
@login_required
@admin_required
def view_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz.id).all()
    results = QuizResult.query.filter_by(quiz_id=quiz.id).order_by(QuizResult.attempted_at.desc()).all()
    
    return render_template('admin/view_quiz.html', quiz=quiz, questions=questions, results=results, is_superadmin=(current_user.role == 'superadmin'))


# Admin Route: View Assignment Details & Submissions (Read-Only for SuperAdmin & Admins)
@admin_bp.route('/admin/assignment/<int:assignment_id>/view')
@login_required
@admin_required
def view_assignment(assignment_id):
    assignment = Assignment.query.get_or_404(assignment_id)
    submissions = Submission.query.filter_by(assignment_id=assignment.id).order_by(Submission.submitted_at.desc()).all()
    
    return render_template('admin/view_assignment.html', assignment=assignment, submissions=submissions, is_superadmin=(current_user.role == 'superadmin'))


# Admin Route: Create Assignment at '/admin/assignment/create'
@admin_bp.route('/admin/assignment/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_assignment():
    if current_user.role == 'superadmin':
        flash('Access Denied: SuperAdmin can only view assignments and submissions.', 'danger')
        return redirect(url_for('admin.dashboard'))
    from datetime import datetime
    dept_id = current_user.department_id

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        due_date_str = request.form.get('due_date', '').strip()
        course_id = request.form.get('course_id', type=int)

        if not title or not course_id or not description:
            flash('Assignment title, course selection, and description are required.', 'danger')
            return redirect(url_for('admin.create_assignment'))

        course = Course.query.get_or_404(course_id)

        if current_user.role != 'superadmin' and course.department_id != current_user.department_id:
            flash('Access Denied: You can only create assignments for courses in your own department.', 'danger')
            return redirect(url_for('admin.create_assignment'))
        
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d')
            except ValueError:
                pass

        new_assignment = Assignment(
            title=title,
            description=description,
            due_date=due_date,
            course_id=course.id,
            department_id=course.department_id,
            created_by_id=current_user.id
        )

        db.session.add(new_assignment)
        db.session.commit()

        flash(f'Assignment "{title}" assigned successfully!', 'success')
        return redirect(url_for('admin.dashboard'))

    # Fetch courses for dropdown list
    courses = Course.query.all() if current_user.role == 'superadmin' else Course.query.filter_by(department_id=dept_id).all()
    
    preselected_course_id = request.args.get('course_id', type=int)

    return render_template('admin/create_assignment.html', courses=courses, preselected_course_id=preselected_course_id)


# Admin Route: Edit Assignment at '/admin/assignment/<int:assignment_id>/edit'
@admin_bp.route('/admin/assignment/<int:assignment_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_assignment(assignment_id):
    if current_user.role == 'superadmin':
        flash('Access Denied: SuperAdmin can only view assignments and submissions.', 'danger')
        return redirect(url_for('admin.dashboard'))
    from datetime import datetime
    assignment = Assignment.query.get_or_404(assignment_id)
    
    # Enforce boundary: department admins can only edit assignments in their own department
    if current_user.role != 'superadmin' and current_user.department_id != assignment.department_id:
        flash('Access Denied: You do not have permission to edit this assignment.', 'danger')
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        due_date_str = request.form.get('due_date', '').strip()
        course_id = request.form.get('course_id', type=int)

        if not title or not course_id or not description:
            flash('Assignment title, course selection, and description are required.', 'danger')
            return redirect(url_for('admin.edit_assignment', assignment_id=assignment.id))

        course = Course.query.get_or_404(course_id)
        
        # Department boundary check for POST
        if current_user.role != 'superadmin' and course.department_id != current_user.department_id:
            flash('Access Denied: You can only select courses belonging to your department.', 'danger')
            return redirect(url_for('admin.edit_assignment', assignment_id=assignment.id))

        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d')
            except ValueError:
                pass

        assignment.title = title
        assignment.description = description
        assignment.due_date = due_date
        assignment.course_id = course.id
        assignment.department_id = course.department_id
        
        db.session.commit()
        flash(f'Assignment "{title}" updated successfully!', 'success')
        return redirect(url_for('admin.dashboard'))

    # Fetch courses based on user role
    courses = Course.query.all() if current_user.role == 'superadmin' else Course.query.filter_by(department_id=current_user.department_id).all()
    
    return render_template('admin/edit_assignment.html', assignment=assignment, courses=courses)


# Admin Route: Delete Assignment at '/admin/assignment/<int:assignment_id>/delete'
@admin_bp.route('/admin/assignment/<int:assignment_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_assignment(assignment_id):
    if current_user.role == 'superadmin':
        flash('Access Denied: SuperAdmin can only view assignments and submissions.', 'danger')
        return redirect(url_for('admin.dashboard'))
    assignment = Assignment.query.get_or_404(assignment_id)
    
    # Enforce boundary: department admins can only delete assignments in their own department
    if current_user.role != 'superadmin' and current_user.department_id != assignment.department_id:
        flash('Access Denied: You do not have permission to delete this assignment.', 'danger')
        return redirect(url_for('admin.dashboard'))
        
    db.session.delete(assignment)
    db.session.commit()
    
    flash(f'Assignment "{assignment.title}" deleted successfully!', 'success')
    return redirect(url_for('admin.dashboard'))


# Admin Route: View and Manage Registered Students at '/admin/students'
@admin_bp.route('/admin/students')
@login_required
@admin_required
def view_students():
    if current_user.role == 'superadmin':
        students = User.query.filter_by(role='student', is_approved=True).all()
        pending_students = User.query.filter_by(role='student', is_approved=False).all()
    else:
        students = User.query.filter_by(role='student', department_id=current_user.department_id, is_approved=True).all()
        pending_students = User.query.filter_by(role='student', is_approved=False).all()
        
    departments = Department.query.all()
    return render_template('admin/students.html', students=students, pending_students=pending_students, departments=departments)


# Admin Route: Approve Student Account
@admin_bp.route('/admin/students/<int:student_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_student(student_id):
    student = User.query.get_or_404(student_id)
    student.is_approved = True
    db.session.commit()
    flash(f'Student account for {student.full_name} has been approved successfully!', 'success')
    return redirect(request.referrer or url_for('admin.view_students'))


# Admin Route: Update Student Department (Change Enrollment)
@admin_bp.route('/admin/students/<int:student_id>/enroll', methods=['POST'])
@login_required
@admin_required
def enroll_student(student_id):
    student = User.query.get_or_404(student_id)
    dept_id = request.form.get('department_id', type=int)
    
    # Enforce department admin boundary
    if current_user.role == 'admin' and current_user.department_id != dept_id:
        flash('Access Denied: You can only enroll students in your own department.', 'danger')
        return redirect(url_for('admin.view_students'))
        
    student.department_id = dept_id
    db.session.commit()
    flash(f'Student {student.full_name} enrollment updated successfully!', 'success')
    return redirect(url_for('admin.view_students'))


# Admin Route: Create Department at '/admin/department/create'
@admin_bp.route('/admin/department/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_department():
    if current_user.role != 'superadmin':
        flash('Access Denied: Only SuperAdmin can add new departments.', 'danger')
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        code = request.form.get('code', '').strip().upper()

        if not name or not code:
            flash('Department name and code are required.', 'danger')
            return redirect(url_for('admin.create_department'))

        # Check if department with code already exists
        existing_dept = Department.query.filter_by(code=code).first()
        if existing_dept:
            flash(f'Error: Department with code "{code}" already exists.', 'danger')
            return redirect(url_for('admin.create_department'))

        new_dept = Department(name=name, code=code)
        db.session.add(new_dept)
        db.session.commit()

        flash(f'Department "{name}" created successfully!', 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/create_department.html')


# Super Admin Route: Update Global Admission Fee & Installment settings
@admin_bp.route('/admin/settings/update', methods=['POST'])
@login_required
@admin_required
def update_settings():
    if current_user.role != 'superadmin':
        flash('Access Denied: Only SuperAdmin can modify global fee settings.', 'danger')
        return redirect(url_for('admin.dashboard'))
        
    from models import FeeConfiguration
    fee_config = FeeConfiguration.query.first()
    if not fee_config:
        fee_config = FeeConfiguration()
        db.session.add(fee_config)
        
    admission_fee = request.form.get('admission_fee', type=int)
    institute_certificate_fee = request.form.get('institute_certificate_fee', type=int)
    government_certificate_fee = request.form.get('government_certificate_fee', type=int)
    international_certificate_fee = request.form.get('international_certificate_fee', type=int)
    max_installments = request.form.get('max_installments', type=int)
    surcharge_percent = request.form.get('installment_surcharge_percent', type=int)
    apply_surcharge = 'apply_surcharge' in request.form
    
    if admission_fee is not None:
        fee_config.base_admission_fee = admission_fee
    if institute_certificate_fee is not None:
        fee_config.institute_certificate_fee = institute_certificate_fee
    if government_certificate_fee is not None:
        fee_config.government_certificate_fee = government_certificate_fee
    if international_certificate_fee is not None:
        fee_config.international_certificate_fee = international_certificate_fee
    if max_installments is not None:
        fee_config.max_installments = max_installments
    if surcharge_percent is not None:
        fee_config.installment_surcharge_percent = surcharge_percent
    fee_config.apply_surcharge = apply_surcharge
    
    db.session.commit()
    flash('Global Fees & Installment Settings updated successfully!', 'success')
    return redirect(url_for('admin.dashboard'))


# Super Admin Route: Update Course Tuition Fee
@admin_bp.route('/admin/courses/<int:course_id>/update-fee', methods=['POST'])
@login_required
@admin_required
def update_course_fee(course_id):
    if current_user.role != 'superadmin':
        flash('Access Denied: Only SuperAdmin can modify course fees.', 'danger')
        return redirect(url_for('admin.dashboard'))
        
    course = Course.query.get_or_404(course_id)
    new_fee = request.form.get('fee', type=int)
    if new_fee is not None:
        course.fee = new_fee
        db.session.commit()
        flash(f'Tuition Fee for course "{course.title}" updated to Rs. {new_fee:,} successfully!', 'success')
    else:
        flash('Invalid fee amount.', 'danger')
        
    return redirect(url_for('admin.dashboard'))


# Super Admin Route: Record student fee payment (pay installment or update fee balance)
@admin_bp.route('/admin/student-fees/<int:app_id>/pay', methods=['POST'])
@login_required
@admin_required
def record_student_payment(app_id):
    is_ajax = (request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.is_json)
    
    if current_user.role != 'superadmin':
        if is_ajax:
            return jsonify({'success': False, 'message': 'Access Denied: Only SuperAdmin can manage fee payments.'}), 403
        flash('Access Denied: Only SuperAdmin can manage fee payments.', 'danger')
        return redirect(url_for('admin.dashboard'))
        
    app_rec = RegistrationApplication.query.get_or_404(app_id)
    pay_amount = request.form.get('pay_amount', type=int) or (request.json.get('pay_amount', type=int) if request.is_json else 0)
    
    if pay_amount is not None and pay_amount > 0:
        if pay_amount > app_rec.balance_fee:
            msg = f'Error: Payment amount (Rs. {pay_amount:,}) exceeds the outstanding balance (Rs. {app_rec.balance_fee:,}).'
            if is_ajax:
                return jsonify({'success': False, 'message': msg}), 400
            flash(msg, 'danger')
        else:
            app_rec.advance_fee += pay_amount
            app_rec.balance_fee -= pay_amount
            if app_rec.balance_fee <= 0:
                app_rec.balance_fee = 0
                app_rec.payment_status = 'paid'
            
            student_user = User.query.filter_by(email=app_rec.email).first()
            if student_user:
                student_user.is_fees_paid = True
                
            db.session.commit()
            
            msg = f'Payment of Rs. {pay_amount:,} recorded successfully for {app_rec.full_name}.'
            if is_ajax:
                total_fee = (app_rec.admission_fee or 0) + (app_rec.course_fee or 0)
                status_text = "PAID" if (app_rec.balance_fee == 0 or app_rec.advance_fee >= total_fee) else ("PARTIALLY PAID" if app_rec.advance_fee > 0 else "UNPAID")
                status_class = "bg-success-subtle text-success" if status_text == "PAID" else ("bg-warning-subtle text-warning" if status_text == "PARTIALLY PAID" else "bg-danger-subtle text-danger")
                
                return jsonify({
                    'success': True,
                    'message': msg,
                    'app_id': app_rec.id,
                    'advance_fee': app_rec.advance_fee,
                    'balance_fee': app_rec.balance_fee,
                    'total_fee': total_fee,
                    'status_text': status_text,
                    'status_class': status_class,
                    'is_fully_paid': (app_rec.balance_fee <= 0)
                })
                
            flash(msg, 'success')
    else:
        msg = 'Invalid payment amount.'
        if is_ajax:
            return jsonify({'success': False, 'message': msg}), 400
        flash(msg, 'danger')
        
    return redirect(url_for('admin.dashboard'))


# SuperAdmin Route: Reset any user/admin password
@admin_bp.route('/admin/users/<int:user_id>/reset-password', methods=['POST'])
@login_required
@admin_required
def reset_user_password(user_id):
    if current_user.role != 'superadmin':
        flash('Access Denied: Only SuperAdmin can reset user passwords.', 'danger')
        return redirect(url_for('admin.dashboard'))
        
    user = User.query.get_or_404(user_id)
    new_password = request.form.get('new_password', '').strip()
    
    if not new_password:
        flash('Password cannot be empty.', 'danger')
        return redirect(url_for('admin.dashboard'))
        
    user.set_password(new_password)
    db.session.commit()
    
    flash(f"Password for user '{user.username}' reset successfully!", 'success')
    return redirect(url_for('admin.dashboard'))


# SuperAdmin Route: Verify student payment receipt slip and unlock dashboard access
@admin_bp.route('/admin/student-fees/<int:app_id>/verify-receipt', methods=['POST'])
@login_required
@admin_required
def verify_receipt(app_id):
    if current_user.role != 'superadmin':
        flash('Access Denied: Only SuperAdmin can verify payment receipts.', 'danger')
        return redirect(url_for('admin.dashboard'))
        
    app_rec = RegistrationApplication.query.get_or_404(app_id)
    student_user = User.query.filter_by(email=app_rec.email).first()
    
    if student_user:
        student_user.is_fees_paid = True
        db.session.commit()
        flash(f"Payment receipt verified and fee marked as paid successfully for {app_rec.full_name}!", "success")
    else:
        flash(f"Error: Student user account not found for email {app_rec.email}.", "danger")
        
    return redirect(url_for('admin.dashboard'))

