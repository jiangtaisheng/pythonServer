# 登录 API cURL 命令大全

## 📋 API 基础信息

**API 地址**: `http://114.55.225.210:5000` (Flask 应用端口)

**通用响应格式**:
```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

---

## 1️⃣ 用户注册

```bash
curl -X POST "http://114.55.225.210:5000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "Password123!"
  }'
```

**成功响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "user_id": 1
  }
}
```

**错误响应**:
```json
{
  "code": 1001,
  "message": "Username already exists",
  "data": null
}
```

---

## 2️⃣ 密码登录

### 基本密码登录

```bash
curl -X POST "http://114.55.225.210:5000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "login_type": "password",
    "username": "testuser",
    "password": "Password123!"
  }'
```

**成功响应**:
```json
{
  "code": 0,
  "message": "Login successful",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "sid": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "expires_at": "2026-01-12T18:30:00Z"
  }
}
```

### 使用 token 进行后续请求

```bash
# 在 Header 中添加 token
curl -X GET "http://114.55.225.210:5000/user/profile" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

---

## 3️⃣ 短信验证码登录

### 发送验证码

```bash
curl -X POST "http://114.55.225.210:5000/auth/sms/send" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "13800138000"
  }'
```

**成功响应** (开发模式):
```json
{
  "code": 0,
  "message": "SMS sent successfully",
  "data": {
    "sent": true,
    "code": "123456"
  }
}
```

**注意**: 开发模式会在响应中返回验证码，生产模式不会

### 使用验证码登录

```bash
curl -X POST "http://114.55.225.210:5000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "login_type": "sms",
    "phone": "13800138000",
    "code": "123456"
  }'
```

**成功响应**:
```json
{
  "code": 0,
  "message": "Login successful",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "sid": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
    "expires_at": "2026-01-12T18:30:00Z"
  }
}
```

---

## 4️⃣ 微信登录

```bash
curl -X POST "http://114.55.225.210:5000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "login_type": "wechat",
    "code": "微信授权码"
  }'
```

**成功响应**:
```json
{
  "code": 0,
  "message": "Login successful",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "sid": "c3d4e5f6-a7b8-9012-cdef-123456789012",
    "expires_at": "2026-01-12T18:30:00Z"
  }
}
```

---

## 5️⃣ 自动登录 (Token 换取 SID)

当已有 token 但需要新的 SID 时使用：

```bash
curl -X POST "http://114.55.225.210:5000/auth/auto-login" \
  -H "Content-Type: application/json" \
  -d '{
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }'
```

**成功响应**:
```json
{
  "code": 0,
  "message": "Auto login successful",
  "data": {
    "sid": "d4e5f6a7-b8c9-0123-def0-1234567890ab",
    "expires_at": "2026-01-12T19:00:00Z"
  }
}
```

---

## 📊 完整登录流程示例

### 场景1: 新用户注册并登录

```bash
# 1. 注册
curl -X POST "http://114.55.225.210:5000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "password": "SecurePass123!"
  }'

# 2. 登录
curl -X POST "http://114.55.225.210:5000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "login_type": "password",
    "username": "newuser",
    "password": "SecurePass123!"
  }'

# 3. 保存返回的 token 和 sid
# 4. 使用 token 访问需要认证的接口
curl -X GET "http://114.55.225.210:5000/user/profile" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 场景2: 短信验证码登录

```bash
# 1. 发送验证码
curl -X POST "http://114.55.225.210:5000/auth/sms/send" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "13800138000"
  }'

# 2. 从响应中获取验证码 (开发模式)
# CODE="从上面的响应中复制"

# 3. 使用验证码登录
curl -X POST "http://114.55.225.210:5000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "login_type": "sms",
    "phone": "13800138000",
    "code": "123456"
  }'
```

### 场景3: 完整的脚本示例

创建文件 `login_example.sh`:

```bash
#!/bin/bash

API_URL="http://114.55.225.210:5000"

# 密码登录
echo "🔐 密码登录..."
LOGIN_RESPONSE=$(curl -s -X POST "$API_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "login_type": "password",
    "username": "testuser",
    "password": "Password123!"
  }')

echo "登录响应: $LOGIN_RESPONSE"

# 提取 token (需要 jq 工具)
TOKEN=$(echo $LOGIN_RESPONSE | jq -r '.data.token')
SID=$(echo $LOGIN_RESPONSE | jq -r '.data.sid')

echo "✅ Token: $TOKEN"
echo "✅ SID: $SID"

# 保存到文件
echo $TOKEN > token.txt
echo $SID > sid.txt

# 使用 token 访问受保护的接口
echo ""
echo "📡 使用 token 访问用户信息..."
curl -s -X GET "$API_URL/user/profile" \
  -H "Authorization: Bearer $TOKEN" | jq .
```

使用方法：

```bash
chmod +x login_example.sh
./login_example.sh
```

---

## 🐍 Python 版本

```python
import requests
import json

API_URL = "http://114.55.225.210:5000"

# 1. 密码登录
def login_with_password(username, password):
    response = requests.post(
        f"{API_URL}/auth/login",
        json={
            "login_type": "password",
            "username": username,
            "password": password
        }
    )

    result = response.json()

    if result['code'] == 0:
        token = result['data']['token']
        sid = result['data']['sid']
        print(f"✅ 登录成功!")
        print(f"Token: {token}")
        print(f"SID: {sid}")
        return token
    else:
        print(f"❌ 登录失败: {result['message']}")
        return None

# 2. 短信验证码登录
def login_with_sms(phone):
    # 发送验证码
    response = requests.post(
        f"{API_URL}/auth/sms/send",
        json={"phone": phone}
    )

    result = response.json()

    if result['code'] == 0:
        # 开发模式会返回验证码
        code = result['data'].get('code', '')
        print(f"📱 验证码: {code}")

        # 使用验证码登录
        login_response = requests.post(
            f"{API_URL}/auth/login",
            json={
                "login_type": "sms",
                "phone": phone,
                "code": code
            }
        )

        login_result = login_response.json()

        if login_result['code'] == 0:
            token = login_result['data']['token']
            print(f"✅ 登录成功! Token: {token}")
            return token

    return None

# 3. 使用 token 访问受保护的接口
def get_user_profile(token):
    response = requests.get(
        f"{API_URL}/user/profile",
        headers={"Authorization": f"Bearer {token}"}
    )

    return response.json()

# 使用示例
if __name__ == "__main__":
    # 密码登录
    token = login_with_password("testuser", "Password123!")

    if token:
        # 访问用户信息
        profile = get_user_profile(token)
        print(f"用户信息: {json.dumps(profile, indent=2, ensure_ascii=False)}")
```

---

## 🔒 安全注意事项

### 1. 密码要求
- 最少 8 个字符
- 必须包含字母和数字
- 建议包含特殊字符

### 2. Token 使用
- Token 包含敏感信息，请妥善保管
- 每次请求都在 Header 中携带: `Authorization: Bearer <token>`
- Token 有过期时间，过期后需要重新登录

### 3. 错误代码说明

| 代码 | 说明 |
|------|------|
| 0 | 成功 |
| 1001 | 参数错误 |
| 1002 | 用户名已存在 |
| 1003 | 凭证无效（用户名或密码错误）|
| 1004 | 短信验证码无效 |
| 1005 | Token 无效 |
| 1006 | 超过频率限制 |
| 1007 | 微信登录失败 |

### 4. 请求频率限制
- 短信验证码: 每分钟 1 次，每天 10 次
- 登录尝试: 5 次失败后锁定 15 分钟

---

## 🎯 快速测试

### 一键测试脚本

```bash
#!/bin/bash

API_URL="http://114.55.225.210:5000"

echo "🧪 测试登录 API"
echo "================"

# 测试1: 注册
echo -e "\n1️⃣ 测试注册..."
curl -s -X POST "$API_URL/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser_'$(date +%s)'",
    "password": "Test123456!"
  }' | jq .

# 测试2: 密码登录
echo -e "\n2️⃣ 测试密码登录..."
curl -s -X POST "$API_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "login_type": "password",
    "username": "testuser",
    "password": "Password123!"
  }' | jq .

# 测试3: 发送短信
echo -e "\n3️⃣ 测试发送短信..."
curl -s -X POST "$API_URL/auth/sms/send" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "13800138000"
  }' | jq .

echo -e "\n✅ 测试完成!"
```

---

## 📚 更多文档

- **API 文档**: 查看 `/app/routes/auth.py` 源码
- **完整示例**: 查看 `example_usage.py`
- **错误代码**: 查看 `app/utils/response.py`

---

## 💡 提示

1. **开发模式**: 开发环境下，发送短信接口会返回验证码，方便测试
2. **Token 存储**: 建议将 token 存储在安全的地方（如 Keychain）
3. **自动续期**: Token 快过期时，使用 `/auto-login` 接口获取新的 SID
4. **错误处理**: 始终检查响应中的 `code` 字段

祝你使用愉快！🎉
