from flask import Blueprint, request, jsonify, session
from functools import wraps
from extensions import db, cache
from models.database import User, StudentProfile, CompanyProfile, PlacementDrive, Application

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    return jsonify({
        'total_students':     StudentProfile.query.count(),
        'total_companies':    CompanyProfile.query.count(),
        'total_drives':       PlacementDrive.query.count(),
        'total_applications': Application.query.count(),
        'pending_companies':  CompanyProfile.query.filter_by(approval_status='pending').count(),
        'pending_drives':     PlacementDrive.query.filter_by(status='pending').count(),
        'selected_students':  Application.query.filter_by(status='selected').count()
    }), 200


@admin_bp.route('/companies', methods=['GET'])
@admin_required
def list_companies():
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    q = CompanyProfile.query.join(User, CompanyProfile.user_id == User.id)
    if search:
        q = q.filter(db.or_(CompanyProfile.company_name.ilike(f'%{search}%'),
                             User.email.ilike(f'%{search}%')))
    if status:
        q = q.filter(CompanyProfile.approval_status == status)
    return jsonify([c.to_dict() for c in q.all()]), 200


@admin_bp.route('/companies/<int:cid>/approve', methods=['POST'])
@admin_required
def approve_company(cid):
    c = CompanyProfile.query.get_or_404(cid)
    c.approval_status = 'approved'
    db.session.commit()
    return jsonify({'message': 'Company approved'}), 200


@admin_bp.route('/companies/<int:cid>/reject', methods=['POST'])
@admin_required
def reject_company(cid):
    c = CompanyProfile.query.get_or_404(cid)
    c.approval_status = 'rejected'
    db.session.commit()
    return jsonify({'message': 'Company rejected'}), 200


@admin_bp.route('/companies/<int:cid>/blacklist', methods=['POST'])
@admin_required
def blacklist_company(cid):
    data = request.get_json() or {}
    c = CompanyProfile.query.get_or_404(cid)
    c.is_blacklisted = True
    c.blacklist_reason = data.get('reason', 'Blacklisted by admin')
    for d in c.drives:
        if d.status in ('pending', 'approved'):
            d.status = 'closed'
    db.session.commit()
    cache.delete('approved_drives')
    return jsonify({'message': 'Company blacklisted; all drives cancelled'}), 200


@admin_bp.route('/companies/<int:cid>/unblacklist', methods=['POST'])
@admin_required
def unblacklist_company(cid):
    c = CompanyProfile.query.get_or_404(cid)
    c.is_blacklisted = False
    c.blacklist_reason = None
    db.session.commit()
    return jsonify({'message': 'Company unblacklisted'}), 200


@admin_bp.route('/students', methods=['GET'])
@admin_required
def list_students():
    search = request.args.get('search', '').strip()
    q = StudentProfile.query.join(User, StudentProfile.user_id == User.id)
    if search:
        q = q.filter(db.or_(StudentProfile.full_name.ilike(f'%{search}%'),
                             StudentProfile.department.ilike(f'%{search}%'),
                             User.email.ilike(f'%{search}%')))
    return jsonify([s.to_dict() for s in q.all()]), 200


@admin_bp.route('/students/<int:sid>/blacklist', methods=['POST'])
@admin_required
def blacklist_student(sid):
    data = request.get_json() or {}
    s = StudentProfile.query.get_or_404(sid)
    s.is_blacklisted = True
    s.blacklist_reason = data.get('reason', 'Blacklisted by admin')
    s.user.is_active = False
    db.session.commit()
    return jsonify({'message': 'Student blacklisted'}), 200


@admin_bp.route('/students/<int:sid>/unblacklist', methods=['POST'])
@admin_required
def unblacklist_student(sid):
    s = StudentProfile.query.get_or_404(sid)
    s.is_blacklisted = False
    s.blacklist_reason = None
    s.user.is_active = True
    db.session.commit()
    return jsonify({'message': 'Student unblacklisted'}), 200


@admin_bp.route('/drives', methods=['GET'])
@admin_required
def list_drives():
    status = request.args.get('status', '').strip()
    q = PlacementDrive.query
    if status:
        q = q.filter(PlacementDrive.status == status)
    return jsonify([d.to_dict() for d in q.all()]), 200


@admin_bp.route('/drives/<int:did>/approve', methods=['POST'])
@admin_required
def approve_drive(did):
    d = PlacementDrive.query.get_or_404(did)
    d.status = 'approved'
    db.session.commit()
    cache.delete('approved_drives')
    return jsonify({'message': 'Drive approved'}), 200


@admin_bp.route('/drives/<int:did>/reject', methods=['POST'])
@admin_required
def reject_drive(did):
    d = PlacementDrive.query.get_or_404(did)
    d.status = 'rejected'
    db.session.commit()
    return jsonify({'message': 'Drive rejected'}), 200


@admin_bp.route('/drives/<int:did>/close', methods=['POST'])
@admin_required
def close_drive(did):
    d = PlacementDrive.query.get_or_404(did)
    d.status = 'closed'
    db.session.commit()
    cache.delete('approved_drives')
    return jsonify({'message': 'Drive marked complete'}), 200


@admin_bp.route('/applications', methods=['GET'])
@admin_required
def list_applications():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    pag = Application.query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({'applications': [a.to_dict() for a in pag.items],
                    'total': pag.total, 'pages': pag.pages, 'page': pag.page}), 200


@admin_bp.route('/stats', methods=['GET'])
@admin_required
@cache.cached(timeout=300, key_prefix='admin_stats')
def stats():
    from sqlalchemy import func
    from datetime import datetime, timedelta
    status_counts = db.session.query(Application.status, func.count(Application.id)).group_by(Application.status).all()
    top_companies = db.session.query(
        CompanyProfile.company_name, func.count(Application.id).label('cnt')
    ).join(PlacementDrive, PlacementDrive.company_id == CompanyProfile.id)\
     .join(Application, Application.drive_id == PlacementDrive.id)\
     .group_by(CompanyProfile.company_name).order_by(db.desc('cnt')).limit(5).all()
    six_ago = datetime.utcnow() - timedelta(days=180)
    monthly = db.session.query(
        func.strftime('%Y-%m', PlacementDrive.created_at).label('month'),
        func.count(PlacementDrive.id)
    ).filter(PlacementDrive.created_at >= six_ago).group_by('month').all()
    return jsonify({
        'status_breakdown': [{'status': s, 'count': c} for s, c in status_counts],
        'top_companies':    [{'company': c, 'applications': n} for c, n in top_companies],
        'monthly_drives':   [{'month': m, 'count': c} for m, c in monthly]
    }), 200
