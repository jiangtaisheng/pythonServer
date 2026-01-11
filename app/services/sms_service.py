"""SMS verification service (Mock implementation)."""
import time
from typing import Tuple
from flask import current_app

from ..utils.security import generate_verification_code


class SMSService:
    """Service for SMS verification code operations.

    This is a mock implementation. Replace with actual SMS provider
    (Aliyun, Tencent Cloud, etc.) in production.
    """

    # In-memory storage for verification codes
    # Format: {phone: (code, expire_timestamp, send_timestamps)}
    _codes = {}
    _send_history = {}  # {phone: [timestamp1, timestamp2, ...]}

    @classmethod
    def send_code(cls, phone: str) -> Tuple[bool, str, str]:
        """Send verification code to phone number.

        Args:
            phone: Phone number

        Returns:
            Tuple of (success, message, code)
            Note: code is returned for testing/mock purposes only
        """
        # Check rate limiting
        is_allowed, message = cls._check_rate_limit(phone)
        if not is_allowed:
            return False, message, ''

        # Generate code
        code_length = current_app.config.get('SMS_CODE_LENGTH', 6)
        code = generate_verification_code(code_length)

        # Store code with expiry
        expire_seconds = current_app.config.get('SMS_CODE_EXPIRE_SECONDS', 300)
        expire_time = time.time() + expire_seconds
        cls._codes[phone] = (code, expire_time)

        # Record send time for rate limiting
        if phone not in cls._send_history:
            cls._send_history[phone] = []
        cls._send_history[phone].append(time.time())

        # TODO: Actually send SMS via provider
        # For now, just log it
        print(f"[MOCK SMS] Sending code {code} to {phone}")

        return True, 'Verification code sent', code

    @classmethod
    def verify_code(cls, phone: str, code: str) -> Tuple[bool, str]:
        """Verify SMS code.

        Args:
            phone: Phone number
            code: Verification code

        Returns:
            Tuple of (is_valid, message)
        """
        if phone not in cls._codes:
            return False, 'Verification code not found or expired'

        stored_code, expire_time = cls._codes[phone]

        # Check expiry
        if time.time() > expire_time:
            del cls._codes[phone]
            return False, 'Verification code expired'

        # Check code
        if stored_code != code:
            return False, 'Invalid verification code'

        # Clear used code
        del cls._codes[phone]
        return True, 'Verification successful'

    @classmethod
    def _check_rate_limit(cls, phone: str) -> Tuple[bool, str]:
        """Check SMS sending rate limit.

        Rules:
        - Max 1 SMS per minute
        - Max 10 SMS per day

        Args:
            phone: Phone number

        Returns:
            Tuple of (is_allowed, message)
        """
        now = time.time()
        minute_ago = now - 60
        day_ago = now - 86400

        if phone not in cls._send_history:
            return True, ''

        # Clean old history
        cls._send_history[phone] = [
            t for t in cls._send_history[phone] if t > day_ago
        ]

        history = cls._send_history[phone]

        # Check per-minute limit
        per_minute_limit = current_app.config.get('SMS_RATE_LIMIT_PER_MINUTE', 1)
        recent_sends = sum(1 for t in history if t > minute_ago)
        if recent_sends >= per_minute_limit:
            return False, 'Please wait 1 minute before requesting another code'

        # Check per-day limit
        per_day_limit = current_app.config.get('SMS_RATE_LIMIT_PER_DAY', 10)
        if len(history) >= per_day_limit:
            return False, 'Daily SMS limit reached, please try again tomorrow'

        return True, ''

    @classmethod
    def clear_expired(cls):
        """Clear expired codes and old history."""
        now = time.time()
        day_ago = now - 86400

        # Clear expired codes
        cls._codes = {
            phone: (code, expire)
            for phone, (code, expire) in cls._codes.items()
            if expire > now
        }

        # Clear old history
        cls._send_history = {
            phone: [t for t in times if t > day_ago]
            for phone, times in cls._send_history.items()
        }
        cls._send_history = {
            phone: times
            for phone, times in cls._send_history.items()
            if times
        }
