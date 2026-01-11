"""Unified response format utilities."""
from flask import jsonify
from enum import IntEnum


class ErrorCode(IntEnum):
    """Error codes for API responses."""
    SUCCESS = 0

    # Parameter errors (1xxx)
    PARAM_ERROR = 1001
    USERNAME_EXISTS = 1002
    PHONE_EXISTS = 1003

    # Authentication errors (2xxx)
    INVALID_CREDENTIALS = 2001
    INVALID_SMS_CODE = 2002
    WECHAT_LOGIN_FAILED = 2003

    # Session/Token errors (3xxx)
    INVALID_TOKEN = 3001
    INVALID_SID = 3002
    NOT_LOGGED_IN = 3003

    # Rate limiting (4xxx)
    RATE_LIMIT_EXCEEDED = 4001


ERROR_MESSAGES = {
    ErrorCode.SUCCESS: 'success',
    ErrorCode.PARAM_ERROR: 'Parameter error',
    ErrorCode.USERNAME_EXISTS: 'Username already exists',
    ErrorCode.PHONE_EXISTS: 'Phone number already registered',
    ErrorCode.INVALID_CREDENTIALS: 'Invalid username or password',
    ErrorCode.INVALID_SMS_CODE: 'Invalid or expired verification code',
    ErrorCode.WECHAT_LOGIN_FAILED: 'WeChat login failed',
    ErrorCode.INVALID_TOKEN: 'Invalid or expired token',
    ErrorCode.INVALID_SID: 'Invalid or expired session',
    ErrorCode.NOT_LOGGED_IN: 'Not logged in',
    ErrorCode.RATE_LIMIT_EXCEEDED: 'Rate limit exceeded, please try again later',
}


def success_response(data=None, message='success'):
    """Create a success response.

    Args:
        data: Response data (dict or None)
        message: Success message

    Returns:
        Flask JSON response
    """
    return jsonify({
        'code': ErrorCode.SUCCESS,
        'message': message,
        'data': data
    })


def error_response(code: ErrorCode, message: str = None):
    """Create an error response.

    Args:
        code: Error code from ErrorCode enum
        message: Optional custom message (uses default if not provided)

    Returns:
        Flask JSON response
    """
    if message is None:
        message = ERROR_MESSAGES.get(code, 'Unknown error')

    return jsonify({
        'code': code,
        'message': message,
        'data': None
    })
