from __future__ import annotations
"""Request validators."""
import re


def validate_username(username: str) -> tuple[bool, str]:
    """Validate username format.

    Rules:
    - 3-20 characters
    - Alphanumeric and underscores only
    - Must start with a letter

    Args:
        username: Username to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not username:
        return False, 'Username is required'

    if len(username) < 3:
        return False, 'Username must be at least 3 characters'

    if len(username) > 20:
        return False, 'Username must be at most 20 characters'

    if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*$', username):
        return False, 'Username must start with a letter and contain only letters, numbers, and underscores'

    return True, ''


def validate_password(password: str) -> tuple[bool, str]:
    """Validate password format.

    Rules:
    - 6-32 characters
    - At least one letter and one number

    Args:
        password: Password to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not password:
        return False, 'Password is required'

    if len(password) < 6:
        return False, 'Password must be at least 6 characters'

    if len(password) > 32:
        return False, 'Password must be at most 32 characters'

    if not re.search(r'[a-zA-Z]', password):
        return False, 'Password must contain at least one letter'

    if not re.search(r'\d', password):
        return False, 'Password must contain at least one number'

    return True, ''


def validate_phone(phone: str) -> tuple[bool, str]:
    """Validate phone number format (China mobile).

    Rules:
    - 11 digits
    - Starts with 1

    Args:
        phone: Phone number to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not phone:
        return False, 'Phone number is required'

    # Remove any spaces or dashes
    phone = re.sub(r'[\s-]', '', phone)

    if not re.match(r'^1[3-9]\d{9}$', phone):
        return False, 'Invalid phone number format'

    return True, ''


def validate_login_type(login_type: str) -> tuple[bool, str]:
    """Validate login type.

    Args:
        login_type: Login type to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    valid_types = ['password', 'sms', 'wechat']
    if login_type not in valid_types:
        return False, f'Invalid login type. Must be one of: {", ".join(valid_types)}'
    return True, ''
