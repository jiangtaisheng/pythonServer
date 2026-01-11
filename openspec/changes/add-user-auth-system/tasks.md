# Tasks: Add User Authentication System

## 1. Project Setup
- [x] 1.1 Initialize Flask project structure
- [x] 1.2 Create requirements.txt with dependencies (Flask, SQLAlchemy, bcrypt, etc.)
- [x] 1.3 Set up configuration management (config.py)
- [x] 1.4 Initialize SQLite database and SQLAlchemy

## 2. Data Models
- [x] 2.1 Create User model (id, username, password_hash, phone, wechat_openid, timestamps)
- [x] 2.2 Create Token model (id, user_id, token, timestamps, expires_at)
- [x] 2.3 Create Session model (id, user_id, sid, timestamps, expires_at)
- [x] 2.4 Set up database migrations

## 3. Utility Functions
- [x] 3.1 Implement unified response format (response.py)
- [x] 3.2 Implement password hashing utilities (security.py)
- [x] 3.3 Implement Token/SID generation functions
- [x] 3.4 Implement request validators (validators.py)

## 4. Authentication Services
- [x] 4.1 Implement user registration service
- [x] 4.2 Implement password login service
- [x] 4.3 Implement SMS verification code service (mock)
- [x] 4.4 Implement WeChat login service (mock)
- [x] 4.5 Implement Token validation service
- [x] 4.6 Implement SID validation and renewal service

## 5. API Routes
- [x] 5.1 POST /api/register - User registration endpoint
- [x] 5.2 POST /api/login - Multi-method login endpoint
- [x] 5.3 POST /api/auto-login - Token to SID refresh endpoint
- [x] 5.4 GET /api/user/info - User info endpoint (requires SID)
- [x] 5.5 POST /api/sms/send - Send verification code endpoint (mock)

## 6. Middleware & Security
- [x] 6.1 Implement SID authentication middleware
- [x] 6.2 Implement rate limiting for login attempts
- [x] 6.3 Implement rate limiting for SMS sending
- [x] 6.4 Add request logging

## 7. Testing
- [x] 7.1 Write unit tests for models
- [x] 7.2 Write unit tests for services
- [x] 7.3 Write integration tests for API endpoints
- [x] 7.4 Test all login methods

## 8. Documentation
- [x] 8.1 Write API documentation
- [x] 8.2 Update README with setup instructions
- [x] 8.3 Document environment variables

## Dependencies
- Task 2 depends on Task 1 (project setup)
- Task 4 depends on Task 2 (models) and Task 3 (utilities)
- Task 5 depends on Task 4 (services)
- Task 6 depends on Task 5 (routes)
- Task 7 can start after Task 5

## Estimated Effort
| Section | Hours |
|---------|-------|
| Project Setup | 2 |
| Data Models | 2 |
| Utilities | 2 |
| Auth Services | 6 |
| API Routes | 4 |
| Middleware | 3 |
| Testing | 4 |
| Documentation | 2 |
| **Total** | **25** |
