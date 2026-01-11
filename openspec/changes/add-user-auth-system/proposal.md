# Change: Add User Authentication System

## Why
项目需要一个完整的用户认证系统，支持多种登录方式（手机号验证码、微信、账号密码），以满足用户身份验证和会话管理的核心需求。

## What Changes
- **ADDED** 用户注册接口：支持用户名密码注册
- **ADDED** 用户登录接口：支持三种登录方式
  - 账号密码登录
  - 手机号短信验证码登录
  - 微信登录
- **ADDED** Token-SID 双令牌认证机制
  - Token 用于长期凭证，可置换 SID
  - SID 用于短期会话，30分钟过期
- **ADDED** 自动登录接口：使用 Token 换取新的 SID
- **ADDED** 用户信息接口：通过 SID 验证后获取用户信息

## Impact
- Affected specs: `user-auth`（新建）
- Affected code:
  - `server.py` - 主服务器入口
  - `auth/` - 认证模块
  - `models/` - 用户数据模型
  - `utils/` - 工具函数（Token生成、验证码等）

## API Overview
| 接口 | 方法 | 路径 | 描述 |
|------|------|------|------|
| 注册 | POST | `/api/register` | 用户注册 |
| 登录 | POST | `/api/login` | 多方式登录 |
| 自动登录 | POST | `/api/auto-login` | Token换SID |
| 用户信息 | GET | `/api/user/info` | 获取用户信息 |

## Authentication Flow
```
用户登录成功 → 返回 Token + SID
                ↓
        客户端保存 Token
                ↓
        后续请求携带 SID (Header)
                ↓
        SID 过期 (30分钟)
                ↓
        使用 Token 调用自动登录
                ↓
        获取新的 SID
```
