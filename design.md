# Python Server 登录系统设计文档

## 1. 项目概述

基于PRD需求，设计一个Python HTTP服务器，支持多种登录方式（手机号短信验证码、微信登录、账号密码），提供用户注册、登录、自动登录和用户信息查询功能。

---

## 2. 技术选型

| 组件 | 技术方案 | 说明 |
|------|----------|------|
| Web框架 | Flask | 轻量级Web框架 |
| 数据存储 | SQLite | 轻量级数据库 |
| 密码加密 | bcrypt | 密码哈希算法 |
| Token | JWT (PyJWT) | 长期认证token |
| SID | UUID | 会话标识符，30分钟过期 |

---

## 3. OpenAPI Specification (3.0.3)

```yaml
openapi: 3.0.3
info:
  title: Python Server 登录系统 API
  description: |
    支持多种登录方式的用户认证系统
    - 手机号短信验证码登录
    - 微信登录
    - 账号密码登录
  version: 1.0.0

servers:
  - url: http://localhost:5000
    description: 本地开发服务器

tags:
  - name: Auth
    description: 认证相关接口
  - name: User
    description: 用户相关接口
  - name: SMS
    description: 短信相关接口

paths:
  # ==================== 注册接口 ====================
  /api/register:
    post:
      tags: [Auth]
      summary: 用户注册
      description: 使用用户名和密码进行注册
      operationId: register
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [username, password]
              properties:
                username:
                  type: string
                  minLength: 3
                  maxLength: 50
                  description: 用户名
                  example: "testuser"
                password:
                  type: string
                  minLength: 6
                  maxLength: 128
                  description: 密码
                  example: "password123"
      responses:
        '200':
          description: 注册成功
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/SuccessResponse'
              example:
                code: 200
                message: "注册成功"
                data:
                  user_id: 1
                  username: "testuser"
        '400':
          $ref: '#/components/responses/BadRequest'
        '409':
          description: 用户名已存在
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorResponse'
              example:
                code: 409
                message: "用户名已存在"
                data: null

  # ==================== 发送短信验证码 ====================
  /api/sms/send:
    post:
      tags: [SMS]
      summary: 发送短信验证码
      description: 向指定手机号发送验证码
      operationId: sendSmsCode
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [phone]
              properties:
                phone:
                  type: string
                  pattern: '^1[3-9]\d{9}$'
                  description: 手机号
                  example: "13800138000"
      responses:
        '200':
          description: 发送成功
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/SuccessResponse'
              example:
                code: 200
                message: "验证码已发送"
                data:
                  expires_in: 300
        '400':
          $ref: '#/components/responses/BadRequest'
        '429':
          description: 请求过于频繁
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorResponse'

  # ==================== 登录接口 ====================
  /api/login:
    post:
      tags: [Auth]
      summary: 用户登录
      description: |
        支持三种登录方式：
        - password: 账号密码登录
        - sms: 手机号短信验证码登录
        - wechat: 微信登录
      operationId: login
      requestBody:
        required: true
        content:
          application/json:
            schema:
              oneOf:
                - $ref: '#/components/schemas/PasswordLoginRequest'
                - $ref: '#/components/schemas/SmsLoginRequest'
                - $ref: '#/components/schemas/WechatLoginRequest'
              discriminator:
                propertyName: login_type
                mapping:
                  password: '#/components/schemas/PasswordLoginRequest'
                  sms: '#/components/schemas/SmsLoginRequest'
                  wechat: '#/components/schemas/WechatLoginRequest'
            examples:
              password:
                summary: 账号密码登录
                value:
                  login_type: "password"
                  username: "testuser"
                  password: "password123"
              sms:
                summary: 短信验证码登录
                value:
                  login_type: "sms"
                  phone: "13800138000"
                  code: "123456"
              wechat:
                summary: 微信登录
                value:
                  login_type: "wechat"
                  wx_code: "wx_auth_code_xxx"
      responses:
        '200':
          description: 登录成功
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/LoginResponse'
              example:
                code: 200
                message: "登录成功"
                data:
                  token: "eyJhbGciOiJIUzI1NiIs..."
                  sid: "550e8400-e29b-41d4-a716-446655440000"
                  expires_in: 1800
        '401':
          description: 认证失败
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorResponse'
              example:
                code: 401
                message: "用户名或密码错误"
                data: null

  # ==================== 自动登录接口 ====================
  /api/auto-login:
    post:
      tags: [Auth]
      summary: 自动登录
      description: 使用token换取新的sid
      operationId: autoLogin
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [token]
              properties:
                token:
                  type: string
                  description: JWT Token
                  example: "eyJhbGciOiJIUzI1NiIs..."
      responses:
        '200':
          description: 自动登录成功
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/AutoLoginResponse'
              example:
                code: 200
                message: "自动登录成功"
                data:
                  sid: "660e8400-e29b-41d4-a716-446655440001"
                  expires_in: 1800
        '401':
          description: Token无效或已过期
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorResponse'

  # ==================== 用户信息接口 ====================
  /api/user/info:
    post:
      tags: [User]
      summary: 获取用户信息
      description: 通过header中的sid验证身份，返回用户信息
      operationId: getUserInfo
      parameters:
        - name: sid
          in: header
          required: true
          schema:
            type: string
          description: 会话标识符
          example: "550e8400-e29b-41d4-a716-446655440000"
      responses:
        '200':
          description: 获取成功
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UserInfoResponse'
              example:
                code: 200
                message: "获取成功"
                data:
                  user_id: 1
                  username: "testuser"
                  phone: "138****8000"
                  created_at: "2024-01-01 12:00:00"
        '401':
          description: SID无效或已过期
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorResponse'

components:
  # ==================== 请求模型 ====================
  schemas:
    PasswordLoginRequest:
      type: object
      required: [login_type, username, password]
      properties:
        login_type:
          type: string
          enum: [password]
          description: 登录类型
        username:
          type: string
          description: 用户名
        password:
          type: string
          description: 密码

    SmsLoginRequest:
      type: object
      required: [login_type, phone, code]
      properties:
        login_type:
          type: string
          enum: [sms]
          description: 登录类型
        phone:
          type: string
          pattern: '^1[3-9]\d{9}$'
          description: 手机号
        code:
          type: string
          minLength: 6
          maxLength: 6
          description: 短信验证码

    WechatLoginRequest:
      type: object
      required: [login_type, wx_code]
      properties:
        login_type:
          type: string
          enum: [wechat]
          description: 登录类型
        wx_code:
          type: string
          description: 微信授权码

    # ==================== 响应模型 ====================
    SuccessResponse:
      type: object
      properties:
        code:
          type: integer
          example: 200
        message:
          type: string
        data:
          type: object

    ErrorResponse:
      type: object
      properties:
        code:
          type: integer
        message:
          type: string
        data:
          type: object
          nullable: true

    LoginResponse:
      type: object
      properties:
        code:
          type: integer
          example: 200
        message:
          type: string
          example: "登录成功"
        data:
          type: object
          properties:
            token:
              type: string
              description: JWT Token，用于自动登录
            sid:
              type: string
              description: 会话ID，30分钟有效
            expires_in:
              type: integer
              description: SID过期时间（秒）
              example: 1800

    AutoLoginResponse:
      type: object
      properties:
        code:
          type: integer
        message:
          type: string
        data:
          type: object
          properties:
            sid:
              type: string
            expires_in:
              type: integer
              example: 1800

    UserInfoResponse:
      type: object
      properties:
        code:
          type: integer
        message:
          type: string
        data:
          type: object
          properties:
            user_id:
              type: integer
            username:
              type: string
            phone:
              type: string
            created_at:
              type: string
              format: date-time

  # ==================== 通用响应 ====================
  responses:
    BadRequest:
      description: 请求参数错误
      content:
        application/json:
          schema:
            $ref: '#/components/schemas/ErrorResponse'
          example:
            code: 400
            message: "请求参数错误"
            data: null
```

---

## 4. 数据模型

### 4.1 用户表 (users)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | 用户ID |
| username | VARCHAR(50) | UNIQUE | 用户名 |
| password_hash | VARCHAR(255) | | 密码哈希 |
| phone | VARCHAR(20) | UNIQUE | 手机号 |
| wx_openid | VARCHAR(100) | UNIQUE | 微信OpenID |
| created_at | TIMESTAMP | | 创建时间 |

### 4.2 会话表 (sessions)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | ID |
| user_id | INTEGER | FK | 用户ID |
| sid | VARCHAR(64) | UNIQUE | 会话标识符 |
| expires_at | TIMESTAMP | | 过期时间 |

### 4.3 验证码表 (sms_codes)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | ID |
| phone | VARCHAR(20) | | 手机号 |
| code | VARCHAR(6) | | 验证码 |
| expires_at | TIMESTAMP | | 过期时间 |

---

## 5. 目录结构

```
PythonServer/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── models/
│   │   ├── user.py
│   │   └── session.py
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── sms_service.py
│   │   └── wechat_service.py
│   ├── routes/
│   │   └── auth_routes.py
│   └── utils/
│       ├── response.py
│       └── validators.py
├── requirements.txt
├── run.py
└── design.md
```

---

## 6. 错误码

| Code | 说明 |
|------|------|
| 200 | 成功 |
| 400 | 参数错误 |
| 401 | 认证失败 |
| 409 | 冲突 |
| 429 | 请求频繁 |
| 500 | 服务器错误 |
