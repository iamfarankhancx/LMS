# Import Blueprint class from Flask module for registering modular application routes
from flask import Blueprint

# Initialize Blueprint instance for authentication routes (register, login, logout)
auth_bp = Blueprint('auth', __name__)

# Initialize Blueprint instance for admin routes (course, material, quiz management)
admin_bp = Blueprint('admin', __name__)

# Initialize Blueprint instance for student routes (dashboard, department browsing, downloads)
student_bp = Blueprint('student', __name__)

# Initialize Blueprint instance for API endpoints (quiz submission, attachment APIs)
api_bp = Blueprint('api', __name__)

# Import blueprint route handlers so route decorators register onto blueprint instances
from routes import auth, admin, student, api
