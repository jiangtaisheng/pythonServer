# Python Server - User Authentication System

A Flask-based REST API server with user authentication supporting multiple login methods.

## Features

- **User Registration**: Username and password registration
- **Multiple Login Methods**:
  - Password login
  - SMS verification code login (mock)
  - WeChat OAuth login (mock)
- **Token-SID Authentication**:
  - Long-lived Token for persistent login
  - Short-lived SID (30 min) for session management
- **Auto Login**: Refresh session using Token

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your settings
```

### 3. Run Server

```bash
python run.py
```

Server will start at `http://localhost:5000`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/register` | User registration |
| POST | `/api/login` | Login (password/sms/wechat) |
| POST | `/api/auto-login` | Refresh session with Token |
| POST | `/api/sms/send` | Send SMS verification code |
| GET | `/api/user/info` | Get user info (requires X-SID header) |

## API Usage Examples

### Register
```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "test123"}'
```

### Password Login
```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"login_type": "password", "username": "testuser", "password": "test123"}'
```

### SMS Login
```bash
# 1. Send verification code
curl -X POST http://localhost:5000/api/sms/send \
  -H "Content-Type: application/json" \
  -d '{"phone": "13800138000"}'

# 2. Login with code
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"login_type": "sms", "phone": "13800138000", "code": "123456"}'
```

### WeChat Login (Mock)
```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"login_type": "wechat", "code": "mock_test_code"}'
```

### Auto Login
```bash
curl -X POST http://localhost:5000/api/auto-login \
  -H "Content-Type: application/json" \
  -d '{"token": "tk_xxx..."}'
```

### Get User Info
```bash
curl -X GET http://localhost:5000/api/user/info \
  -H "X-SID: sid_xxx..."
```

## Response Format

### Success
```json
{
  "code": 0,
  "message": "success",
  "data": { ... }
}
```

### Error
```json
{
  "code": 1001,
  "message": "Error description",
  "data": null
}
```

### Error Codes

| Code | Description |
|------|-------------|
| 0 | Success |
| 1001 | Parameter error |
| 1002 | Username already exists |
| 1003 | Phone number already registered |
| 2001 | Invalid username or password |
| 2002 | Invalid or expired verification code |
| 2003 | WeChat login failed |
| 3001 | Invalid or expired Token |
| 3002 | Invalid or expired SID |
| 3003 | Not logged in |
| 4001 | Rate limit exceeded |

## Project Structure

```
PythonServer/
├── app/
│   ├── __init__.py         # Flask app factory
│   ├── config.py           # Configuration
│   ├── models/             # Database models
│   │   ├── user.py
│   │   ├── token.py
│   │   └── session.py
│   ├── routes/             # API routes
│   │   ├── auth.py
│   │   └── user.py
│   ├── services/           # Business logic
│   │   ├── auth_service.py
│   │   ├── sms_service.py
│   │   └── wechat_service.py
│   └── utils/              # Utilities
│       ├── response.py
│       ├── security.py
│       └── validators.py
├── tests/                  # Test cases
├── requirements.txt
├── run.py                  # Entry point
└── .env.example            # Environment template
```

## Running Tests

```bash
pip install pytest
pytest tests/
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| FLASK_ENV | development | Environment (development/production/testing) |
| SECRET_KEY | dev-secret-key | Flask secret key |
| DATABASE_URL | sqlite:///dev.db | Database URL |
| SID_EXPIRE_MINUTES | 30 | SID expiration time |
| TOKEN_EXPIRE_DAYS | 0 | Token expiration (0 = never) |
| WECHAT_MOCK_MODE | true | Use mock WeChat service |

## License

MIT
