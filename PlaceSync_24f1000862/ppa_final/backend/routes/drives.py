from flask import Blueprint, jsonify
from extensions import cache
from models.database import PlacementDrive

drives_bp = Blueprint('drives', __name__)


@drives_bp.route('/', methods=['GET'])
@cache.cached(timeout=180, key_prefix='approved_drives')
def list_approved():
    return jsonify([d.to_dict() for d in PlacementDrive.query.filter_by(status='approved').all()]), 200


@drives_bp.route('/<int:did>', methods=['GET'])
def drive_detail(did):
    return jsonify(PlacementDrive.query.get_or_404(did).to_dict()), 200
