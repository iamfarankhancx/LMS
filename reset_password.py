"""Set a new password for an account, for example when an administrator is locked out.

    python reset_password.py superadmin
"""
import getpass
import sys

from app import create_app
from models import User, db

if len(sys.argv) != 2:
    sys.exit('Usage: python reset_password.py <username>')
with create_app().app_context():
    user = User.query.filter_by(username=sys.argv[1]).first()
    if not user:
        sys.exit('This username does not exist.')
    password = getpass.getpass('New password (at least 8 characters): ')
    if len(password) < 8 or password != getpass.getpass('Repeat the password: '):
        sys.exit('The password is too short or the two passwords are different. Nothing was changed.')
    user.set_password(password)
    db.session.commit()
    print(f'The password of {user.username} was changed.')
