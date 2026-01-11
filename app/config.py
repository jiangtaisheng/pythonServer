"""Application configuration management."""
import os
from datetime import timedelta


class Config:
    """Base configuration."""

    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session
    SID_EXPIRE_MINUTES = int(os.environ.get('SID_EXPIRE_MINUTES', 30))

    # Token
    TOKEN_EXPIRE_DAYS = int(os.environ.get('TOKEN_EXPIRE_DAYS', 0))  # 0 means never expire

    # SMS Verification Code
    SMS_CODE_EXPIRE_SECONDS = int(os.environ.get('SMS_CODE_EXPIRE_SECONDS', 300))  # 5 minutes
    SMS_CODE_LENGTH = 6

    # Rate Limiting
    LOGIN_MAX_ATTEMPTS = int(os.environ.get('LOGIN_MAX_ATTEMPTS', 5))
    LOGIN_LOCKOUT_MINUTES = int(os.environ.get('LOGIN_LOCKOUT_MINUTES', 15))
    SMS_RATE_LIMIT_PER_MINUTE = 1
    SMS_RATE_LIMIT_PER_DAY = 10

    # WeChat (Mock by default)
    WECHAT_APP_ID = os.environ.get('WECHAT_APP_ID', 'mock_app_id')
    WECHAT_APP_SECRET = os.environ.get('WECHAT_APP_SECRET', 'mock_app_secret')
    WECHAT_MOCK_MODE = os.environ.get('WECHAT_MOCK_MODE', 'true').lower() == 'true'


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///dev.db'


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False


class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
