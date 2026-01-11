"""Authentication routes."""
from flask import Blueprint, request

from ..services import AuthService, SMSService, WeChatService
from ..utils.response import success_response, error_response, ErrorCode
from ..utils.validators import (
    validate_username, validate_password, validate_phone, validate_login_type
)

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """User registration endpoint.

    Request body:
        {
            "username": "string",
            "password": "string"
        }

    Returns:
        Success: {"code": 0, "message": "success", "data": {"user_id": int}}
        Error: {"code": error_code, "message": "error message", "data": null}
    """
    data = request.get_json()
    if not data:
        return error_response(ErrorCode.PARAM_ERROR, 'Request body is required')

    username = data.get('username', '').strip()
    password = data.get('password', '')

    # Validate username
    is_valid, message = validate_username(username)
    if not is_valid:
        return error_response(ErrorCode.PARAM_ERROR, message)

    # Validate password
    is_valid, message = validate_password(password)
    if not is_valid:
        return error_response(ErrorCode.PARAM_ERROR, message)

    # Register user
    success, message, user = AuthService.register(username, password)
    if not success:
        return error_response(ErrorCode.USERNAME_EXISTS, message)

    return success_response({'user_id': user.id}, message)


@auth_bp.route('/login', methods=['POST'])
def login():
    """Multi-method login endpoint.

    Request body:
        Password login:
        {
            "login_type": "password",
            "username": "string",
            "password": "string"
        }

        SMS login:
        {
            "login_type": "sms",
            "phone": "string",
            "code": "string"
        }

        WeChat login:
        {
            "login_type": "wechat",
            "code": "string"
        }

    Returns:
        Success: {"code": 0, "message": "success", "data": {"token": "...", "sid": "...", "expires_at": "..."}}
        Error: {"code": error_code, "message": "error message", "data": null}
    """
    data = request.get_json()
    if not data:
        return error_response(ErrorCode.PARAM_ERROR, 'Request body is required')

    login_type = data.get('login_type', '').strip()

    # Validate login type
    is_valid, message = validate_login_type(login_type)
    if not is_valid:
        return error_response(ErrorCode.PARAM_ERROR, message)

    if login_type == 'password':
        return _login_password(data)
    elif login_type == 'sms':
        return _login_sms(data)
    elif login_type == 'wechat':
        return _login_wechat(data)


def _login_password(data: dict):
    """Handle password login."""
    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return error_response(ErrorCode.PARAM_ERROR, 'Username and password are required')

    success, message, login_data = AuthService.login_with_password(username, password)
    if not success:
        return error_response(ErrorCode.INVALID_CREDENTIALS, message)

    return success_response(login_data, message)


def _login_sms(data: dict):
    """Handle SMS verification code login."""
    phone = data.get('phone', '').strip()
    code = data.get('code', '').strip()

    # Validate phone
    is_valid, message = validate_phone(phone)
    if not is_valid:
        return error_response(ErrorCode.PARAM_ERROR, message)

    if not code:
        return error_response(ErrorCode.PARAM_ERROR, 'Verification code is required')

    # Verify SMS code
    is_valid, message = SMSService.verify_code(phone, code)
    if not is_valid:
        return error_response(ErrorCode.INVALID_SMS_CODE, message)

    # Login with phone
    success, message, login_data = AuthService.login_with_phone(phone)
    if not success:
        return error_response(ErrorCode.PARAM_ERROR, message)

    return success_response(login_data, message)


def _login_wechat(data: dict):
    """Handle WeChat OAuth login."""
    code = data.get('code', '').strip()

    if not code:
        return error_response(ErrorCode.PARAM_ERROR, 'WeChat code is required')

    # Get WeChat user info
    success, message, user_info = WeChatService.get_user_info(code)
    if not success:
        return error_response(ErrorCode.WECHAT_LOGIN_FAILED, message)

    # Login with WeChat
    success, message, login_data = AuthService.login_with_wechat(
        user_info['openid'],
        user_info
    )
    if not success:
        return error_response(ErrorCode.WECHAT_LOGIN_FAILED, message)

    return success_response(login_data, message)


@auth_bp.route('/auto-login', methods=['POST'])
def auto_login():
    """Auto login endpoint - exchange token for new SID.

    Request body:
        {
            "token": "string"
        }

    Returns:
        Success: {"code": 0, "message": "success", "data": {"sid": "...", "expires_at": "..."}}
        Error: {"code": error_code, "message": "error message", "data": null}
    """
    data = request.get_json()
    if not data:
        return error_response(ErrorCode.PARAM_ERROR, 'Request body is required')

    token = data.get('token', '').strip()
    if not token:
        return error_response(ErrorCode.PARAM_ERROR, 'Token is required')

    success, message, session_data = AuthService.auto_login(token)
    if not success:
        return error_response(ErrorCode.INVALID_TOKEN, message)

    return success_response(session_data, message)


@auth_bp.route('/sms/send', methods=['POST'])
def send_sms():
    """Send SMS verification code endpoint.

    Request body:
        {
            "phone": "string"
        }

    Returns:
        Success: {"code": 0, "message": "success", "data": {"sent": true}}
        Error: {"code": error_code, "message": "error message", "data": null}

    Note: In mock mode, the code is also returned in response for testing.
    """
    data = request.get_json()
    if not data:
        return error_response(ErrorCode.PARAM_ERROR, 'Request body is required')

    phone = data.get('phone', '').strip()

    # Validate phone
    is_valid, message = validate_phone(phone)
    if not is_valid:
        return error_response(ErrorCode.PARAM_ERROR, message)

    # Send code
    success, message, code = SMSService.send_code(phone)
    if not success:
        return error_response(ErrorCode.RATE_LIMIT_EXCEEDED, message)

    # Return code in mock mode for testing
    response_data = {'sent': True}
    from flask import current_app
    if current_app.config.get('DEBUG', False):
        response_data['code'] = code  # Only in debug mode

    return success_response(response_data, message)
