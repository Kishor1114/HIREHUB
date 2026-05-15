from flask import Blueprint, request, jsonify, session, current_app, send_from_directory
from functools import wraps
from werkzeug.utils import secure_filename
from datetime import datetime
import os
from extensions import db, cache
from models.database import StudentProfile, PlacementDrive, Application, CompanyProfile

student_bp = Blueprint('student', __name__)
ALLOWED_EXT = {'pdf', 'doc', 'docx'}


def student_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'student':
            return jsonify({'error': 'Student access required'}), 403
        return f(*args, **kwargs)
    return decorated


def _get_student():
    return StudentProfile.query.filter_by(user_id=session['user_id']).first()


def _allowed(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT


@student_bp.route('/dashboard', methods=['GET'])
@student_required
def dashboard():
    s = _get_student()
    if not s:
        return jsonify({'error': 'Profile not found'}), 404
    applied_ids = {a.drive_id for a in s.applications}
    now = datetime.utcnow()
    available = []
    for d in PlacementDrive.query.filter_by(status='approved').all():
        if d.application_deadline and d.application_deadline < now:
            continue
        if d.id in applied_ids:
            continue
        available.append(d.to_dict())
    return jsonify({'student': s.to_dict(), 'available_drives': available,
                    'applications': [a.to_dict() for a in s.applications]}), 200


@student_bp.route('/profile', methods=['PUT'])
@student_required
def update_profile():
    data = request.get_json() or {}
    s = _get_student()
    s.full_name     = data.get('full_name',     s.full_name)
    s.department    = data.get('department',    s.department)
    s.cgpa          = float(data.get('cgpa',    s.cgpa))
    s.year_of_study = int(data.get('year_of_study', s.year_of_study))
    s.phone         = data.get('phone',         s.phone)
    db.session.commit()
    return jsonify({'message': 'Profile updated', 'student': s.to_dict()}), 200


@student_bp.route('/resume', methods=['POST'])
@student_required
def upload_resume():
    if 'resume' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    f = request.files['resume']
    if not f.filename:
        return jsonify({'error': 'No file selected'}), 400
    if not _allowed(f.filename):
        return jsonify({'error': 'Only PDF/DOC/DOCX allowed'}), 400
    s = _get_student()
    filename = secure_filename(f'student_{s.id}_{f.filename}')
    f.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
    s.resume_filename = filename
    db.session.commit()
    return jsonify({'message': 'Resume uploaded', 'filename': filename}), 200


@student_bp.route('/resume/<path:filename>', methods=['GET'])
def serve_resume(filename):
    from flask import current_app
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)


@student_bp.route('/apply/<int:drive_id>', methods=['POST'])
@student_required
def apply(drive_id):
    s = _get_student()
    if not s:
        return jsonify({'error': 'Profile not found'}), 404
    if s.is_blacklisted:
        return jsonify({'error': 'Blacklisted students cannot apply'}), 403
    drive = PlacementDrive.query.get_or_404(drive_id)
    if drive.status != 'approved':
        return jsonify({'error': 'Drive is not open for applications'}), 400
    now = datetime.utcnow()
    if drive.application_deadline and drive.application_deadline < now:
        return jsonify({'error': 'Application deadline has passed'}), 400
    if drive.eligibility_cgpa and s.cgpa < drive.eligibility_cgpa:
        return jsonify({'error': f'Minimum CGPA required: {drive.eligibility_cgpa}'}), 400
    if drive.eligibility_year and s.year_of_study != drive.eligibility_year:
        return jsonify({'error': f'Only Year-{drive.eligibility_year} students eligible'}), 400
    if drive.eligibility_branch:
        allowed = [b.strip().lower() for b in drive.eligibility_branch.split(',')]
        if s.department and s.department.lower() not in allowed:
            return jsonify({'error': f'Branch not eligible. Allowed: {drive.eligibility_branch}'}), 400
    if Application.query.filter_by(student_id=s.id, drive_id=drive_id).first():
        return jsonify({'error': 'Already applied for this drive'}), 409
    app_rec = Application(student_id=s.id, drive_id=drive_id)
    db.session.add(app_rec)
    db.session.commit()
    cache.delete(f'student_apps_{s.id}')
    return jsonify({'message': 'Applied successfully', 'application': app_rec.to_dict()}), 201


@student_bp.route('/applications', methods=['GET'])
@student_required
def my_applications():
    s = _get_student()
    key = f'student_apps_{s.id}'
    cached = cache.get(key)
    if cached is not None:
        return jsonify(cached), 200
    apps = [a.to_dict() for a in Application.query.filter_by(student_id=s.id).all()]
    cache.set(key, apps, timeout=120)
    return jsonify(apps), 200


@student_bp.route('/applications/export', methods=['POST'])
@student_required
def export_applications():
    from tasks import export_student_csv
    s = _get_student()
    if not s:
        return jsonify({'error': 'Profile not found'}), 404
    task = export_student_csv.delay(s.id, s.user.email)
    return jsonify({'message': 'Export queued. You will receive an email shortly.',
                    'task_id': task.id}), 202


@student_bp.route('/drives', methods=['GET'])
@student_required
def browse_drives():
    search = request.args.get('search', '').strip()
    s = _get_student()
    now = datetime.utcnow()
    q = PlacementDrive.query.filter_by(status='approved')
    if search:
        q = q.join(CompanyProfile, PlacementDrive.company_id == CompanyProfile.id).filter(
            db.or_(PlacementDrive.job_title.ilike(f'%{search}%'),
                   PlacementDrive.drive_name.ilike(f'%{search}%'),
                   CompanyProfile.company_name.ilike(f'%{search}%')))
    result = []
    for d in q.all():
        if d.application_deadline and d.application_deadline < now:
            continue
        dd = d.to_dict()
        dd['already_applied'] = Application.query.filter_by(
            student_id=s.id, drive_id=d.id).first() is not None
        result.append(dd)
    return jsonify(result), 200


@student_bp.route('/companies/<int:cid>', methods=['GET'])
@student_required
def company_overview(cid):
    co = CompanyProfile.query.get_or_404(cid)
    drives = PlacementDrive.query.filter_by(company_id=co.id, status='approved').all()
    return jsonify({'company': co.to_dict(),
                    'current_drives': [d.to_dict() for d in drives]}), 200
