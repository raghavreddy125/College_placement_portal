from flask import request, jsonify
from werkzeug.security import check_password_hash, generate_password_hash
from flask_login import login_user, logout_user, login_required
from . import auth_bp
from ..extensions import db
from ..models import User

# Flask-Bcrypt can be used alternatively, but for simplicity, let's use werkzeug's built-in hasher
# If you prefer Flask-Bcrypt, we can switch to it later

# -----------------------
# 🧾 REGISTER USER
# -----------------------
@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', 'student')  # default to student
    department = data.get('department', None)

    if not all([name, email, password, role]):
        return jsonify({'error': 'Missing required fields'}), 400

    # Check if user already exists
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 409

    # Hash password
    hashed_pw = generate_password_hash(password)

    # Create user
    new_user = User(
        name=name,
        email=email,
        password=hashed_pw,
        role=role,
        department=department
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({'message': f'{role.capitalize()} registered successfully!'}), 201


# -----------------------
# 🔐 LOGIN USER
# -----------------------
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password, password):
        return jsonify({'error': 'Invalid credentials'}), 401

    login_user(user)
    return jsonify({'message': f'{user.role.capitalize()} logged in successfully!'}), 200


# -----------------------
# 🚪 LOGOUT USER
# -----------------------
@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'message': 'Logged out successfully'}), 200
