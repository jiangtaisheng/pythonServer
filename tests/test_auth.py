"""Tests for authentication API endpoints."""
import pytest
from app import create_app, db
from app.models import User


@pytest.fixture
def app():
    """Create application for testing."""
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


class TestRegister:
    """Tests for /api/register endpoint."""

    def test_register_success(self, client):
        """Test successful user registration."""
        response = client.post('/api/register', json={
            'username': 'testuser',
            'password': 'test123'
        })
        data = response.get_json()

        assert response.status_code == 200
        assert data['code'] == 0
        assert 'user_id' in data['data']

    def test_register_duplicate_username(self, client):
        """Test registration with duplicate username."""
        # First registration
        client.post('/api/register', json={
            'username': 'testuser',
            'password': 'test123'
        })

        # Second registration with same username
        response = client.post('/api/register', json={
            'username': 'testuser',
            'password': 'test456'
        })
        data = response.get_json()

        assert data['code'] == 1002  # USERNAME_EXISTS

    def test_register_invalid_username(self, client):
        """Test registration with invalid username."""
        response = client.post('/api/register', json={
            'username': 'ab',  # Too short
            'password': 'test123'
        })
        data = response.get_json()

        assert data['code'] == 1001  # PARAM_ERROR

    def test_register_invalid_password(self, client):
        """Test registration with invalid password."""
        response = client.post('/api/register', json={
            'username': 'testuser',
            'password': '12345'  # No letter
        })
        data = response.get_json()

        assert data['code'] == 1001  # PARAM_ERROR


class TestLogin:
    """Tests for /api/login endpoint."""

    def test_password_login_success(self, client):
        """Test successful password login."""
        # Register first
        client.post('/api/register', json={
            'username': 'testuser',
            'password': 'test123'
        })

        # Login
        response = client.post('/api/login', json={
            'login_type': 'password',
            'username': 'testuser',
            'password': 'test123'
        })
        data = response.get_json()

        assert response.status_code == 200
        assert data['code'] == 0
        assert 'token' in data['data']
        assert 'sid' in data['data']
        assert 'expires_at' in data['data']

    def test_password_login_wrong_password(self, client):
        """Test login with wrong password."""
        # Register first
        client.post('/api/register', json={
            'username': 'testuser',
            'password': 'test123'
        })

        # Login with wrong password
        response = client.post('/api/login', json={
            'login_type': 'password',
            'username': 'testuser',
            'password': 'wrongpassword'
        })
        data = response.get_json()

        assert data['code'] == 2001  # INVALID_CREDENTIALS

    def test_wechat_login_mock(self, client):
        """Test WeChat login with mock code."""
        response = client.post('/api/login', json={
            'login_type': 'wechat',
            'code': 'mock_test_code'
        })
        data = response.get_json()

        assert response.status_code == 200
        assert data['code'] == 0
        assert 'token' in data['data']


class TestAutoLogin:
    """Tests for /api/auto-login endpoint."""

    def test_auto_login_success(self, client):
        """Test successful auto login."""
        # Register and login first
        client.post('/api/register', json={
            'username': 'testuser',
            'password': 'test123'
        })
        login_response = client.post('/api/login', json={
            'login_type': 'password',
            'username': 'testuser',
            'password': 'test123'
        })
        token = login_response.get_json()['data']['token']

        # Auto login
        response = client.post('/api/auto-login', json={
            'token': token
        })
        data = response.get_json()

        assert response.status_code == 200
        assert data['code'] == 0
        assert 'sid' in data['data']

    def test_auto_login_invalid_token(self, client):
        """Test auto login with invalid token."""
        response = client.post('/api/auto-login', json={
            'token': 'invalid_token'
        })
        data = response.get_json()

        assert data['code'] == 3001  # INVALID_TOKEN


class TestUserInfo:
    """Tests for /api/user/info endpoint."""

    def test_get_user_info_success(self, client):
        """Test successful user info retrieval."""
        # Register and login first
        client.post('/api/register', json={
            'username': 'testuser',
            'password': 'test123'
        })
        login_response = client.post('/api/login', json={
            'login_type': 'password',
            'username': 'testuser',
            'password': 'test123'
        })
        sid = login_response.get_json()['data']['sid']

        # Get user info
        response = client.get('/api/user/info', headers={'X-SID': sid})
        data = response.get_json()

        assert response.status_code == 200
        assert data['code'] == 0
        assert data['data']['username'] == 'testuser'

    def test_get_user_info_no_auth(self, client):
        """Test user info without authentication."""
        response = client.get('/api/user/info')
        data = response.get_json()

        assert data['code'] == 3003  # NOT_LOGGED_IN

    def test_get_user_info_invalid_sid(self, client):
        """Test user info with invalid SID."""
        response = client.get('/api/user/info', headers={'X-SID': 'invalid_sid'})
        data = response.get_json()

        assert data['code'] == 3002  # INVALID_SID
