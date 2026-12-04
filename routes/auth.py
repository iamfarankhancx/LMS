import re

from flask import render_template, redirect, url_for, flash, request, jsonify, session
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, RegistrationApplication
from routes import auth_bp
from routes.helpers import (STAFF_ROLES, clear_failures, digits, is_blocked, phone_digits, record_failure, safe_next)

MIN_PASSWORD = 8
BLOCKED_MESSAGE = 'Too many wrong attempts. Please wait 15 minutes and try again.'


def home_for(user):
    return url_for('admin.dashboard') if user.role in STAFF_ROLES else url_for('student.dashboard')


# Student account registration page
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(home_for(current_user))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        full_name = request.form.get('full_name', '').strip()
        cnic = request.form.get('cnic', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        error = None
        if not username or not email or not full_name or not password or not cnic:
            error = 'Please fill in all required fields.'
        elif len(username) > 80 or len(full_name) > 120 or len(email) > 120:
            error = 'One of the values is too long.'
        elif not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email):
            error = 'Please enter a valid email address.'
        elif len(digits(cnic)) != 13:
            error = 'Please enter a valid 13-digit CNIC number.'
        elif len(password) < MIN_PASSWORD:
            error = f'The password must have at least {MIN_PASSWORD} characters.'
        elif password != confirm_password:
            error = 'Passwords do not match. Please try again.'
        elif User.query.filter(db.func.lower(User.username) == username.lower()).first():
            error = 'Username is already registered. Please choose another.'
        elif User.query.filter(db.func.lower(User.email) == email).first():
            error = 'Email address is already registered. Please login.'
        if error:
            flash(error, 'danger')
            return render_template('register.html')

        new_user = User(username=username, email=email, full_name=full_name, cnic=cnic, role='student',
                        is_approved=False)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Your account is pending admin approval. You can log in once approved.',
              'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html')


# Login page for students, department admins and the super admin
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(home_for(current_user))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        cnic = digits(request.form.get('cnic', ''))
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

        def refuse(message, field, category='danger', count=True):
            if count:
                record_failure(username)
            if is_ajax:
                return jsonify({'success': False, 'error_field': field, 'message': message}), 400
            flash(message, category)
            return render_template('login.html')

        if is_blocked(username):
            return refuse(BLOCKED_MESSAGE, 'username', count=False)

        # Two people can have the same full name, so every match is tried.
        matches = User.query.filter(
            (User.username == username) | (User.full_name == username) | (db.func.lower(User.email) == username.lower())
        ).all() if username else []
        if not matches:
            return refuse('Invalid username/name or email.', 'username')

        candidates = [u for u in matches if u.role != 'student' or (cnic and digits(u.cnic) == cnic)]
        if not candidates:
            return refuse('Invalid CNIC number. Please check your CNIC.', 'cnic')

        user = next((u for u in candidates if u.check_password(password)), None)
        if not user:
            return refuse('Invalid password. Please check your credentials.', 'password')

        if user.role == 'student' and not user.is_approved:
            return refuse('Your account registration is pending admin approval. Please check back later.', 'username',
                          'warning', count=False)

        clear_failures(username)
        session.pop('_csrf', None)
        login_user(user, remember=remember)
        flash(f'Welcome back, {user.full_name}!', 'success')
        redirect_url = safe_next(request.args.get('next')) or home_for(user)
        if is_ajax:
            return jsonify({'success': True, 'redirect_url': redirect_url})
        return redirect(redirect_url)

    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))


# Students can reset a forgotten password with CNIC and the phone number of the admission form.
# Administrator passwords are reset only by the super admin or with "python reset_password.py".
@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        login_input = request.form.get('login_input', '').strip()
        cnic = digits(request.form.get('cnic', ''))
        phone = phone_digits(request.form.get('phone', ''))
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        throttle_name = 'reset:' + login_input

        if not login_input or not cnic or not phone or not new_password:
            flash('Please fill in all fields.', 'danger')
        elif is_blocked(throttle_name):
            flash(BLOCKED_MESSAGE, 'danger')
        elif len(new_password) < MIN_PASSWORD:
            flash(f'The password must have at least {MIN_PASSWORD} characters.', 'danger')
        elif new_password != confirm_password:
            flash('Passwords do not match. Please try again.', 'danger')
        else:
            user = User.query.filter(
                (User.username == login_input) | (db.func.lower(User.email) == login_input.lower())).first()
            verified = False
            if user and user.role == 'student' and len(cnic) == 13 and digits(user.cnic) == cnic and len(phone) == 10:
                records = RegistrationApplication.query.filter_by(email=user.email).all()
                verified = any(phone_digits(r.phone) == phone for r in records)
            if verified:
                user.set_password(new_password)
                db.session.commit()
                clear_failures(throttle_name)
                flash('Your password has been successfully reset! Please login with your new password.', 'success')
                return redirect(url_for('auth.login'))
            record_failure(throttle_name)
            flash('Verification failed: the details do not match our records. Please contact the campus office if you '
                  'need help.', 'danger')
        return render_template('forgot_password.html')

    return render_template('forgot_password.html')
