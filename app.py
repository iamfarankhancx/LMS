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

    # Define dictionary list of institute fields / departments to seed (Matching ivtinstitute.com)
    departments_data = [
        {'code': 'IT', 'name': 'IT Field & Programming', 'description': 'Software Development, Python, Java, HTML/CSS, C++, C, Data Structures & Web Tech', 'icon': 'fa-laptop-code'},
        {'code': 'COMP', 'name': 'Computer Course', 'description': 'Basic Computer Operations, MS Office Suite, DIT 1-Year Diploma, Internet & Typing Mastery', 'icon': 'fa-desktop'},
        {'code': 'DIGIMKT', 'name': 'Digital Marketing', 'description': 'SEO Optimization, Social Media Ads, Content Strategy, Analytics & Freelancing', 'icon': 'fa-chart-line'},
        {'code': 'ECOM', 'name': 'E-Commerce', 'description': 'Store Setup, Amazon, Shopify, Drop-shipping & Product Sourcing', 'icon': 'fa-shopping-cart'},
        {'code': 'GRAPHIC', 'name': 'Graphic Designing', 'description': '3D Animation, Photoshop, Illustrator, UI/UX Design & Branding', 'icon': 'fa-cube'},
        {'code': 'ART', 'name': 'Creative Art & Craft', 'description': 'Fine Arts, Sketching, Canvas Painting & Creative Crafting', 'icon': 'fa-paint-brush'},
        {'code': 'COOK', 'name': 'Cooking & Culinary Arts', 'description': 'International Cuisine, Baking Masterclass, Pastry Arts & Commercial Catering', 'icon': 'fa-utensils'},
        {'code': 'BEAUTY', 'name': 'Beautician & Cosmetology', 'description': 'Skincare Treatments, Hair Styling, Professional Makeup Artistry & Salon Care', 'icon': 'fa-spa'},
        {'code': 'NAILS', 'name': 'Acrylic Nails & Eyelash Art', 'description': 'Professional Acrylic Nails Art, Eyelash Extensions & Nail Sculpting', 'icon': 'fa-hand-sparkles'},
        {'code': 'FASHION', 'name': 'Fashion Designing', 'description': 'Garment Design, Textile Studies, Fashion Illustration & Pattern Creation', 'icon': 'fa-tshirt'},
        {'code': 'STITCH', 'name': 'Stitching & Tailoring', 'description': 'Cutting Techniques, Sewing Machine Operations, Ladies & Gents Tailoring', 'icon': 'fa-cut'},
        {'code': 'BARBER', 'name': 'Barbering & Male Grooming', 'description': 'Haircuts, Beard Trimming, Shaving Techniques & Salon Management', 'icon': 'fa-user-scissors'},
        {'code': 'SAFETY', 'name': 'Safety & Technical Courses', 'description': 'Industrial Safety, OSHA Standards, Construction Safety & Technical Skills', 'icon': 'fa-hard-hat'},
        {'code': 'ENGLISH', 'name': 'Spoken English & IELTS', 'description': 'Fluent English Speaking, Accent Training, Grammar Mastery & IELTS Prep', 'icon': 'fa-comments'},
        {'code': 'PHOTO', 'name': 'Photography & Videography', 'description': 'DSLR Camera Operation, Studio Lighting, Portrait Photography & Video Editing', 'icon': 'fa-camera'}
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
        {'username': 'it_admin', 'email': 'itadmin@ivtinstitute.com', 'full_name': 'IT Department Head', 'dept_code': 'IT', 'cnic': '37405-2222222-2'},
        {'username': 'comp_admin', 'email': 'compadmin@ivtinstitute.com', 'full_name': 'Computer & DIT Admin', 'dept_code': 'COMP', 'cnic': '37405-3333333-3'},
        {'username': 'digi_admin', 'email': 'digiadmin@ivtinstitute.com', 'full_name': 'Digital Marketing Admin', 'dept_code': 'DIGIMKT', 'cnic': '37405-4444444-4'},
        {'username': 'beauty_admin', 'email': 'beautyadmin@ivtinstitute.com', 'full_name': 'Beautician Dept Head', 'dept_code': 'BEAUTY', 'cnic': '37405-5555555-5'},
        {'username': 'cooking_admin', 'email': 'cookingadmin@ivtinstitute.com', 'full_name': 'Culinary Arts Head', 'dept_code': 'COOK', 'cnic': '37405-6666666-6'}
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

    # Seed sample courses for multiple departments if no courses exist yet
    if Course.query.count() == 0:
        it_dept = dept_map.get('IT')
        it_adm = User.query.filter_by(username='it_admin').first() or superadmin
        if it_dept:
            db.session.add(Course(title='Python Programming Masterclass', description='Learn core Python syntax, OOP, Flask web development & Data Science basics.', fee=18000, department_id=it_dept.id, created_by_id=it_adm.id))
            db.session.add(Course(title='Full-Stack Web Development', description='HTML5, CSS3, JavaScript, Node.js, and Modern Web Application Architecture.', fee=25000, department_id=it_dept.id, created_by_id=it_adm.id))

        comp_dept = dept_map.get('COMP')
        if comp_dept:
            db.session.add(Course(title='DIT 1-Year Diploma in IT', description='Official 1-Year Diploma in Information Technology covering office automation, hardware, and networking.', fee=24000, department_id=comp_dept.id, created_by_id=it_adm.id))
            db.session.add(Course(title='Computer Application & MS Office', description='Master Word, Excel, PowerPoint, Internet Research, and Professional Typing.', fee=12000, department_id=comp_dept.id, created_by_id=it_adm.id))

        beauty_dept = dept_map.get('BEAUTY')
        beauty_adm = User.query.filter_by(username='beauty_admin').first() or superadmin
        if beauty_dept:
            db.session.add(Course(title='Complete Beautician & Hair Styling Masterclass', description='Skin care, bridal makeup, hair color, cutting, and salon treatment skills.', fee=15000, department_id=beauty_dept.id, created_by_id=beauty_adm.id))

        cook_dept = dept_map.get('COOK')
        cook_adm = User.query.filter_by(username='cooking_admin').first() or superadmin
        if cook_dept:
            db.session.add(Course(title='Commercial Cooking & Culinary Arts', description='Pakistani, Continental & Chinese Cuisine with Commercial Kitchen Training.', fee=20000, department_id=cook_dept.id, created_by_id=cook_adm.id))
            db.session.add(Course(title='Professional Baking & Pastry Arts', description='Master cakes, pastries, bread baking, and sugar art decoration.', fee=16000, department_id=cook_dept.id, created_by_id=cook_adm.id))

        digi_dept = dept_map.get('DIGIMKT')
        if digi_dept:
            db.session.add(Course(title='Digital Marketing & SEO Mastery', description='SEO, Facebook & Instagram Ads, Google Analytics, and Monetization.', fee=15000, department_id=digi_dept.id, created_by_id=superadmin.id))

        db.session.commit()

    # Seed sample verification certificates if none exist
    if CertificateVerification.query.count() == 0:
        c1 = CertificateVerification(
            roll_number='IVT-2026-1001',
            certificate_code='CERT-IVT-IT-9821',
            student_name='Muhammad Ali',
            course_name='DIT 1-Year Diploma in IT',
            department_name='Computer & DIT Course',
            duration='1 Year',
            grade='Grade A+',
            status='VALID'
        )
        c2 = CertificateVerification(
            roll_number='IVT-2026-1002',
            certificate_code='CERT-IVT-COOK-4310',
            student_name='Sara Khan',
            course_name='Professional Baking & Pastry Arts',
            department_name='Cooking & Culinary Arts',
            duration='3 Months',
            grade='Pass with Distinction',
            status='VALID'
        )
        c3 = CertificateVerification(
            roll_number='IVT-2026-1003',
            certificate_code='CERT-IVT-BEAUTY-7712',
            student_name='Ayesha Tariq',
            course_name='Complete Beautician & Hair Styling Masterclass',
            department_name='Beautician & Skincare',
            duration='6 Months',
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
