"""
Authentication routes - direct port of:
  POST /api/auth/login
  POST /api/auth/signup
from the original server.ts.

Preserves the exact original behavior, including the hardcoded
'goku005' administrator account and identical error messages / status
codes, while storing passwords hashed with Werkzeug (instead of plaintext)
for security.
"""

from flask import Blueprint, request, jsonify
from models import db, User, ActionLog

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Username and password are required.'}), 400

    user = User.query.filter(db.func.lower(User.username) == username.lower()).first()

    if username == 'goku005':
        # Explicit admin path, mirrors the original hardcoded branch.
        if user and user.check_password(password):
            db.session.add(ActionLog(
                username='goku005',
                action_type='login',
                description='Admin Goku logged into the control console.',
            ))
            db.session.commit()
            return jsonify({'success': True, 'user': user.to_public_dict()})
        return jsonify({'error': 'Incorrect administrator password.'}), 401

    if user:
        if user.check_password(password):
            db.session.add(ActionLog(
                username=user.username,
                action_type='login',
                description='User verified and logged into MovieMate.',
            ))
            db.session.commit()
            return jsonify({'success': True, 'user': user.to_public_dict()})
        return jsonify({'error': 'Incorrect password. Please try again.'}), 401

    return jsonify({'error': 'Username not found. Please click Sign Up to register a new account!'}), 404


@auth_bp.route('/signup', methods=['POST'])
def signup():
    data = request.get_json(silent=True) or {}
    username = data.get('username')
    password = data.get('password')
    name = data.get('name')
    email = data.get('email')

    if not username or not password or not name:
        return jsonify({'error': 'Username, password, and name are required.'}), 400

    if username.lower() == 'goku005':
        return jsonify({'error': 'The administrator username "goku005" is reserved.'}), 400

    exists = User.query.filter(db.func.lower(User.username) == username.lower()).first()
    if exists:
        return jsonify({'error': 'Username is already taken.'}), 400

    new_user = User(
        username=username,
        name=name,
        email=email or f'{username}@moviemate.user',
        role='user',
    )
    new_user.set_password(password)
    db.session.add(new_user)

    db.session.add(ActionLog(
        username=username,
        action_type='signup',
        description=f'Created a brand-new user profile: "{name}" ({email or "No Email"}).',
    ))
    db.session.commit()

    return jsonify({'success': True, 'user': new_user.to_public_dict()}), 201
