# Import os module for managing system files and path operations
import os

# Import Flask class and render_template from flask library
from flask import Flask, render_template

# Import LoginManager class from flask_login for user authentication session management
from flask_login import LoginManager

# Import Config class containing application configuration parameters from config module
from config import Config

# Import db database instance and models from models module
from models import db, User, Department, Course, Material, Quiz, Question, Assignment, RegistrationApplication, CertificateVerification, FeeConfiguration

# Import route blueprints from routes package
from routes import auth_bp, admin_bp, student_bp, api_bp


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
        return User.query.get(int(user_id))

    # Register authentication blueprint with Flask app
    app.register_blueprint(auth_bp)
    # Register admin blueprint with Flask app
    app.register_blueprint(admin_bp)
    # Register student blueprint with Flask app
    app.register_blueprint(student_bp)
    # Register API blueprint with Flask app
    app.register_blueprint(api_bp)

    # Register custom error page handlers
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


# Function to seed initial institute departments, field admins, sample courses and quizzes into SQL database
def seed_initial_data():
    # Create all SQL database tables defined in SQLAlchemy models safely if they do not exist
    try:
        db.create_all()
    except Exception as e:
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

    # Clean up any legacy vocational departments
    legacy_codes = ['IT', 'COMP', 'DIGIMKT', 'ECOM', 'GRAPHIC', 'ART', 'COOK', 'BEAUTY', 'NAILS', 'FASHION', 'STITCH', 'BARBER', 'SAFETY', 'ENGLISH', 'PHOTO']
    legacy_depts = Department.query.filter(Department.code.in_(legacy_codes)).all()
    if legacy_depts:
        cs_fallback = Department.query.filter_by(code='CS_SE').first()
        fallback_id = cs_fallback.id if cs_fallback else 1
        for ld in legacy_depts:
            Course.query.filter_by(department_id=ld.id).delete()
            User.query.filter_by(department_id=ld.id).update({'department_id': fallback_id})
            RegistrationApplication.query.filter_by(department_id=ld.id).update({'department_id': fallback_id})
            Material.query.filter_by(department_id=ld.id).update({'department_id': fallback_id})
            Quiz.query.filter_by(department_id=ld.id).update({'department_id': fallback_id})
            db.session.delete(ld)
        db.session.commit()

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
            dept.name = d_data['name']
            dept.description = d_data['description']
            dept.icon = d_data['icon']
        dept_map[d_data['code']] = dept

    # Commit department additions to database
    db.session.commit()

    # Seed default SuperAdmin user account if it does not exist
    superadmin = User.query.filter_by(username='superadmin').first()
    if not superadmin:
        superadmin = User(
            username='superadmin',
            email='superadmin@fuuastisb.edu.pk',
            full_name='FUUAST Campus Director',
            role='superadmin',
            cnic='37405-1111111-1'
        )
        superadmin.set_password('admin123')
        db.session.add(superadmin)
        db.session.commit()
    elif not superadmin.cnic:
        superadmin.cnic = '37405-1111111-1'
        db.session.commit()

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
        {'username': 'cs_admin', 'email': 'csadmin@fuuastisb.edu.pk', 'full_name': 'CS & SE Department Head', 'dept_code': 'CS_SE', 'cnic': '37405-2222222-2'},
        {'username': 'eng_admin', 'email': 'engadmin@fuuastisb.edu.pk', 'full_name': 'Electrical Engg Department Head', 'dept_code': 'ENG', 'cnic': '37405-3333333-3'},
        {'username': 'bba_admin', 'email': 'bbaadmin@fuuastisb.edu.pk', 'full_name': 'Management Sciences Admin', 'dept_code': 'BBA', 'cnic': '37405-4444444-4'},
        {'username': 'pharm_admin', 'email': 'pharmadmin@fuuastisb.edu.pk', 'full_name': 'Pharmacy Faculty Head', 'dept_code': 'PHARM', 'cnic': '37405-5555555-5'},
        {'username': 'math_admin', 'email': 'mathadmin@fuuastisb.edu.pk', 'full_name': 'Mathematical Sciences Head', 'dept_code': 'MATH', 'cnic': '37405-6666666-6'}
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
                cnic=a_data['cnic']
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
        elif admin_user and not admin_user.cnic:
            admin_user.cnic = a_data['cnic']

    db.session.commit()

    # Seed sample verification certificates if none exist
    if CertificateVerification.query.count() == 0:
        c1 = CertificateVerification(
            roll_number='FUUAST-ISB-2026-1001',
            certificate_code='CERT-FUUAST-CS-9821',
            student_name='Muhammad Ali',
            course_name='BS Computer Science (BSCS)',
            department_name='Department of Computer Science & Software Engineering',
            duration='4 Years',
            grade='Grade A+',
            status='VALID'
        )
        c2 = CertificateVerification(
            roll_number='FUUAST-ISB-2026-1002',
            certificate_code='CERT-FUUAST-ENG-4310',
            student_name='Hamza Ahmed',
            course_name='BSc Electrical Engineering',
            department_name='Department of Electrical & Computer Engineering',
            duration='4 Years',
            grade='Pass with Distinction',
            status='VALID'
        )
        c3 = CertificateVerification(
            roll_number='FUUAST-ISB-2026-1003',
            certificate_code='CERT-FUUAST-BBA-7712',
            student_name='Ayesha Tariq',
            course_name='Bachelor of Business Administration (BBA)',
            department_name='Department of Business Administration',
            duration='4 Years',
            grade='Grade A',
            status='VALID'
        )
        db.session.add_all([c1, c2, c3])
        db.session.commit()

    # Seed sample PDF & PPT attachments if no materials exist
    if Material.query.count() == 0:
        python_course = Course.query.filter(Course.title.like('%Python%')).first()
        baking_course = Course.query.filter(Course.title.like('%Baking%')).first()
        it_adm = User.query.filter_by(username='it_admin').first()
        cook_adm = User.query.filter_by(username='cooking_admin').first()

        if python_course and it_adm:
            m1 = Material(
                title='Python Fundamentals Lecture Notes PDF',
                description='Comprehensive lecture notes covering Python syntax, variables, lists, and loops.',
                original_filename='Python_Fundamentals_Lecture.pdf',
                stored_filename='sample_python_lecture.pdf',
                file_type='pdf',
                course_id=python_course.id,
                department_id=python_course.department_id,
                uploaded_by_id=it_adm.id
            )
            db.session.add(m1)

        if baking_course and cook_adm:
            m2 = Material(
                title='Baking Masterclass Slides PPT',
                description='PowerPoint slide deck covering cake decoration, oven timing, and temperature settings.',
                original_filename='Baking_Masterclass_Slides.ppt',
                stored_filename='sample_baking_guide.ppt',
                file_type='ppt',
                course_id=baking_course.id,
                department_id=baking_course.department_id,
                uploaded_by_id=cook_adm.id
            )
            db.session.add(m2)

        db.session.commit()

    # Seed sample quiz under Python Programming course if no quizzes exist
    if Quiz.query.count() == 0:
        # Query for Python course
        python_course = Course.query.filter(Course.title.like('%Python%')).first()
        # Fetch IT admin user
        it_adm = User.query.filter_by(username='it_admin').first()

        # If Python course and IT admin exist, create sample quiz
        if python_course and it_adm:
            # Instantiate Python Basics Quiz
            q_quiz = Quiz(
                title='Python Fundamentals Assessment Quiz',
                description='Test your understanding of Python variables, data structures, and function definitions.',
                time_limit_mins=10,
                course_id=python_course.id,
                department_id=python_course.department_id,
                created_by_id=it_adm.id
            )
            # Add quiz to database session
            db.session.add(q_quiz)
            # Flush session to obtain quiz ID
            db.session.flush()

            # Create sample MCQ Question 1
            q1 = Question(
                quiz_id=q_quiz.id,
                question_text='Which function is used to output text to the console in Python?',
                option_a='console.log()',
                option_b='print()',
                option_c='System.out.println()',
                option_d='echo()',
                correct_option='B',
                marks=1
            )

            # Create sample MCQ Question 2
            q2 = Question(
                quiz_id=q_quiz.id,
                question_text='Which data structure in Python is immutable?',
                option_a='List',
                option_b='Dictionary',
                option_c='Tuple',
                option_d='Set',
                correct_option='C',
                marks=1
            )

            # Add questions to database session
            db.session.add_all([q1, q2])
            # Commit quiz additions to database
            db.session.commit()


# Check if script is executed directly via Python command
if __name__ == '__main__':
    # Instantiate application using create_app factory function
    app = create_app()
    # Execute Flask development web server on port 5000 with debug mode enabled
    app.run(host='0.0.0.0', port=5000, debug=True)
