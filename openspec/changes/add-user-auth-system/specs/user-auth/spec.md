# User Authentication Specification Delta

## ADDED Requirements

### Requirement: User Registration
The system SHALL provide a user registration endpoint that accepts username and password.

#### Scenario: Successful registration with valid credentials
- **WHEN** client sends POST request to `/api/register` with valid username and password
- **THEN** system creates new user with hashed password
- **AND** returns success response with code 0

#### Scenario: Registration fails with duplicate username
- **WHEN** client sends POST request to `/api/register` with existing username
- **THEN** system returns error response with code 1002
- **AND** message indicates username already exists

#### Scenario: Registration fails with invalid parameters
- **WHEN** client sends POST request to `/api/register` with missing or invalid fields
- **THEN** system returns error response with code 1001
- **AND** message indicates parameter error

---

### Requirement: Password Login
The system SHALL authenticate users via username and password and return Token and SID upon success.

#### Scenario: Successful password login
- **WHEN** client sends POST request to `/api/login` with valid username, password, and login_type="password"
- **THEN** system validates credentials
- **AND** generates new Token (long-lived)
- **AND** generates new SID (30 minutes TTL)
- **AND** returns success response containing token, sid, and expires_at

#### Scenario: Password login fails with wrong credentials
- **WHEN** client sends POST request to `/api/login` with invalid username or password
- **THEN** system returns error response with code 2001
- **AND** message indicates credentials error

---

### Requirement: SMS Verification Code Login
The system SHALL authenticate users via phone number and SMS verification code.

#### Scenario: Send verification code
- **WHEN** client sends POST request to `/api/sms/send` with valid phone number
- **THEN** system generates 6-digit verification code
- **AND** stores code with 5-minute expiry
- **AND** sends SMS to phone number (or mock in development)
- **AND** returns success response

#### Scenario: Successful SMS login
- **WHEN** client sends POST request to `/api/login` with valid phone and code, login_type="sms"
- **THEN** system validates verification code
- **AND** creates user if phone not registered
- **AND** generates Token and SID
- **AND** returns success response

#### Scenario: SMS login fails with invalid code
- **WHEN** client sends POST request to `/api/login` with invalid or expired code
- **THEN** system returns error response with code 2002

---

### Requirement: WeChat Login
The system SHALL authenticate users via WeChat OAuth authorization code.

#### Scenario: Successful WeChat login
- **WHEN** client sends POST request to `/api/login` with valid WeChat code, login_type="wechat"
- **THEN** system exchanges code for access_token and openid via WeChat API
- **AND** finds or creates user by openid
- **AND** generates Token and SID
- **AND** returns success response

#### Scenario: WeChat login fails with invalid code
- **WHEN** client sends POST request to `/api/login` with invalid WeChat code
- **THEN** system returns error response with code 2003

---

### Requirement: Token-SID Authentication Mechanism
The system SHALL implement dual-token authentication where Token is long-lived and SID expires after 30 minutes.

#### Scenario: SID validation for protected endpoints
- **WHEN** client sends request to protected endpoint with valid SID in X-SID header
- **THEN** system validates SID existence and expiry
- **AND** allows request to proceed

#### Scenario: SID validation fails with expired SID
- **WHEN** client sends request with expired SID
- **THEN** system returns error response with code 3002
- **AND** client should use auto-login to refresh

#### Scenario: SID validation fails with missing SID
- **WHEN** client sends request without X-SID header
- **THEN** system returns error response with code 3003

---

### Requirement: Auto Login
The system SHALL provide auto-login functionality to exchange Token for new SID.

#### Scenario: Successful auto login
- **WHEN** client sends POST request to `/api/auto-login` with valid Token
- **THEN** system validates Token
- **AND** generates new SID (30 minutes TTL)
- **AND** returns success response with new sid and expires_at

#### Scenario: Auto login fails with invalid Token
- **WHEN** client sends POST request to `/api/auto-login` with invalid or expired Token
- **THEN** system returns error response with code 3001
- **AND** client should perform full login

---

### Requirement: User Info Retrieval
The system SHALL provide endpoint to retrieve authenticated user information.

#### Scenario: Successful user info retrieval
- **WHEN** client sends GET request to `/api/user/info` with valid SID
- **THEN** system returns user information including id, username, phone (masked), created_at

#### Scenario: User info retrieval fails without authentication
- **WHEN** client sends GET request to `/api/user/info` without valid SID
- **THEN** system returns error response with code 3003

---

### Requirement: Rate Limiting
The system SHALL implement rate limiting to prevent abuse.

#### Scenario: Login rate limiting
- **WHEN** client exceeds 5 failed login attempts within 15 minutes
- **THEN** system temporarily blocks further login attempts from that IP/username
- **AND** returns error response indicating rate limit exceeded

#### Scenario: SMS sending rate limiting
- **WHEN** client requests more than 1 SMS per minute or 10 per day for same phone
- **THEN** system rejects request
- **AND** returns error response indicating rate limit exceeded

---

### Requirement: API Response Format
The system SHALL use consistent JSON response format for all endpoints.

#### Scenario: Success response format
- **WHEN** any API request succeeds
- **THEN** response body contains code=0, message="success", and data object

#### Scenario: Error response format
- **WHEN** any API request fails
- **THEN** response body contains error code, descriptive message, and data=null
