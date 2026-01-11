"""Session model for short-lived authentication."""
from datetime import datetime
from .. import db


class Session(db.Model):
    """Session model for active user sessions."""

    __tablename__ = 'sessions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    sid = db.Column(db.String(128), unique=True, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)

    def __repr__(self):
        return f'<Session {self.sid[:16]}...>'

    def is_valid(self):
        """Check if session is still valid."""
        return datetime.utcnow() < self.expires_at
