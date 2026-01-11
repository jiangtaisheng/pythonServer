"""Authentication service."""
from datetime import datetime, timedelta
from typing import Optional, Tuple
from flask import current_app

from .. import db
from ..models import User, Token, Session
from ..utils.security import hash_password, verify_password, generate_token, generate_sid


class AuthService:
    """Service for user authentication operations."""

    @staticmethod
    def register(username: str, password: str) -> Tuple[bool, str, Optional[User]]:
        """Register a new user with username and password.

        Args:
            username: Unique username
            password: Plain text password

        Returns:
            Tuple of (success, message, user)
        """
        # Check if username already exists
        if User.query.filter_by(username=username).first():
            return False, 'Username already exists', None

        # Create new user
        user = User(
            username=username,
            password_hash=hash_password(password)
        )
        db.session.add(user)
        db.session.commit()

        return True, 'Registration successful', user

    @staticmethod
    def login_with_password(username: str, password: str) -> Tuple[bool, str, Optional[dict]]:
        """Authenticate user with username and password.

        Args:
            username: Username
            password: Plain text password

        Returns:
            Tuple of (success, message, login_data)
        """
        user = User.query.filter_by(username=username).first()

        if not user or not user.password_hash:
            return False, 'Invalid username or password', None

        if not verify_password(password, user.password_hash):
            return False, 'Invalid username or password', None

        # Generate token and session
        login_data = AuthService._create_login_session(user)
        return True, 'Login successful', login_data

    @staticmethod
    def login_with_phone(phone: str) -> Tuple[bool, str, Optional[dict]]:
        """Login or register user with phone number (after SMS verification).

        Args:
            phone: Verified phone number

        Returns:
            Tuple of (success, message, login_data)
        """
        user = User.query.filter_by(phone=phone).first()

        if not user:
            # Auto-register for new phone users
            user = User(phone=phone)
            db.session.add(user)
            db.session.commit()

        # Generate token and session
        login_data = AuthService._create_login_session(user)
        return True, 'Login successful', login_data

    @staticmethod
    def login_with_wechat(openid: str, user_info: dict = None) -> Tuple[bool, str, Optional[dict]]:
        """Login or register user with WeChat OpenID.

        Args:
            openid: WeChat OpenID
            user_info: Optional user info from WeChat

        Returns:
            Tuple of (success, message, login_data)
        """
        user = User.query.filter_by(wechat_openid=openid).first()

        if not user:
            # Auto-register for new WeChat users
            user = User(wechat_openid=openid)
            db.session.add(user)
            db.session.commit()

        # Generate token and session
        login_data = AuthService._create_login_session(user)
        return True, 'Login successful', login_data

    @staticmethod
    def auto_login(token_str: str) -> Tuple[bool, str, Optional[dict]]:
        """Refresh session using token.

        Args:
            token_str: Authentication token

        Returns:
            Tuple of (success, message, session_data)
        """
        token = Token.query.filter_by(token=token_str).first()

        if not token or not token.is_valid():
            return False, 'Invalid or expired token', None

        # Generate new session
        session_data = AuthService._create_session(token.user)
        return True, 'Auto login successful', session_data

    @staticmethod
    def validate_sid(sid: str) -> Tuple[bool, Optional[User]]:
        """Validate session ID and return associated user.

        Args:
            sid: Session ID

        Returns:
            Tuple of (is_valid, user)
        """
        session = Session.query.filter_by(sid=sid).first()

        if not session or not session.is_valid():
            return False, None

        return True, session.user

    @staticmethod
    def _create_login_session(user: User) -> dict:
        """Create token and session for user.

        Args:
            user: User object

        Returns:
            Dict with token, sid, and expires_at
        """
        # Create token
        token_expire_days = current_app.config.get('TOKEN_EXPIRE_DAYS', 0)
        token_expires_at = None
        if token_expire_days > 0:
            token_expires_at = datetime.utcnow() + timedelta(days=token_expire_days)

        token = Token(
            user_id=user.id,
            token=generate_token(),
            expires_at=token_expires_at
        )
        db.session.add(token)

        # Create session
        sid_expire_minutes = current_app.config.get('SID_EXPIRE_MINUTES', 30)
        session_expires_at = datetime.utcnow() + timedelta(minutes=sid_expire_minutes)

        session = Session(
            user_id=user.id,
            sid=generate_sid(),
            expires_at=session_expires_at
        )
        db.session.add(session)
        db.session.commit()

        return {
            'token': token.token,
            'sid': session.sid,
            'expires_at': session_expires_at.isoformat()
        }

    @staticmethod
    def _create_session(user: User) -> dict:
        """Create only session for user (for auto-login).

        Args:
            user: User object

        Returns:
            Dict with sid and expires_at
        """
        sid_expire_minutes = current_app.config.get('SID_EXPIRE_MINUTES', 30)
        session_expires_at = datetime.utcnow() + timedelta(minutes=sid_expire_minutes)

        session = Session(
            user_id=user.id,
            sid=generate_sid(),
            expires_at=session_expires_at
        )
        db.session.add(session)
        db.session.commit()

        return {
            'sid': session.sid,
            'expires_at': session_expires_at.isoformat()
        }
