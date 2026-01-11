"""Token model for long-lived authentication."""
from datetime import datetime
from .. import db


class Token(db.Model):
    """Token model for persistent login."""

    __tablename__ = 'tokens'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    token = db.Column(db.String(128), unique=True, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=True)  # Null means never expires

    def __repr__(self):
        return f'<Token {self.token[:16]}...>'

    def is_valid(self):
        """Check if token is still valid."""
        if self.expires_at is None:
            return True
        return datetime.utcnow() < self.expires_at
