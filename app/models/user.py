"""User model."""
from datetime import datetime
from .. import db


class User(db.Model):
    """User model for authentication."""

    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=True, index=True)
    password_hash = db.Column(db.String(128), nullable=True)  # Nullable for WeChat-only users
    phone = db.Column(db.String(20), unique=True, nullable=True, index=True)
    wechat_openid = db.Column(db.String(128), unique=True, nullable=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    tokens = db.relationship('Token', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    sessions = db.relationship('Session', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.username or self.phone or self.wechat_openid}>'

    def to_dict(self, mask_phone=True):
        """Convert user to dictionary."""
        phone = self.phone
        if phone and mask_phone:
            # Mask phone number: 138****1234
            phone = phone[:3] + '****' + phone[-4:] if len(phone) >= 7 else phone

        return {
            'id': self.id,
            'username': self.username,
            'phone': phone,
            'has_wechat': self.wechat_openid is not None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
