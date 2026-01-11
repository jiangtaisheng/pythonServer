# Design: User Authentication System

## Context

### Background
根据 PRD 需求，需要构建一个 Python 服务器，提供用户认证功能。系统需要支持多种登录方式，并实现双令牌（Token-SID）机制来平衡安全性和用户体验。

### Constraints
- 使用 Python 实现
- 所有接口使用 POST 方法（除用户信息接口外）
- 请求和响应均为 JSON 格式
- SID 过期时间为 30 分钟
- 需要支持三种登录方式

### Stakeholders
- 后端开发者
- 前端/客户端开发者
- 终端用户

## Goals / Non-Goals

### Goals
- 实现安全可靠的用户注册和登录系统
- 支持账号密码、手机验证码、微信三种登录方式
- 实现 Token-SID 双令牌机制，Token 长期有效，SID 短期有效
- 提供自动登录功能，无感刷新会话
- 提供用户信息查询接口

### Non-Goals
- 不实现 OAuth2 完整协议（微信登录使用简化流程）
- 不实现用户权限管理系统
- 不实现密码找回功能（后续迭代）
- 不实现用户资料编辑功能（后续迭代）

## Decisions

### 1. Web 框架选择

**Decision**: 使用 Flask 框架

**Rationale**:
- 轻量级，学习曲线平缓
- 足够简单的项目需求
- 丰富的扩展生态
- 易于调试和测试

**Alternatives considered**:
| 框架 | 优点 | 缺点 | 结论 |
|------|------|------|------|
| FastAPI | 高性能、自动文档 | 学习成本稍高 | 备选 |
| Django | 功能完整 | 过于重量级 | 不选 |
| Flask | 轻量、灵活 | 需要手动配置 | **选择** |

### 2. 数据存储方案

**Decision**: 使用 SQLite + SQLAlchemy ORM

**Rationale**:
- SQLite 零配置，开发友好
- SQLAlchemy 提供 ORM 抽象，便于后续迁移
- 足够支撑初期用户量

**Data Models**:
```python
class User:
    id: int (PK)
    username: str (unique)
    password_hash: str (nullable)  # 微信用户可能无密码
    phone: str (unique, nullable)
    wechat_openid: str (unique, nullable)
    created_at: datetime
    updated_at: datetime

class Token:
    id: int (PK)
    user_id: int (FK)
    token: str (unique, indexed)
    created_at: datetime
    expires_at: datetime (nullable)  # Token长期有效可设为null

class Session:
    id: int (PK)
    user_id: int (FK)
    sid: str (unique, indexed)
    created_at: datetime
    expires_at: datetime  # 30分钟后过期
```

### 3. 密码安全方案

**Decision**: 使用 bcrypt 进行密码哈希

**Rationale**:
- bcrypt 专为密码存储设计
- 自带盐值，防止彩虹表攻击
- 可调整计算成本，适应硬件发展

**Implementation**:
```python
import bcrypt

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())
```

### 4. Token 和 SID 生成策略

**Decision**: 使用 UUID4 + secrets 模块

**Rationale**:
- UUID4 提供足够的随机性
- secrets 模块是 Python 推荐的安全随机数生成器
- 简单易实现，安全性满足需求

**Token Format**:
```python
import secrets
import uuid

def generate_token() -> str:
    """生成长期Token，格式: tk_<uuid4>_<random>"""
    return f"tk_{uuid.uuid4().hex}_{secrets.token_hex(16)}"

def generate_sid() -> str:
    """生成短期SID，格式: sid_<random>"""
    return f"sid_{secrets.token_hex(32)}"
```

### 5. 会话管理方案

**Decision**: 服务端存储 Session，SID 通过 Header 传递

**Rationale**:
- 服务端可控，便于踢出用户
- Header 传递避免 CSRF 攻击
- 30分钟过期时间平衡安全性和用户体验

**Session Flow**:
```
Client                          Server
  |                               |
  |-- Login (credentials) ------->|
  |                               |-- Validate
  |                               |-- Generate Token
  |                               |-- Generate SID (30min)
  |                               |-- Store in DB
  |<-- {token, sid, expires} -----|
  |                               |
  |-- Request (Header: X-SID) --->|
  |                               |-- Validate SID
  |                               |-- Check expiry
  |<-- Response ------------------|
  |                               |
  |-- Auto-login (token) -------->|  (when SID expired)
  |                               |-- Validate Token
  |                               |-- Generate new SID
  |<-- {sid, expires} ------------|
```

### 6. API 响应格式规范

**Decision**: 统一 JSON 响应格式

```json
// 成功响应
{
    "code": 0,
    "message": "success",
    "data": { ... }
}

// 错误响应
{
    "code": <error_code>,
    "message": "<error_message>",
    "data": null
}
```

**Error Codes**:
| Code | Description |
|------|-------------|
| 0 | 成功 |
| 1001 | 参数错误 |
| 1002 | 用户名已存在 |
| 1003 | 手机号已注册 |
| 2001 | 用户名或密码错误 |
| 2002 | 验证码错误或过期 |
| 2003 | 微信登录失败 |
| 3001 | Token 无效或过期 |
| 3002 | SID 无效或过期 |
| 3003 | 未登录 |

### 7. 短信验证码方案

**Decision**: 接口预留，使用内存缓存存储验证码

**Rationale**:
- 短信服务依赖第三方，暂时使用 Mock
- 验证码有效期短，内存存储足够
- 后续可接入阿里云、腾讯云短信服务

**Implementation**:
```python
# 验证码存储 (后续可替换为Redis)
verification_codes = {}  # {phone: (code, expire_time)}

def send_verification_code(phone: str) -> str:
    code = ''.join(random.choices('0123456789', k=6))
    verification_codes[phone] = (code, time.time() + 300)  # 5分钟有效
    # TODO: 接入真实短信服务
    return code

def verify_code(phone: str, code: str) -> bool:
    if phone not in verification_codes:
        return False
    stored_code, expire_time = verification_codes[phone]
    if time.time() > expire_time:
        return False
    return stored_code == code
```

### 8. 微信登录方案

**Decision**: 接口预留，实现 OAuth 流程框架

**Rationale**:
- 微信登录需要注册开发者账号
- 先搭建流程框架，后续接入真实 AppID 和 Secret

**Flow**:
```
1. 客户端获取微信 code
2. 服务端使用 code 换取 access_token 和 openid
3. 查询/创建用户
4. 返回 Token 和 SID
```

## Risks / Trade-offs

### Risks

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| SQLite 性能瓶颈 | 低 | 中 | 使用 SQLAlchemy，便于迁移到 PostgreSQL |
| Token 泄露 | 中 | 高 | Token 只在登录时传输，存储加密 |
| 暴力破解密码 | 中 | 高 | 实现登录频率限制 |
| 短信轰炸 | 高 | 中 | 实现发送频率限制（每分钟1条，每天10条） |

### Trade-offs

1. **简单性 vs 可扩展性**: 选择 SQLite 和内存缓存，牺牲一定可扩展性换取开发效率
2. **安全性 vs 用户体验**: 30分钟 SID 过期时间是平衡点，可根据业务调整
3. **功能完整性 vs 开发速度**: 微信和短信使用 Mock 实现，快速交付核心功能

## Migration Plan

### Phase 1: Core Implementation
1. 搭建 Flask 项目结构
2. 实现数据模型
3. 实现账号密码注册/登录
4. 实现 Token-SID 机制

### Phase 2: Multi-Login Support
1. 实现手机验证码登录（Mock）
2. 实现微信登录（Mock）
3. 统一登录接口

### Phase 3: Production Ready
1. 接入真实短信服务
2. 接入真实微信 OAuth
3. 添加日志和监控
4. 性能优化

### Rollback Strategy
- 每个阶段可独立回滚
- 数据库使用迁移脚本，支持版本回退
- 配置开关控制功能启用

## Open Questions

1. **Token 有效期**: 当前设计为长期有效，是否需要设置过期时间（如30天）？
2. **多设备登录**: 是否允许同一用户多设备同时登录？当前设计支持。
3. **短信服务商**: 后续接入哪个短信服务商？阿里云/腾讯云？
4. **日志存储**: 登录日志是否需要持久化？存储多久？

## Project Structure

```
PythonServer/
├── app/
│   ├── __init__.py         # Flask app factory
│   ├── config.py           # 配置管理
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py         # User model
│   │   ├── token.py        # Token model
│   │   └── session.py      # Session model
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py         # 认证相关路由
│   │   └── user.py         # 用户信息路由
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py # 认证业务逻辑
│   │   ├── sms_service.py  # 短信服务
│   │   └── wechat_service.py # 微信服务
│   └── utils/
│       ├── __init__.py
│       ├── response.py     # 统一响应格式
│       ├── security.py     # 安全工具
│       └── validators.py   # 参数验证
├── migrations/             # 数据库迁移
├── tests/                  # 测试
├── requirements.txt
├── run.py                  # 入口文件
└── README.md
```
