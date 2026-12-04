# Import datetime module for generating accurate record creation timestamps
from datetime import datetime

# Import SQLAlchemy object instance from current app context
from flask_sqlalchemy import SQLAlchemy

# Import UserMixin class from Flask-Login for automatic login session helper methods
from flask_login import UserMixin

# Import password hashing and verification utilities from Werkzeug security module
from werkzeug.security import generate_password_hash, check_password_hash

# Instantiate the SQLAlchemy database ORM object
db = SQLAlchemy()

# Define User model class representing registered users (SuperAdmin, Department Admin, Student)
class User(UserMixin, db.Model):
    # Specify the database table name for users
    __tablename__ = 'users'

    # Primary key column storing unique integer identifier for each user
    id = db.Column(db.Integer, primary_key=True)

    # Username column with string length 80, must be unique and non-nullable
    username = db.Column(db.String(80), unique=True, nullable=False)

    # Email address column with string length 120, must be unique and non-nullable
    email = db.Column(db.String(120), unique=True, nullable=False)

    # Hashed password column storing secure password string
    password_hash = db.Column(db.String(255), nullable=False)

    # Full name column storing user's display name
    full_name = db.Column(db.String(120), nullable=False)

    # User role column ('superadmin', 'admin', 'student'), default is 'student'
    role = db.Column(db.String(20), nullable=False, default='student')

    # Foreign key referencing department ID (assigned to Department Admins only)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=True)

    # Timestamp recording when the user registered in the system
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # CNIC column storing user's National Identity Card number
    cnic = db.Column(db.String(20), nullable=True)

    # Plain text password column for administrative display
    plain_password = db.Column(db.String(255), nullable=True)

    # Account approval status for student registrations
    is_approved = db.Column(db.Boolean, default=False, nullable=True)
    is_fees_paid = db.Column(db.Boolean, default=False, nullable=True)

    # Relationship to access the assigned Department object for admins
    assigned_department = db.relationship('Department', backref='admin_users', foreign_keys=[department_id])

    # Method to hash plain-text password using SHA256 secure hash
    def set_password(self, password):
        # Convert plain text password into encrypted hash string and save to password_hash
        self.password_hash = generate_password_hash(password)
        # Passwords are never stored as plain text. Old plain text copies are cleared here.
        self.plain_password = None

    # Method to verify input plain-text password against stored password hash
    def check_password(self, password):
        # Return True if password matches hash, otherwise return False
        return check_password_hash(self.password_hash, password)


# Define Department model class representing a university department (Computer Science, Pharmacy, etc.)
class Department(db.Model):
    # Specify table name for departments
    __tablename__ = 'departments'

    # Primary key column storing unique integer ID for department
    id = db.Column(db.Integer, primary_key=True)

    # Department field name (e.g., 'IT Field', 'Cooking', 'Fashion Designing')
    name = db.Column(db.String(100), unique=True, nullable=False)

    # Short department code (e.g., 'IT', 'COOK', 'BEAUTY', 'DIGIMKT')
    code = db.Column(db.String(20), unique=True, nullable=False)

    # Detailed description of the field and skills taught
    description = db.Column(db.Text, nullable=True)

    # FontAwesome icon or CSS badge class name for UI rendering
    icon = db.Column(db.String(50), default='fa-graduation-cap')

    # Creation timestamp for department record
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # One-to-many relationship linking department to its courses
    courses = db.relationship('Course', backref='department', lazy=True, cascade="all, delete-orphan")

    # One-to-many relationship linking department to uploaded materials (PDFs/PPTs)
    materials = db.relationship('Material', backref='department', lazy=True, cascade="all, delete-orphan")

    # One-to-many relationship linking department to quizzes
    quizzes = db.relationship('Quiz', backref='department', lazy=True, cascade="all, delete-orphan")


# Define Course model class representing specific learning modules in a department
class Course(db.Model):
    # Specify table name for courses
    __tablename__ = 'courses'

    # Primary key column storing unique integer ID for course
    id = db.Column(db.Integer, primary_key=True)

    # Title of the course (e.g. 'Python Programming Masterclass', 'Grooming & Hair Styling')
    title = db.Column(db.String(150), nullable=False)

    # Course description and overview text
    description = db.Column(db.Text, nullable=True)

    # Course Tuition Fee (default is 15000)
    fee = db.Column(db.Integer, default=15000)

    # Course registration fee (default is 2000)
    registration_fee = db.Column(db.Integer, default=2000)

    # Course duration (default is '3 Months')
    duration = db.Column(db.String(100), default='3 Months')

    # Detailed syllabus/curriculum outline
    outline = db.Column(db.Text, nullable=True)

    # Foreign key referencing parent department ID
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)

    # Foreign key referencing admin user ID who created the course
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Course creation timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship linking course to creator user
    creator = db.relationship('User', backref='created_courses')

    # Relationship linking course to materials
    materials = db.relationship('Material', backref='course', lazy=True, cascade="all, delete-orphan")

    # Relationship linking course to quizzes
    quizzes = db.relationship('Quiz', backref='course', lazy=True, cascade="all, delete-orphan")

    # Relationship linking course to assignments
    assignments = db.relationship('Assignment', backref='course', lazy=True, cascade="all, delete-orphan")


# Define Material model class representing uploaded files (PDFs, PPTs, DOCs)
class Material(db.Model):
    # Specify table name for uploaded files/materials
    __tablename__ = 'materials'

    # Primary key column storing unique integer ID for material
    id = db.Column(db.Integer, primary_key=True)

    # Title or heading for the study material
    title = db.Column(db.String(150), nullable=False)

    # Description of what the attachment covers
    description = db.Column(db.Text, nullable=True)

    # Original filename uploaded by the admin (e.g., 'Python_Basics_Lecture1.pdf')
    original_filename = db.Column(db.String(255), nullable=False)

    # Secure stored filename on server filesystem (e.g., 'a1b2c3d4_Python_Basics_Lecture1.pdf')
    stored_filename = db.Column(db.String(255), nullable=False)

    # File extension / format ('pdf', 'ppt', 'pptx', 'doc', 'docx')
    file_type = db.Column(db.String(20), nullable=False)

    # Foreign key linking material to specific course
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)

    # Foreign key linking material to department
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)

    # Foreign key linking material to uploader admin ID
    uploaded_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Upload timestamp
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship linking material to uploader user
    uploader = db.relationship('User', backref='uploaded_materials')


# Define Quiz model class created by Department Admins
class Quiz(db.Model):
    # Specify table name for quizzes
    __tablename__ = 'quizzes'

    # Primary key column storing unique integer ID for quiz
    id = db.Column(db.Integer, primary_key=True)

    # Title of the quiz (e.g. 'Python Syntax & Loops Quiz')
    title = db.Column(db.String(150), nullable=False)

    # Instructions or summary for student
    description = db.Column(db.Text, nullable=True)

    # Allowed time duration in minutes to complete quiz
    time_limit_mins = db.Column(db.Integer, default=15)

    # Foreign key linking quiz to course
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)

    # Foreign key linking quiz to department
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)

    # Foreign key linking quiz to creator admin ID
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Creation timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship linking quiz to questions
    questions = db.relationship('Question', backref='quiz', lazy=True, cascade="all, delete-orphan")

    # Relationship linking quiz to student results
    results = db.relationship('QuizResult', backref='quiz', lazy=True, cascade="all, delete-orphan")


# Define Question model class storing multiple-choice questions
class Question(db.Model):
    # Specify table name for questions
    __tablename__ = 'questions'

    # Primary key column storing unique integer ID for question
    id = db.Column(db.Integer, primary_key=True)

    # Foreign key referencing parent quiz ID
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)

    # The actual question text string
    question_text = db.Column(db.Text, nullable=False)

    # Choice Option A text
    option_a = db.Column(db.String(255), nullable=False)

    # Choice Option B text
    option_b = db.Column(db.String(255), nullable=False)

    # Choice Option C text
    option_c = db.Column(db.String(255), nullable=False)

    # Choice Option D text
    option_d = db.Column(db.String(255), nullable=False)

    # Correct Answer Choice ('A', 'B', 'C', 'D')
    correct_option = db.Column(db.String(1), nullable=False)

    # Marks allotted to this question
    marks = db.Column(db.Integer, default=1)


# Define QuizResult model class storing student scores
class QuizResult(db.Model):
    # Specify table name for quiz results
    __tablename__ = 'quiz_results'

    # Primary key column storing unique integer ID for quiz result
    id = db.Column(db.Integer, primary_key=True)

    # Foreign key linking result to quiz
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)

    # Foreign key linking result to student user
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Marks scored by student
    score = db.Column(db.Integer, nullable=False)

    # Total possible marks in quiz
    total_marks = db.Column(db.Integer, nullable=False)

    # Result status ('PASSED' or 'FAILED')
    status = db.Column(db.String(20), nullable=False)

    # Timestamp when student attempted the quiz
    attempted_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship linking result to student user
    student = db.relationship('User', backref='quiz_results')


# Define Assignment model class created by Department Admins
class Assignment(db.Model):
    # Specify table name for assignments
    __tablename__ = 'assignments'

    # Primary key column storing unique integer ID for assignment
    id = db.Column(db.Integer, primary_key=True)

    # Title of assignment
    title = db.Column(db.String(150), nullable=False)

    # Detailed assignment instructions
    description = db.Column(db.Text, nullable=False)

    # Due date for assignment submission
    due_date = db.Column(db.DateTime, nullable=True)

    # Foreign key linking assignment to course
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)

    # Foreign key linking assignment to department
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)

    # Foreign key linking assignment to creator admin ID
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Creation timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship linking assignment to submissions
    submissions = db.relationship('Submission', backref='assignment', lazy=True, cascade="all, delete-orphan")


# Define Submission model class storing student assignment work
class Submission(db.Model):
    # Specify table name for submissions
    __tablename__ = 'submissions'

    # Primary key column storing unique integer ID for submission
    id = db.Column(db.Integer, primary_key=True)

    # Foreign key referencing assignment ID
    assignment_id = db.Column(db.Integer, db.ForeignKey('assignments.id'), nullable=False)

    # Foreign key referencing student user ID
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Stored file path if student uploaded an assignment file
    submitted_file_path = db.Column(db.String(255), nullable=True)

    # Text answer submitted by student
    submission_text = db.Column(db.Text, nullable=True)

    # Grade awarded by admin (e.g., 'A+', '85/100')
    grade = db.Column(db.String(20), nullable=True)

    # Feedback comments written by admin
    feedback = db.Column(db.Text, nullable=True)

    # Submission timestamp
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship linking submission to student user
    student = db.relationship('User', backref='submissions')


# Define RegistrationApplication model class for public online student registration
class RegistrationApplication(db.Model):
    # Table name for online registration applications
    __tablename__ = 'registration_applications'

    # Primary key ID for application
    id = db.Column(db.Integer, primary_key=True)

    # Full name of prospective student
    full_name = db.Column(db.String(120), nullable=False)

    # Father's / Husband's Name (S/O, D/O, W/O)
    father_name = db.Column(db.String(120), nullable=True)

    # Date of Birth (DD-MM-YYYY)
    dob = db.Column(db.String(50), nullable=True)

    # CNIC or B-Form / National Identity ID number
    cnic = db.Column(db.String(50), nullable=True)

    # Contact phone / WhatsApp number
    phone = db.Column(db.String(50), nullable=False)

    # Emergency Contact Number
    emergency_no = db.Column(db.String(50), nullable=True)

    # Email address
    email = db.Column(db.String(120), nullable=False)

    # Qualification / Education level
    qualification = db.Column(db.String(100), nullable=True)

    # Job / Occupation
    job = db.Column(db.String(100), nullable=True)

    # Selected Department ID
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)

    # Selected Course ID (Optional)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=True)

    # Preferred batch shift ('Morning', 'Afternoon', 'Evening', 'Weekend')
    preferred_shift = db.Column(db.String(50), default='Morning')

    # Student address or city
    address = db.Column(db.Text, nullable=True)

    # Roll Number assigned (e.g. 'IVT-2026-1001')
    roll_number = db.Column(db.String(50), nullable=True)

    # Admission Date (e.g. '2026-07-30')
    admission_date = db.Column(db.String(50), nullable=True)

    # Admission Time (e.g. '10:00 AM')
    admission_time = db.Column(db.String(50), nullable=True)

    # Fee details (Admission Fee, Course Fee, Advance, Balance)
    admission_fee = db.Column(db.Integer, default=0)
    course_fee = db.Column(db.Integer, default=0)
    advance_fee = db.Column(db.Integer, default=0)
    balance_fee = db.Column(db.Integer, default=0)
    payment_mode = db.Column(db.String(50), default='Full')
    installments_count = db.Column(db.Integer, default=1)

    # Student passport-size photo filename / path
    student_photo = db.Column(db.String(255), nullable=True)
    payment_screenshot = db.Column(db.String(255), nullable=True)

    # Application status ('pending', 'approved', 'rejected')
    status = db.Column(db.String(20), default='pending')

    # Application submission timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to department
    department = db.relationship('Department', backref='applications')
    # Relationship to course
    course = db.relationship('Course', backref='applications')


# Define CertificateVerification model class for student roll number and certificate lookup
class CertificateVerification(db.Model):
    # Table name for certificate verification records
    __tablename__ = 'certificates'

    # Primary key ID
    id = db.Column(db.Integer, primary_key=True)

    # Roll Number assigned to student (e.g. 'IVT-2026-1001')
    roll_number = db.Column(db.String(50), nullable=False)

    # Unique certificate verification code
    certificate_code = db.Column(db.String(80), unique=True, nullable=False)

    # Student full name
    student_name = db.Column(db.String(120), nullable=False)

    # Course name completed
    course_name = db.Column(db.String(150), nullable=False)

    # Department name
    department_name = db.Column(db.String(100), nullable=False)

    # Course duration (e.g. '3 Months', '6 Months', '1 Year DIT')
    duration = db.Column(db.String(50), default='3 Months')

    # Overall grade or percentage ('A+', 'Grade A', 'Pass with Distinction')
    grade = db.Column(db.String(50), default='Grade A')

    # Date certificate was issued
    issue_date = db.Column(db.DateTime, default=datetime.utcnow)

    # Verification status ('VALID', 'REVOKED', 'EXPIRED')
    status = db.Column(db.String(20), default='VALID')

    # New fields matching physical Certificate / Diploma form
    sdw_name = db.Column(db.String(120), nullable=True)
    cnic_no = db.Column(db.String(50), nullable=True)
    whatsapp_no = db.Column(db.String(50), nullable=True)
    percentage = db.Column(db.String(50), nullable=True)
    obtain_marks = db.Column(db.String(50), nullable=True)
    fees_ready = db.Column(db.String(50), nullable=True)
    fees_received = db.Column(db.String(50), nullable=True)
    photo_filename = db.Column(db.String(255), nullable=True)
    certificate_type = db.Column(db.String(100), nullable=True)


# Define FeeConfiguration model class for global fee configurations (Admission, Certificate, Installments)
class FeeConfiguration(db.Model):
    __tablename__ = 'fee_configurations'
    
    id = db.Column(db.Integer, primary_key=True)
    base_admission_fee = db.Column(db.Integer, default=2000, nullable=False)
    institute_certificate_fee = db.Column(db.Integer, default=1500, nullable=False)
    government_certificate_fee = db.Column(db.Integer, default=2500, nullable=False)
    international_certificate_fee = db.Column(db.Integer, default=5000, nullable=False)
    max_installments = db.Column(db.Integer, default=3, nullable=False)
    installment_surcharge_percent = db.Column(db.Integer, default=10, nullable=False)
    apply_surcharge = db.Column(db.Boolean, default=True, nullable=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# Define HarassmentComplaint model for confidential online reporting
class HarassmentComplaint(db.Model):
    __tablename__ = 'harassment_complaints'
    
    id = db.Column(db.Integer, primary_key=True)
    tracking_code = db.Column(db.String(50), unique=True, nullable=False)
    is_anonymous = db.Column(db.Boolean, default=False)
    complainant_name = db.Column(db.String(120), nullable=True)
    complainant_email = db.Column(db.String(120), nullable=True)
    complainant_phone = db.Column(db.String(50), nullable=True)
    student_id = db.Column(db.String(50), nullable=True)
    department = db.Column(db.String(120), nullable=True)
    campus = db.Column(db.String(100), nullable=False, default='Islamabad')
    focal_person_recipient = db.Column(db.String(150), nullable=False)
    incident_date = db.Column(db.String(50), nullable=True)
    incident_location = db.Column(db.String(150), nullable=True)
    complaint_category = db.Column(db.String(100), nullable=False, default='General Harassment')
    alleged_person = db.Column(db.String(150), nullable=True)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), default='Under Review')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# Messages sent with the contact form of the website
class ContactMessage(db.Model):
    __tablename__ = 'contact_messages'
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(200), nullable=True)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
