from flask import Blueprint, request, jsonify, session
from extensions import db
from models.database import User, StudentProfile, CompanyProfile

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    if not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username and password required'}), 400
    user = User.query.filter_by(username=data['username']).first()
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    if not user.is_active:
        return jsonify({'error': 'Account deactivated. Contact admin.'}), 403
    if user.role == 'company':
        cp = CompanyProfile.query.filter_by(user_id=user.id).first()
        if cp and cp.is_blacklisted:
            return jsonify({'error': 'Company is blacklisted.'}), 403
    if user.role == 'student':
        sp = StudentProfile.query.filter_by(user_id=user.id).first()
        if sp and sp.is_blacklisted:
            return jsonify({'error': 'Student account is blacklisted.'}), 403
    session.clear()
    session['user_id'] = user.id
    session['role'] = user.role
    return jsonify({'message': 'Login successful', 'user': {**user.to_dict(), **_role_extra(user)}}), 200


@auth_bp.route('/register/student', methods=['POST'])
def register_student():
    data = request.get_json() or {}
    for f in ['username', 'email', 'password', 'full_name', 'department', 'cgpa', 'year_of_study']:
        if not str(data.get(f, '')).strip():
            return jsonify({'error': f'{f} is required'}), 400
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already taken'}), 409
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 409
    u = User(username=data['username'], email=data['email'], role='student')
    u.set_password(data['password'])
    db.session.add(u)
    db.session.flush()
    sp = StudentProfile(user_id=u.id, full_name=data['full_name'],
                        department=data['department'], cgpa=float(data['cgpa']),
                        year_of_study=int(data['year_of_study']), phone=data.get('phone', ''))
    db.session.add(sp)
    db.session.commit()
    return jsonify({'message': 'Student registered successfully'}), 201


@auth_bp.route('/register/company', methods=['POST'])
def register_company():
    data = request.get_json() or {}
    for f in ['username', 'email', 'password', 'company_name', 'hr_contact']:
        if not str(data.get(f, '')).strip():
            return jsonify({'error': f'{f} is required'}), 400
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already taken'}), 409
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 409
    u = User(username=data['username'], email=data['email'], role='company')
    u.set_password(data['password'])
    db.session.add(u)
    db.session.flush()
    cp = CompanyProfile(user_id=u.id, company_name=data['company_name'],
                        hr_contact=data['hr_contact'], website=data.get('website', ''),
                        description=data.get('description', ''), approval_status='pending')
    db.session.add(cp)
    db.session.commit()
    return jsonify({'message': 'Company registered. Awaiting admin approval.'}), 201


@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out'}), 200


@auth_bp.route('/me', methods=['GET'])
def me():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        return jsonify({'error': 'User not found'}), 404
    return jsonify({'user': {**user.to_dict(), **_role_extra(user)}}), 200


def _role_extra(user):
    if user.role == 'company':
        cp = CompanyProfile.query.filter_by(user_id=user.id).first()
        return {'company_id': cp.id if cp else None,
                'company_name': cp.company_name if cp else None,
                'approval_status': cp.approval_status if cp else None,
                'is_blacklisted': cp.is_blacklisted if cp else False}
    if user.role == 'student':
        sp = StudentProfile.query.filter_by(user_id=user.id).first()
        return {'student_id': sp.id if sp else None,
                'full_name': sp.full_name if sp else None,
                'is_blacklisted': sp.is_blacklisted if sp else False}
    return {}
