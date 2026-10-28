# Import standard Python library module 'os' to interact with system environment and paths
import os

# Define absolute base directory path of the current file's location
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Define configuration class for Flask application settings
class Config:
    # Set secret key for session signing and security protection against CSRF attacks
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'institute_lms_super_secret_key_2026_secure'
    
    # Define SQL database URI using SQLite file named 'institute_lms.db' inside BASE_DIR directly
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///' + os.path.join(BASE_DIR, 'institute_lms.db')
    
    # Disable SQLAlchemy event modification tracking to conserve memory and enhance performance
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Set maximum file upload size limit (32 Megabytes for PDF, PPT, and DOCX documents)
    MAX_CONTENT_LENGTH = 32 * 1024 * 1024
    
    # Specify the directory path where uploaded attachments (PDFs, PPTs) will be saved
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    
    # Specify set of allowed file extensions for security verification
    ALLOWED_EXTENSIONS = {'pdf', 'ppt', 'pptx', 'doc', 'docx', 'zip', 'png', 'jpg', 'jpeg'}
