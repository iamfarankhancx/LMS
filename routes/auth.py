# Import render_template, redirect, url_for, flash, request, and jsonify functions from Flask framework
from flask import render_template, redirect, url_for, flash, request, jsonify

# Import login_user, logout_user, login_required, and current_user from Flask-Login framework
from flask_login import login_user, logout_user, login_required, current_user

# Import db database instance and User, Department models from models module
from models import db, User, Department

# Import auth blueprint from current package initializer
from routes import auth_bp

# Define route handler for student user registration at URL endpoint '/register'
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    # Check if user is already authenticated and logged in
    if current_user.is_authenticated:
        # Redirect authenticated user to appropriate dashboard
        return redirect(url_for('student.dashboard'))

    # Check if the incoming request is a HTTP POST form submission
    if request.method == 'POST':
        # Retrieve username from submitted HTML form data
        username = request.form.get('username', '').strip()
        # Retrieve email address from submitted form data
        email = request.form.get('email', '').strip()
        # Retrieve full name from submitted form data
        full_name = request.form.get('full_name', '').strip()
        # Retrieve CNIC from submitted form data
        cnic = request.form.get('cnic', '').strip()
        # Retrieve plain-text password from submitted form data
        password = request.form.get('password', '')
        # Retrieve confirm password value from submitted form data
        confirm_password = request.form.get('confirm_password', '')

        # Validate that all required registration fields are filled
        if not username or not email or not full_name or not password or not cnic:
            # Display error flash message to user if any field is missing
            flash('Please fill in all required fields.', 'danger')
            # Render register.html template again with user-entered values
            return render_template('register.html')

        # Validate that password and confirm password fields match
        if password != confirm_password:
            # Display error flash message to user if passwords do not match
            flash('Passwords do not match. Please try again.', 'danger')
            # Render register.html template again
            return render_template('register.html')

        # Check SQL database for existing user with identical username
        existing_username = User.query.filter_by(username=username).first()
        # Check SQL database for existing user with identical email address
        existing_email = User.query.filter_by(email=email).first()

        # Check if username is already registered in system
        if existing_username:
            # Display error flash message to user
            flash('Username is already registered. Please choose another.', 'danger')
            # Render register.html template again
            return render_template('register.html')

        # Check if email address is already registered in system
        if existing_email:
            # Display error flash message to user
            flash('Email address is already registered. Please login.', 'danger')
            # Render register.html template again
            return render_template('register.html')

        # Instantiate a new User database model object with student role
        new_user = User(
            username=username,
            email=email,
            full_name=full_name,
            cnic=cnic,
            role='student',
            is_approved=False
        )
        # Call set_password method to securely hash and store password
        new_user.set_password(password)

        # Add new user record to current SQLAlchemy database transaction session
        db.session.add(new_user)
        # Commit transaction session to persist user record into SQLite database file
        db.session.commit()

        # Display success flash notification to user
        flash('Registration successful! Your account is pending admin approval. You can log in once approved.', 'success')
        # Redirect user to login route
        return redirect(url_for('auth.login'))

    # If request method is GET, render the student registration HTML page template
    return render_template('register.html')


# Define route handler for unified user login at URL endpoint '/login'
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # Check if user is already authenticated and logged in
    if current_user.is_authenticated:
        # Check if logged in user is a Department Admin or SuperAdmin
        if current_user.role in ['admin', 'superadmin']:
            # Redirect admin user to admin dashboard
            return redirect(url_for('admin.dashboard'))
        # If user is a student, redirect to student dashboard
        return redirect(url_for('student.dashboard'))

    # Check if incoming request is HTTP POST form submission
    if request.method == 'POST':
        # Retrieve username/name entered in form
        username = request.form.get('username', '').strip()
        # Retrieve CNIC entered in form
        cnic = request.form.get('cnic', '').strip()
        # Retrieve entered password from form
        password = request.form.get('password', '')
        # Retrieve remember me checkbox status
        remember = True if request.form.get('remember') else False

        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

        # Query database for user matching username, full_name, or email
        user = User.query.filter((User.username == username) | (User.full_name == username) | (User.email == username)).first()

        if not user:
            msg = 'Invalid username/name or email.'
            if is_ajax:
                return jsonify({'success': False, 'error_field': 'username', 'message': msg}), 400
            flash(msg, 'danger')
            return render_template('login.html')

        # If user is a student, validate that CNIC matches
        if user.role == 'student':
            user_cnic_clean = user.cnic.replace('-', '') if user.cnic else ''
            cnic_clean = cnic.replace('-', '') if cnic else ''
            if not cnic or user_cnic_clean != cnic_clean:
                msg = 'Invalid CNIC number. Please check your CNIC.'
                if is_ajax:
                    return jsonify({'success': False, 'error_field': 'cnic', 'message': msg}), 400
                flash(msg, 'danger')
                return render_template('login.html')

        # Verify whether user exists and provided password matches stored hash
        if not user.check_password(password):
            msg = 'Invalid password. Please check your credentials.'
            if is_ajax:
                return jsonify({'success': False, 'error_field': 'password', 'message': msg}), 400
            flash(msg, 'danger')
            return render_template('login.html')

        # Check if the student account has been approved by admin
        if user.role == 'student' and not user.is_approved:
            msg = 'Your account registration is pending admin approval. Please check back later.'
            if is_ajax:
                return jsonify({'success': False, 'error_field': 'username', 'message': msg}), 400
            flash(msg, 'warning')
            return render_template('login.html')

        # Call Flask-Login login_user function to establish authenticated session
        login_user(user, remember=remember)

        # Display welcoming success notification to logged in user
        flash(f'Welcome back, {user.full_name}!', 'success')

        # Retrieve next parameter from URL query string if present (for protected routes)
        next_page = request.args.get('next')

        redirect_url = next_page or (url_for('admin.dashboard') if user.role in ['admin', 'superadmin'] else url_for('student.dashboard'))
        if is_ajax:
            return jsonify({'success': True, 'redirect_url': redirect_url})

        return redirect(redirect_url)

    # If request method is GET, render the unified login HTML template
    return render_template('login.html')


# Define route handler for user logout at URL endpoint '/logout'
@auth_bp.route('/logout')
# Require user to be logged in before allowing logout access
@login_required
def logout():
    # Call Flask-Login logout_user function to terminate session
    logout_user()
    # Flash notification message informing user of successful logout
    flash('You have been logged out successfully.', 'info')
    # Redirect user back to login route page
    return redirect(url_for('auth.login'))


# Define route handler for user password recovery / reset
@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        login_input = request.form.get('login_input', '').strip()
        cnic = request.form.get('cnic', '').strip()
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not login_input or not cnic or not new_password:
            flash('Please fill in all fields.', 'danger')
            return render_template('forgot_password.html')

        if new_password != confirm_password:
            flash('Passwords do not match. Please try again.', 'danger')
            return render_template('forgot_password.html')

        # Query database for user matching either username or email address
        user = User.query.filter((User.username == login_input) | (User.email == login_input)).first()

        if not user:
            flash('User with provided username/email not found.', 'danger')
            return render_template('forgot_password.html')

        # Verify CNIC
        if not user.cnic or user.cnic.strip().replace('-', '') != cnic.strip().replace('-', ''):
            flash('Verification failed: CNIC number does not match our records.', 'danger')
            return render_template('forgot_password.html')

        # Set new password
        user.set_password(new_password)
        db.session.commit()

        flash('Your password has been successfully reset! Please login with your new password.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('forgot_password.html')

