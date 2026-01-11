# 社交媒体无水印提取 API 使用指南

## 🎯 功能介绍

这是一个强大的社交媒体无水印内容提取API，支持：

- ✅ **抖音** - 自动提取无水印视频
- ✅ **快手** - 自动提取无水印视频
- ✅ **小红书** - 提取无水印图片和视频
- ✅ 更多平台持续添加中...

## 🚀 快速开始

### 1. 使用 cURL（最简单）

```bash
# 提取抖音无水印视频
curl -X POST "http://114.55.225.210:8000/api/v1/social/extract" \
  -H "Content-Type: application/json" \
  -d '{
    "sid": "test_001",
    "url": "https://v.douyin.com/5VjhpjyzNL0/"
  }'
```

### 2. 使用 Python

```python
import requests

# 提取抖音视频
response = requests.post(
    "http://114.55.225.210:8000/api/v1/social/extract",
    json={
        "sid": "test_001",
        "url": "https://v.douyin.com/5VjhpjyzNL0/"
    }
)

result = response.json()

if result['status'] == 'success':
    print(f"标题: {result['title']}")
    print(f"作者: {result['author']}")
    print(f"无水印视频URL: {result['video_url']}")
```

## 📋 API 端点

### POST /api/v1/social/extract

提取社交媒体无水印内容

**请求格式 (JSON):**

```json
{
  "sid": "请求ID（必填）",
  "url": "社交媒体分享链接（必填）"
}
```

**响应格式:**

```json
{
  "sid": "test_001",
  "platform": "douyin",
  "status": "success",
  "title": "视频标题",
  "author": "作者名称",
  "content_type": "video",
  "video_url": "https://aweme.snssdk.com/aweme/v1/play/...",
  "cover_url": "https://封面图.jpg",
  "download_url": "无水印内容URL"
}
```

## 🔍 工作原理

### 抖音无水印提取原理

1. **两种视频版本**
   - 带水印版本：`playwm` (play with watermark)
   - 无水印版本：`play`

2. **提取步骤**
   ```
   带水印URL: https://aweme.snssdk.com/aweme/v1/playwm/...
   ↓
   替换 playwm → play
   ↓
   无水印URL: https://aweme.snssdk.com/aweme/v1/play/...
   ```

3. **数据来源**
   - 访问抖音分享页面
   - 解析HTML中的 `window._ROUTER_DATA`
   - 提取 `video.play_addr.url_list` 字段
   - 将URL中的 `playwm` 替换为 `play`

### 完整流程图

```
┌─────────────────┐
│  用户分享链接   │
│ (v.douyin.com)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  访问分享页面   │
│  获取HTML内容   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  解析视频数据   │
│  window._ROUTER │
│  _DATA          │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  提取视频URL    │
│  (playwm版本)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  替换 playwm    │
│  → play         │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  返回无水印URL  │
└─────────────────┘
```

## 📖 使用示例

### 示例1: 提取抖音视频

```bash
curl -X POST "http://114.55.225.210:8000/api/v1/social/extract" \
  -H "Content-Type: application/json" \
  -d '{
    "sid": "douyin_001",
    "url": "https://v.douyin.com/5VjhpjyzNL0/"
  }' | jq .

# 响应示例:
{
  "sid": "douyin_001",
  "platform": "douyin",
  "status": "success",
  "title": "精彩视频分享",
  "author": "抖音用户",
  "content_type": "video",
  "video_url": "https://aweme.snssdk.com/aweme/v1/play/?video_id=xxx",
  "cover_url": "https://封面.jpg"
}

# 下载视频
curl -L "https://aweme.snssdk.com/aweme/v1/play/?video_id=xxx" \
  -o douyin_video.mp4
```

### 示例2: 批量处理

```python
import requests

video_urls = [
    "https://v.douyin.com/5VjhpjyzNL0/",
    "https://v.douyin.com/another_link/",
]

for url in video_urls:
    response = requests.post(
        "http://114.55.225.210:8000/api/v1/social/extract",
        json={"sid": "batch", "url": url}
    )

    result = response.json()

    if result['status'] == 'success':
        print(f"✅ {result['title']}")
        print(f"   {result['video_url']}")
```

### 示例3: 创建下载脚本

创建文件 `download_douyin.py`:

```python
#!/usr/bin/env python3
import requests
import sys

API_URL = "http://114.55.225.210:8000"

if len(sys.argv) < 2:
    print("使用方法: python download_douyin.py <抖音链接>")
    sys.exit(1)

share_url = sys.argv[1]

# 提取视频信息
response = requests.post(
    f"{API_URL}/api/v1/social/extract",
    json={"sid": "download", "url": share_url}
)

result = response.json()

if result['status'] == 'success':
    video_url = result['video_url']
    title = result['title']

    # 下载视频
    print(f"正在下载: {title}")

    video_response = requests.get(video_url, stream=True)

    with open(f"{title}.mp4", 'wb') as f:
        for chunk in video_response.iter_content(chunk_size=8192):
            f.write(chunk)

    print(f"✅ 已保存: {title}.mp4")
else:
    print(f"❌ 失败: {result.get('message')}")
```

使用：

```bash
python download_douyin.py "https://v.douyin.com/5VjhpjyzNL0/"
```

## 🌐 Web界面示例

创建一个简单的HTML界面：

```html
<!DOCTYPE html>
<html>
<head>
    <title>抖音无水印下载器</title>
    <style>
        body { font-family: Arial; max-width: 600px; margin: 50px auto; padding: 20px; }
        input { width: 70%; padding: 10px; }
        button { padding: 10px 20px; background: #007bff; color: white; border: none; cursor: pointer; }
    </style>
</head>
<body>
    <h1>🎬 抖音无水印下载器</h1>

    <input type="text" id="url" placeholder="粘贴抖音链接..." />
    <button onclick="extract()">提取</button>

    <div id="result"></div>

    <script>
        async function extract() {
            const url = document.getElementById('url').value;

            const response = await fetch('http://114.55.225.210:8000/api/v1/social/extract', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({sid: 'web', url: url})
            });

            const result = await response.json();

            if (result.status === 'success') {
                document.getElementById('result').innerHTML =
                    `<a href="${result.video_url}" download>📥 下载无水印视频</a>`;
            }
        }
    </script>
</body>
</html>
```

## ⚠️ 注意事项

### 1. URL格式要求
- 必须是完整的分享链接
- 支持短链接（如 v.douyin.com）
- 自动处理重定向

### 2. 下载限制
- 抖音服务器可能有防盗链机制
- 需要设置正确的 User-Agent
- 某些视频可能需要特殊权限

### 3. 合规使用
- 仅供个人学习和研究使用
- 请尊重原作者版权
- 不得用于商业用途

### 4. 平台变化
- 社交媒体平台可能随时更新API
- 如提取失败，可能是平台策略变化
- 我们会持续维护和更新

## 🔧 故障排除

### 问题1: 提取失败

```bash
# 检查API状态
curl http://114.55.225.210:8000/health

# 查看详细错误
curl -X POST "http://114.55.225.210:8000/api/v1/social/extract" \
  -H "Content-Type: application/json" \
  -d '{"sid":"test","url":"你的链接"}' | jq .
```

### 问题2: 下载403错误

```python
# 添加正确的请求头
headers = {
    'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X)',
    'Referer': 'https://www.douyin.com/'
}

response = requests.get(video_url, headers=headers)
```

### 问题3: 链接无效

- 确认链接是公开的（非私密）
- 确认视频未被删除
- 尝试在浏览器中打开链接验证

## 📚 相关资源

- **完整示例**: `/var/www/watermark-api/example_social_media.py`
- **API文档**: http://114.55.225.210:8000/docs
- **GitHub**: [项目地址]

## 🎉 开始使用

现在你已经了解了所有功能，选择你喜欢的方式开始使用吧！

```bash
# 最简单的方式
curl -X POST "http://114.55.225.210:8000/api/v1/social/extract" \
  -H "Content-Type: application/json" \
  -d '{"sid":"test","url":"你的抖音链接"}'
```

祝你使用愉快！🎊
