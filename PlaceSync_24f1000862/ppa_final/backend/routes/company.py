from flask import Blueprint, request, jsonify, session, current_app, send_from_directory
from functools import wraps
from datetime import datetime
from extensions import db
from models.database import CompanyProfile, PlacementDrive, Application, StudentProfile

company_bp = Blueprint('company', __name__)


def company_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'company':
            return jsonify({'error': 'Company access required'}), 403
        return f(*args, **kwargs)
    return decorated


def _get_company():
    return CompanyProfile.query.filter_by(user_id=session['user_id']).first()


@company_bp.route('/dashboard', methods=['GET'])
@company_required
def dashboard():
    co = _get_company()
    if not co:
        return jsonify({'error': 'Company profile not found'}), 404
    drives = PlacementDrive.query.filter_by(company_id=co.id).all()
    drives_data = []
    for d in drives:
        dd = d.to_dict()
        dd['applicant_count'] = Application.query.filter_by(drive_id=d.id).count()
        drives_data.append(dd)
    return jsonify({'company': co.to_dict(), 'drives': drives_data,
                    'total_drives': len(drives_data),
                    'total_applicants': sum(x['applicant_count'] for x in drives_data)}), 200


@company_bp.route('/profile', methods=['PUT'])
@company_required
def update_profile():
    data = request.get_json() or {}
    co = _get_company()
    co.hr_contact  = data.get('hr_contact',  co.hr_contact)
    co.website     = data.get('website',     co.website)
    co.description = data.get('description', co.description)
    db.session.commit()
    return jsonify({'message': 'Profile updated', 'company': co.to_dict()}), 200


@company_bp.route('/drives', methods=['GET'])
@company_required
def list_drives():
    co = _get_company()
    return jsonify([d.to_dict() for d in PlacementDrive.query.filter_by(company_id=co.id).all()]), 200


@company_bp.route('/drives', methods=['POST'])
@company_required
def create_drive():
    co = _get_company()
    if not co:
        return jsonify({'error': 'Company profile not found'}), 404
    if co.approval_status != 'approved':
        return jsonify({'error': 'Company must be approved before creating drives'}), 403
    if co.is_blacklisted:
        return jsonify({'error': 'Blacklisted companies cannot create drives'}), 403
    data = request.get_json() or {}
    for f in ('drive_name', 'job_title', 'application_deadline'):
        if not str(data.get(f, '')).strip():
            return jsonify({'error': f'{f} is required'}), 400
    try:
        deadline = datetime.fromisoformat(data['application_deadline'])
    except ValueError:
        return jsonify({'error': 'Invalid date format (use ISO 8601)'}), 400
    if deadline <= datetime.utcnow():
        return jsonify({'error': 'Application deadline must be in the future'}), 400
    drive = PlacementDrive(
        company_id=co.id, drive_name=data['drive_name'],
        job_title=data['job_title'], job_description=data.get('job_description', ''),
        eligibility_branch=data.get('eligibility_branch', ''),
        eligibility_cgpa=float(data.get('eligibility_cgpa') or 0),
        eligibility_year=(int(data['eligibility_year']) if data.get('eligibility_year') else None),
        salary=data.get('salary', ''), location=data.get('location', ''),
        application_deadline=deadline, status='pending'
    )
    db.session.add(drive)
    db.session.commit()
    return jsonify({'message': 'Drive created. Awaiting admin approval.',
                    'drive': drive.to_dict()}), 201


@company_bp.route('/drives/<int:did>/close', methods=['POST'])
@company_required
def close_drive(did):
    co = _get_company()
    drive = PlacementDrive.query.filter_by(id=did, company_id=co.id).first_or_404()
    drive.status = 'closed'
    db.session.commit()
    return jsonify({'message': 'Drive closed'}), 200


@company_bp.route('/drives/<int:did>/applications', methods=['GET'])
@company_required
def drive_applications(did):
    co = _get_company()
    drive = PlacementDrive.query.filter_by(id=did, company_id=co.id).first_or_404()
    apps = Application.query.filter_by(drive_id=drive.id).all()
    return jsonify({'drive': drive.to_dict(), 'applications': [a.to_dict() for a in apps]}), 200


@company_bp.route('/applications/<int:aid>/status', methods=['PUT'])
@company_required
def update_status(aid):
    allowed = ('applied', 'shortlisted', 'waiting', 'selected', 'rejected')
    data = request.get_json() or {}
    new_status = data.get('status')
    if new_status not in allowed:
        return jsonify({'error': f'status must be one of {allowed}'}), 400
    app_rec = Application.query.get_or_404(aid)
    co = _get_company()
    drive = PlacementDrive.query.filter_by(id=app_rec.drive_id, company_id=co.id).first()
    if not drive:
        return jsonify({'error': 'Unauthorized'}), 403
    app_rec.status         = new_status
    app_rec.interview_type = data.get('interview_type', app_rec.interview_type)
    app_rec.remarks        = data.get('remarks', app_rec.remarks)
    if data.get('interview_date'):
        try:
            app_rec.interview_date = datetime.fromisoformat(data['interview_date'])
        except ValueError:
            pass
    db.session.commit()
    return jsonify({'message': 'Status updated', 'application': app_rec.to_dict()}), 200


@company_bp.route('/students/<int:sid>', methods=['GET'])
@company_required
def student_detail(sid):
    co = _get_company()
    app_rec = Application.query.join(PlacementDrive).filter(
        Application.student_id == sid, PlacementDrive.company_id == co.id
    ).first()
    if not app_rec:
        return jsonify({'error': 'Unauthorized or not found'}), 403
    student = StudentProfile.query.get_or_404(sid)
    return jsonify({'student': student.to_dict(), 'application': app_rec.to_dict()}), 200


@company_bp.route('/students/<int:sid>/resume', methods=['GET'])
@company_required
def student_resume(sid):
    co = _get_company()
    applied = Application.query.join(PlacementDrive).filter(
        Application.student_id == sid, PlacementDrive.company_id == co.id
    ).first()
    if not applied:
        return jsonify({'error': 'Unauthorized'}), 403
    student = StudentProfile.query.get_or_404(sid)
    if not student.resume_filename:
        return jsonify({'error': 'No resume uploaded'}), 404
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], student.resume_filename)
