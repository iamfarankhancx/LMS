# Import os module for managing system files and path operations
import os
import secrets

# Import Flask class and render_template from flask library
from flask import Flask, abort, flash, jsonify, redirect, render_template, request, session, url_for

# Import LoginManager class from flask_login for user authentication session management
from flask_login import LoginManager, current_user

# Import Config class containing application configuration parameters from config module
from config import Config

# Import db database instance and models from models module
from models import db, User, Department, RegistrationApplication, CertificateVerification, FeeConfiguration

# Import route blueprints from routes package
from routes import auth_bp, admin_bp, student_bp, api_bp
from routes.helpers import csrf_is_valid, csrf_token, is_staff, safe_next


# Function to create and configure Flask application instance
def create_app():
    # Instantiate Flask application instance passing module name
    app = Flask(__name__)

    # Load configuration settings from Config class object
    app.config.from_object(Config)

    # Initialize SQLAlchemy database extension with Flask app instance
    db.init_app(app)

    # Instantiate Flask-Login LoginManager instance
    login_manager = LoginManager()
    # Set default login route endpoint to 'auth.login'
    login_manager.login_view = 'auth.login'
    # Set login flash message category style to 'info'
    login_manager.login_message_category = 'info'
    # Initialize LoginManager with Flask app instance
    login_manager.init_app(app)

    # Define user_loader callback function required by Flask-Login to load user from session
    @login_manager.user_loader
    def load_user(user_id):
        # Query database User model by primary key user_id integer
        return db.session.get(User, int(user_id)) if str(user_id).isdigit() else None

    # Register authentication blueprint with Flask app
    app.register_blueprint(auth_bp)
    # Register admin blueprint with Flask app
    app.register_blueprint(admin_bp)
    # Register student blueprint with Flask app
    app.register_blueprint(student_bp)
    # Register API blueprint with Flask app
    app.register_blueprint(api_bp)

    # Templates use csrf_token() in every form that changes data
    app.jinja_env.globals['csrf_token'] = csrf_token

    # Portal pages get the body class "lms-portal" (see static/css/portal.css)
    portal_endpoints = {
        'student.dashboard', 'student.view_department', 'student.view_course', 'student.take_quiz',
        'student.online_registration', 'student.registration_preview', 'student.certificate_form',
        'student.verify_certificate', 'student.track_admission',
    }

    @app.context_processor
    def portal_flag():
        endpoint = request.endpoint or ''
        return {'is_portal': endpoint in portal_endpoints or endpoint.startswith(('admin.', 'auth.'))}

    @app.before_request
    def protect_forms():
        if request.method in ('POST', 'PUT', 'PATCH', 'DELETE') and not csrf_is_valid():
            message = 'Your session has expired. Please try again.'
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.is_json:
                return jsonify({'success': False, 'error_field': 'username', 'message': message}), 400
            flash(message, 'warning')
            back = request.referrer or ''
            back = back[len(request.host_url) - 1:] if back.startswith(request.host_url) else ''
            return redirect(safe_next(back) or url_for('student.index'))

    # Photos, receipts and study files in static/uploads are private
    @app.before_request
    def protect_uploads():
        if request.endpoint != 'static' or not (request.view_args or {}).get('filename', '').startswith('uploads/'):
            return None
        name = request.view_args['filename'].split('/', 1)[1]
        if is_staff() or name in session.get('shown_files', []):
            return None
        if current_user.is_authenticated:
            own = RegistrationApplication.query.filter(
                RegistrationApplication.email == current_user.email,
                (RegistrationApplication.student_photo == name) | (RegistrationApplication.payment_screenshot == name)
            ).first()
            if own:
                return None
        # The photo of an issued certificate is part of the public verification page
        if CertificateVerification.query.filter_by(photo_filename=name, status='VALID').first():
            return None
        abort(404)

    @app.after_request
    def security_headers(response):
        response.headers.setdefault('X-Content-Type-Options', 'nosniff')
        response.headers.setdefault('X-Frame-Options', 'SAMEORIGIN')
        response.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
        if current_user.is_authenticated and request.endpoint != 'static':
            response.headers['Cache-Control'] = 'no-store'
        return response

    # Register custom error page handlers
    @app.errorhandler(403)
    def forbidden(e):
        flash('Access Denied: You do not have permission to open this page.', 'danger')
        return redirect(url_for('admin.dashboard' if is_staff() else 'student.dashboard'))

    @app.errorhandler(413)
    def file_too_large(e):
        flash('The file is too large. The maximum size is 32 MB.', 'danger')
        return redirect(url_for('admin.dashboard' if is_staff() else 'student.index'))

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        db.session.rollback()
        return render_template('errors/500.html'), 500

    # Ensure application instance upload folder exists on filesystem
    upload_dir = app.config['UPLOAD_FOLDER']
    if not os.path.exists(upload_dir):
        # Create upload directory folder structure
        os.makedirs(upload_dir)

    # Create application instance context to seed initial database contents
    with app.app_context():
        # Execute database table creation and initial seeding routine
        seed_initial_data()

    # Return configured Flask application object instance
    return app


# Function to seed initial university departments, field admins, sample courses and quizzes into SQL database
def seed_initial_data():
    # Create all SQL database tables defined in SQLAlchemy models safely if they do not exist
    try:
        db.create_all()
    except Exception:
        db.session.rollback()

    # Define list of official FUUAST Islamabad Campus Academic Departments
    departments_data = [
        {'code': 'CS_SE', 'name': 'Department of Computer Science & Software Engineering', 'description': 'HEC & NCEAC accredited degree programs in Computer Science, Software Engineering, and Artificial Intelligence with state-of-the-art computing labs, AI clusters, and research centers.', 'icon': 'fa-laptop-code'},
        {'code': 'ENG', 'name': 'Department of Electrical & Computer Engineering', 'description': 'Pakistan Engineering Council (PEC) accredited engineering programs focusing on telecommunications, power systems, electronics, embedded systems, and robotics.', 'icon': 'fa-microchip'},
        {'code': 'BBA', 'name': 'Department of Business Administration', 'description': 'Fostering corporate leadership, strategic management, entrepreneurship, and organizational excellence through modern case studies and corporate linkages.', 'icon': 'fa-briefcase'},
        {'code': 'COMM', 'name': 'Department of Commerce & Accounting', 'description': 'Comprehensive professional education in corporate accounting, financial analysis, commercial banking, forensic auditing, and digital e-commerce channels.', 'icon': 'fa-coins'},
        {'code': 'ECON', 'name': 'Department of Economics', 'description': 'Rigorous grounding in microeconomics, macroeconomic policy, econometrics, international trade, public finance, and economic data science.', 'icon': 'fa-chart-line'},
        {'code': 'PHARM', 'name': 'Department of Pharmacy', 'description': 'Pharmacy Council of Pakistan (PCP) recognized 5-year Doctor of Pharmacy (Pharm-D) professional doctorate with advanced pharmacology and pharmaceutics laboratories.', 'icon': 'fa-prescription-bottle-alt'},
        {'code': 'PHYS', 'name': 'Department of Applied Physics & Electronics', 'description': 'Exploring fundamental and applied physics, semiconductor technologies, quantum physics, optoelectronics, computational physics, and microelectronics.', 'icon': 'fa-atom'},
        {'code': 'MATH', 'name': 'Department of Mathematical Sciences', 'description': 'Excellence in pure and applied mathematics, computational data analysis, differential equations, fluid dynamics, and statistical modeling.', 'icon': 'fa-square-root-variable'},
        {'code': 'ENG_LIT', 'name': 'Department of English', 'description': 'Comprehensive study of English linguistics, classical and modern world literature, discourse analysis, academic rhetoric, and language teaching (ELT/TEFL).', 'icon': 'fa-book-reader'},
        {'code': 'IR', 'name': 'Department of International Relations', 'description': 'In-depth analysis of global diplomacy, foreign policy, geopolitical strategy, international security, conflict resolution, and international law.', 'icon': 'fa-globe-americas'},
        {'code': 'MASSCOMM', 'name': 'Department of Mass Communication', 'description': 'Hands-on media training in print journalism, broadcast television production, digital content creation, investigative reporting, and public relations.', 'icon': 'fa-broadcast-tower'},
        {'code': 'URDU', 'name': 'Department of Urdu', 'description': 'Preserving national linguistic heritage, classical literature, modern poetry, critical research, and lexicography under FUUAST foundational federal charter.', 'icon': 'fa-feather-alt'},
        {'code': 'ISLAM', 'name': 'Department of Islamic Studies', 'description': 'Classical Islamic sciences including Quranic exegesis (Tafseer), Hadith research, Islamic jurisprudence (Fiqh), and contemporary Islamic banking & finance.', 'icon': 'fa-mosque'}
    ]

    # Dictionary mapping department codes to created department objects
    dept_map = {}

    # Loop through each department data dictionary item
    for d_data in departments_data:
        dept = Department.query.filter_by(code=d_data['code']).first()
        if not dept:
            dept = Department(
                code=d_data['code'],
                name=d_data['name'],
                description=d_data['description'],
                icon=d_data['icon']
            )
            db.session.add(dept)
            db.session.flush()
        else:
            # Existing departments keep the values that were edited in the admin panel
            dept.description = dept.description or d_data['description']
            dept.icon = dept.icon or d_data['icon']
        dept_map[d_data['code']] = dept

    # Commit department additions to database
    db.session.commit()

    # Create the first SuperAdmin on a new database. The password comes from the environment variable
    # ADMIN_PASSWORD, or a random one is created and shown once in this window.
    if not User.query.filter_by(role='superadmin').first():
        password = os.environ.get('ADMIN_PASSWORD') or secrets.token_urlsafe(9)
        superadmin = User(
            username='superadmin',
            email='superadmin@fuuastisb.edu.pk',
            full_name='FUUAST Campus Director',
            role='superadmin',
            is_approved=True
        )
        superadmin.set_password(password)
        db.session.add(superadmin)
        db.session.commit()
        if not os.environ.get('ADMIN_PASSWORD'):
            print(f'First start: username superadmin, password {password} (shown only once)')

    # Seed default FeeConfiguration if not exists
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

    # Seed Department Admin accounts
    admin_accounts = [
        {'username': 'cs_admin', 'email': 'csadmin@fuuastisb.edu.pk', 'full_name': 'CS & SE Department Head', 'dept_code': 'CS_SE'},
        {'username': 'eng_admin', 'email': 'engadmin@fuuastisb.edu.pk', 'full_name': 'Electrical Engg Department Head', 'dept_code': 'ENG'},
        {'username': 'bba_admin', 'email': 'bbaadmin@fuuastisb.edu.pk', 'full_name': 'Management Sciences Admin', 'dept_code': 'BBA'},
        {'username': 'pharm_admin', 'email': 'pharmadmin@fuuastisb.edu.pk', 'full_name': 'Pharmacy Faculty Head', 'dept_code': 'PHARM'},
        {'username': 'math_admin', 'email': 'mathadmin@fuuastisb.edu.pk', 'full_name': 'Mathematical Sciences Head', 'dept_code': 'MATH'}
    ]

    for a_data in admin_accounts:
        admin_user = User.query.filter_by(username=a_data['username']).first()
        dept_obj = dept_map.get(a_data['dept_code'])
        if not admin_user and dept_obj:
            admin_user = User(
                username=a_data['username'],
                email=a_data['email'],
                full_name=a_data['full_name'],
                role='admin',
                department_id=dept_obj.id,
                is_approved=True
            )
            # Random password. The SuperAdmin sets the real one in the tab "Admins & Users".
            admin_user.set_password(secrets.token_urlsafe(16))
            db.session.add(admin_user)

    db.session.commit()


# Check if script is executed directly via Python command
if __name__ == '__main__':
    # HOST=0.0.0.0 opens the site for other computers. FLASK_DEBUG=1 is only for development.
    create_app().run(host=os.environ.get('HOST', '127.0.0.1'), port=int(os.environ.get('PORT', '5000')),
                     debug=os.environ.get('FLASK_DEBUG') == '1')
