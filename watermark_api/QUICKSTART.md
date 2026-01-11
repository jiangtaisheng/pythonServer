# 水印去除 API - 快速入门指南

## 🚀 最快上手（5分钟）

### 1. 简单图片处理

```bash
# 使用 cURL 处理图片
curl -X POST "http://114.55.225.210:8000/api/v1/watermark/image" \
  -F "sid=my_request" \
  -F "file=@your_image.jpg" \
  -o result.json

# 查看结果
cat result.json

# 下载处理后的图片
curl "http://114.55.225.210:8000/api/v1/files/result_xxx.jpg" -o output.jpg
```

### 2. Python 快速使用

```python
import requests

# 上传图片
response = requests.post(
    "http://114.55.225.210:8000/api/v1/watermark/image",
    files={'file': open('your_image.jpg', 'rb')},
    data={'sid': 'my_request'}
)

# 获取结果
result = response.json()
if result['status'] == 'success':
    # 下载处理后的图片
    result_url = f"http://114.55.225.210:8000{result['result_url']}"
    result_response = requests.get(result_url)

    with open('output.jpg', 'wb') as f:
        f.write(result_response.content)

    print("水印去除成功！")
```

## 📋 API 端点一览

| 端点 | 方法 | 功能 | 处理时间 |
|------|------|------|----------|
| `/api/v1/watermark/image` | POST | 去除图片水印 | < 10秒 |
| `/api/v1/watermark/video` | POST | 去除视频水印 | 异步 |
| `/api/v1/watermark/url` | POST | 从URL处理 | 视文件大小 |
| `/api/v1/watermark/task/{id}` | GET | 查询视频任务状态 | - |
| `/api/v1/files/{filename}` | GET | 下载结果文件 | - |
| `/health` | GET | 健康检查 | - |

## 📝 请求参数说明

### 图片处理 (multipart/form-data)

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| sid | string | ✅ | 请求追踪ID |
| file | file | ✅ | 图片文件 (JPG/PNG/WebP, 最大20MB) |
| mask | file | ❌ | 蒙版图片 (白色=水印区域) |

### 视频处理 (multipart/form-data)

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| sid | string | ✅ | 请求追踪ID |
| file | file | ✅ | 视频文件 (MP4/MOV/AVI, 最大500MB) |
| mask_regions | string | ❌ | JSON格式的区域数组 |

### URL处理 (application/json)

```json
{
  "sid": "request_id",
  "url": "https://example.com/image.jpg",
  "type": "image",  // 或 "video"
  "mask_regions": [  // 可选
    {"x": 0, "y": 0, "width": 100, "height": 50}
  ]
}
```

## 🎯 响应格式

### 图片处理成功响应

```json
{
  "sid": "request_id",
  "status": "success",
  "result_url": "/api/v1/files/result_abc123.jpg"
}
```

### 视频处理响应（异步）

```json
{
  "sid": "request_id",
  "task_id": "celery-task-id",
  "status": "processing",
  "message": "Video processing started"
}
```

### 错误响应

```json
{
  "sid": "request_id",
  "status": "error",
  "message": "Unsupported image format. Allowed: JPG, PNG, WebP"
}
```

## 🔧 常见用法

### 1. 指定水印区域

```python
import requests

# 使用 mask_regions 参数指定水印位置
mask_regions = [
    {"x": 100, "y": 50, "width": 200, "height": 80},   # 第一个水印
    {"x": 300, "y": 200, "width": 150, "height": 60}   # 第二个水印
]

response = requests.post(
    "http://114.55.225.210:8000/api/v1/watermark/url",
    json={
        "sid": "req_001",
        "url": "https://example.com/image.jpg",
        "type": "image",
        "mask_regions": mask_regions
    }
)
```

### 2. 视频处理并轮询结果

```python
import requests
import time

# 1. 提交视频处理任务
response = requests.post(
    "http://114.55.225.210:8000/api/v1/watermark/video",
    files={'file': open('video.mp4', 'rb')},
    data={'sid': 'video_req_001'}
)

task_id = response.json()['task_id']

# 2. 轮询任务状态
while True:
    status_resp = requests.get(
        f"http://114.55.225.210:8000/api/v1/watermark/task/{task_id}"
    )
    status_data = status_resp.json()

    print(f"进度: {status_data['progress']}%")

    if status_data['status'] == 'completed':
        # 下载结果
        result_url = f"http://114.55.225.210:8000{status_data['result_url']}"
        result = requests.get(result_url)

        with open('output_video.mp4', 'wb') as f:
            f.write(result.content)

        print("视频处理完成！")
        break

    time.sleep(5)  # 每5秒检查一次
```

### 3. 批量处理图片

```python
import requests
from pathlib import Path

def batch_process(image_files):
    results = []

    for image_path in image_files:
        with open(image_path, 'rb') as f:
            response = requests.post(
                "http://114.55.225.210:8000/api/v1/watermark/image",
                files={'file': f},
                data={'sid': f'batch_{Path(image_path).stem}'}
            )

        result = response.json()
        if result['status'] == 'success':
            results.append({
                'input': image_path,
                'result_url': result['result_url']
            })

    return results

# 使用
files = ['img1.jpg', 'img2.png', 'img3.jpg']
results = batch_process(files)

# 下载所有结果
for i, r in enumerate(results):
    result_resp = requests.get(f"http://114.55.225.210:8000{r['result_url']}")
    with open(f"output_{i}.jpg", 'wb') as f:
        f.write(result_resp.content)
```

## ⚠️ 注意事项

### 文件大小限制
- 图片：最大 20MB
- 视频：最大 500MB

### 支持的格式
- **图片**：JPG, JPEG, PNG, WebP
- **视频**：MP4, MOV, AVI, MKV

### 文件保留时间
处理后的文件会保留 **1小时**，之后自动删除。

### 处理时间
- 图片：通常 < 10秒
- 视频：根据视频长度和分辨率，可能需要几分钟到几十分钟

## 🐛 调试技巧

### 1. 检查API状态

```bash
curl http://114.55.225.210:8000/health
```

### 2. 查看详细日志

```bash
# 如果使用Docker
ssh root@114.55.225.210
cd /var/www/watermark-api
docker-compose logs -f watermark-api
```

### 3. 测试连接

```python
import requests

try:
    response = requests.get("http://114.55.225.210:8000/health", timeout=5)
    print("✅ API 连接正常")
except:
    print("❌ 无法连接到API")
```

## 📚 更多资源

- **完整文档**：http://114.55.225.210:8000/docs
- **ReDoc文档**：http://114.55.225.210:8000/redoc
- **代码示例**：`/var/www/watermark-api/example_usage.py`
- **GitHub Issues**：提交问题和建议

## 🆘 获取帮助

遇到问题？

1. 查看 API 文档：`http://114.55.225.210:8000/docs`
2. 检查服务状态：`curl http://114.55.225.210:8000/health`
3. 查看完整示例：`python /var/www/watermark-api/example_usage.py`
4. 联系技术支持

## 🎉 开始使用

现在你已经准备好了！选择你喜欢的编程语言，开始去除水印吧：

- 📖 **Python**：查看 `example_usage.py` 中的 10 个示例
- 🌐 **JavaScript**：示例中有完整的 Node.js 代码
- 💻 **cURL**：使用命令行快速测试

祝你使用愉快！🎊
