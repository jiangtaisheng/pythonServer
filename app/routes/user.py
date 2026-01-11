"""User routes."""
from functools import wraps
from flask import Blueprint, request

from ..services import AuthService
from ..utils.response import success_response, error_response, ErrorCode

user_bp = Blueprint('user', __name__)


def require_auth(f):
    """Decorator to require SID authentication."""
    @wraps(f)
    def decorated(*args, **kwargs):
        sid = request.headers.get('X-SID', '').strip()

        if not sid:
            return error_response(ErrorCode.NOT_LOGGED_IN, 'Authentication required')

        is_valid, user = AuthService.validate_sid(sid)
        if not is_valid:
            return error_response(ErrorCode.INVALID_SID, 'Invalid or expired session')

        # Add user to request context
        request.current_user = user
        return f(*args, **kwargs)

    return decorated


@user_bp.route('/user/info', methods=['GET'])
@require_auth
def get_user_info():
    """Get current user information.

    Headers:
        X-SID: Session ID

    Returns:
        Success: {"code": 0, "message": "success", "data": {"id": ..., "username": ..., ...}}
        Error: {"code": error_code, "message": "error message", "data": null}
    """
    user = request.current_user
    return success_response(user.to_dict(), 'Success')
