"""Small shared helpers: CSRF, safe redirects, upload checks, login throttling, access rules."""
import hmac
import os
import secrets
import time
import uuid
from urllib.parse import urlparse

from flask import abort, current_app, request, session
from flask_login import current_user

STAFF_ROLES = ('admin', 'superadmin')
IMAGE_SIGNATURES = {
    'jpg': (b'\xff\xd8\xff',), 'jpeg': (b'\xff\xd8\xff',), 'png': (b'\x89PNG\r\n\x1a\n',),
    'webp': (b'RIFF',),
}
DOCUMENT_SIGNATURES = {
    'pdf': (b'%PDF',), 'ppt': (b'\xd0\xcf\x11\xe0',), 'doc': (b'\xd0\xcf\x11\xe0',),
    'pptx': (b'PK',), 'docx': (b'PK',), 'zip': (b'PK',),
    'png': IMAGE_SIGNATURES['png'], 'jpg': IMAGE_SIGNATURES['jpg'], 'jpeg': IMAGE_SIGNATURES['jpeg'],
}


# ---------- CSRF protection ----------
def csrf_token():
    if '_csrf' not in session:
        session['_csrf'] = secrets.token_urlsafe(32)
    return session['_csrf']


def csrf_is_valid():
    sent = request.form.get('csrf_token') or request.headers.get('X-CSRFToken', '')
    return bool(sent) and hmac.compare_digest(sent.encode(), session.get('_csrf', '').encode())


# ---------- Redirects ----------
def safe_next(target):
    """Return the address only when it stays on this website."""
    if not target or not target.startswith('/') or target.startswith(('//', '/\\')) or '\\' in target:
        return None
    parts = urlparse(target)
    return None if parts.scheme or parts.netloc else target


# ---------- Uploads ----------
def extension(filename):
    return filename.rsplit('.', 1)[1].lower() if '.' in (filename or '') else ''


def signature_ok(file, table):
    allowed = table.get(extension(file.filename))
    if not allowed:
        return False
    start = file.stream.read(16)
    file.stream.seek(0)
    return any(start.startswith(s) for s in allowed)


def file_size(file):
    file.stream.seek(0, 2)
    size = file.stream.tell()
    file.stream.seek(0)
    return size


def save_image(file, prefix, max_mb):
    """Save an uploaded picture. Returns (filename, error message)."""
    if not signature_ok(file, IMAGE_SIGNATURES):
        return None, 'Only JPG, PNG or WEBP pictures are allowed.'
    if file_size(file) > max_mb * 1024 * 1024:
        return None, f'The picture must be smaller than {max_mb} MB.'
    name = f'{prefix}_{uuid.uuid4().hex}.{extension(file.filename)}'
    folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(folder, exist_ok=True)
    file.save(os.path.join(folder, name))
    return name, None


# ---------- Login throttling (kept in memory) ----------
_attempts = {}
MAX_ATTEMPTS, WINDOW = 8, 15 * 60


def _key(name):
    return (request.remote_addr, (name or '').lower())


def is_blocked(name):
    now = time.time()
    recent = [t for t in _attempts.get(_key(name), []) if now - t < WINDOW]
    _attempts[_key(name)] = recent
    return len(recent) >= MAX_ATTEMPTS


def record_failure(name):
    if len(_attempts) > 5000:
        _attempts.clear()
    _attempts.setdefault(_key(name), []).append(time.time())


def clear_failures(name):
    _attempts.pop(_key(name), None)


# ---------- People and access ----------
def digits(value):
    return ''.join(c for c in (value or '') if c.isdigit())


def phone_digits(value):
    """03001234567 and +92-300-1234567 are the same number."""
    return digits(value)[-10:]


def is_staff():
    return current_user.is_authenticated and current_user.role in STAFF_ROLES


def has_department_access(department_id):
    """Students need a paid and approved account of the department. Department admins see only their own."""
    if not current_user.is_authenticated:
        return False
    if current_user.role == 'superadmin':
        return True
    if current_user.role == 'admin':
        return current_user.department_id == department_id
    return bool(current_user.is_approved and current_user.is_fees_paid and current_user.department_id == department_id)


def require_own_department(department_id):
    """For admin pages: stop department admins who open a record of another department."""
    if current_user.role != 'superadmin' and current_user.department_id != department_id:
        abort(403)
