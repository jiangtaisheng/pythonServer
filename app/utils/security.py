"""Security utilities for password hashing and token generation."""
import bcrypt
import secrets
import uuid


def hash_password(password: str) -> str:
    """Hash a password using bcrypt.

    Args:
        password: Plain text password

    Returns:
        Hashed password string
    """
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash.

    Args:
        password: Plain text password to verify
        hashed: Hashed password to compare against

    Returns:
        True if password matches, False otherwise
    """
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except (ValueError, TypeError):
        return False


def generate_token() -> str:
    """Generate a long-lived authentication token.

    Format: tk_<uuid4>_<random_hex>

    Returns:
        Token string
    """
    return f"tk_{uuid.uuid4().hex}_{secrets.token_hex(16)}"


def generate_sid() -> str:
    """Generate a short-lived session ID.

    Format: sid_<random_hex>

    Returns:
        Session ID string
    """
    return f"sid_{secrets.token_hex(32)}"


def generate_verification_code(length: int = 6) -> str:
    """Generate a numeric verification code.

    Args:
        length: Number of digits (default 6)

    Returns:
        Verification code string
    """
    return ''.join(secrets.choice('0123456789') for _ in range(length))
