"""Action logging endpoint - port of POST /api/actions from server.ts."""

from flask import Blueprint, request, jsonify
from models import db, ActionLog

actions_bp = Blueprint('actions', __name__, url_prefix='/api')


@actions_bp.route('/actions', methods=['POST'])
def log_action():
    data = request.get_json(silent=True) or {}
    action = ActionLog(
        username=data.get('username') or 'Guest',
        action_type=data.get('actionType') or 'general',
        description=data.get('description') or 'Executed system operation.',
    )
    db.session.add(action)
    db.session.commit()
    return jsonify({'success': True, 'action': action.to_dict()})
