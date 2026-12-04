# Import standard Python library module 'os' to interact with system environment and paths
import os
import secrets

# Define absolute base directory path of the current file's location
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def load_secret_key():
    """The key is read from the environment, or created once in instance/secret_key (never in Git)."""
    key = os.environ.get('SECRET_KEY')
    if key:
        return key
    path = os.path.join(BASE_DIR, 'instance', 'secret_key')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='ascii') as f:
            f.write(secrets.token_hex(32))
    with open(path, encoding='ascii') as f:
        return f.read().strip()


# Define configuration class for Flask application settings
class Config:
    # Set secret key for session signing and security protection against CSRF attacks
    SECRET_KEY = load_secret_key()

    # Session cookies cannot be read by scripts and are not sent by other websites
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = 'Lax'
    # Set HTTPS=1 on the server when the site runs with https
    SESSION_COOKIE_SECURE = REMEMBER_COOKIE_SECURE = os.environ.get('HTTPS') == '1'
    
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
