# Design: Watermark Removal API

## Context

用户需要一个 Python 后端服务，提供图片和视频水印去除功能。服务需要：
- 支持直接上传文件处理
- 支持通过 URL 下载后处理
- 使用 POST 方法，传入 sid 进行请求追踪
- 基于主流开源框架实现

### Stakeholders
- 前端应用开发者（API 调用方）
- 运维团队（服务部署和监控）

## Goals / Non-Goals

### Goals
- 提供稳定可靠的水印去除 REST API
- 支持常见图片格式（JPG、PNG、WebP）
- 支持常见视频格式（MP4、MOV、AVI）
- 合理的响应时间（图片 < 10s，视频根据时长异步处理）
- 清晰的错误处理和状态反馈

### Non-Goals
- 不支持批量处理（V1 版本）
- 不实现用户认证系统（仅通过 sid 追踪）
- 不支持实时流处理
- 不保证 100% 水印去除效果（依赖算法能力）

## Decisions

### 1. Web 框架选择：FastAPI

**决策**: 使用 FastAPI 作为 Web 框架

**理由**:
- 原生支持异步，适合 I/O 密集型任务
- 自动生成 OpenAPI 文档
- 内置请求验证（Pydantic）
- 高性能，接近 Node.js 和 Go
- Python 生态中最现代的选择

**备选方案**:
- Flask: 更简单但不支持原生异步
- Django: 过重，不适合纯 API 服务

### 2. 水印去除引擎：LaMa + OpenCV

**决策**: 使用 LaMa (Large Mask Inpainting) 模型进行图像修复，OpenCV 处理视频帧

**理由**:
- LaMa 是当前开源最强的图像修复模型之一
- 支持不规则区域的高质量修复
- 可以通过 `lama-cleaner` 库快速集成
- OpenCV 成熟稳定，视频处理能力强

**备选方案**:
- 简单的图像处理（模糊、裁剪）：效果差
- 商业 API（如 Remove.bg）：成本高，依赖外部服务
- TELEA/NS 算法：速度快但效果一般

### 3. 任务处理架构

**决策**:
- 图片：同步处理，直接返回结果
- 视频：异步处理，返回任务 ID，轮询获取结果

**理由**:
- 图片处理通常 < 10s，同步可接受
- 视频处理时间不可控，异步避免超时
- 简化客户端集成（不需要 WebSocket）

**实现方式**:
- 使用 Celery + Redis 作为异步任务队列
- 或使用 FastAPI BackgroundTasks（轻量场景）

### 4. 文件存储策略

**决策**: 本地临时存储 + 定时清理

**理由**:
- V1 版本简化实现
- 处理完成后文件保留 1 小时供下载
- Cron 任务定期清理过期文件

**后续扩展**:
- 可迁移到 OSS/S3 对象存储
- 支持 CDN 加速下载

### 5. API 设计

```
POST /api/v1/watermark/image
  - Body: multipart/form-data
  - Fields: sid (string), file (binary), mask (binary, optional)
  - Response: { "sid": "xxx", "result_url": "xxx", "status": "success" }

POST /api/v1/watermark/video
  - Body: multipart/form-data
  - Fields: sid (string), file (binary), mask_regions (json, optional)
  - Response: { "sid": "xxx", "task_id": "xxx", "status": "processing" }

POST /api/v1/watermark/url
  - Body: application/json
  - Fields: { "sid": "xxx", "url": "xxx", "type": "image|video", "mask": {} }
  - Response: 同上（根据 type 返回）

GET /api/v1/watermark/task/{task_id}
  - Response: { "task_id": "xxx", "status": "processing|completed|failed", "result_url": "xxx" }
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        FastAPI App                          │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ /image API   │  │ /video API   │  │ /url API     │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                 │                 │               │
│         ▼                 ▼                 ▼               │
│  ┌─────────────────────────────────────────────────┐       │
│  │              Request Validator                   │       │
│  │         (Pydantic Models + sid check)           │       │
│  └─────────────────────────────────────────────────┘       │
│         │                 │                 │               │
│         ▼                 ▼                 ▼               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Image        │  │ Video        │  │ URL          │      │
│  │ Processor    │  │ Processor    │  │ Downloader   │      │
│  │ (sync)       │  │ (async task) │  │ + Router     │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                 │                 │               │
│         ▼                 ▼                 ▼               │
│  ┌─────────────────────────────────────────────────┐       │
│  │           Watermark Removal Engine              │       │
│  │    (LaMa Model + OpenCV Video Processing)       │       │
│  └─────────────────────────────────────────────────┘       │
│                           │                                 │
│                           ▼                                 │
│  ┌─────────────────────────────────────────────────┐       │
│  │              File Storage Manager               │       │
│  │         (Local Temp + Cleanup Cron)             │       │
│  └─────────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Redis (Task Queue)                       │
│              (Celery Worker for Video Tasks)                │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
app/
├── main.py                 # FastAPI 应用入口
├── config.py               # 配置管理
├── api/
│   ├── __init__.py
│   ├── v1/
│   │   ├── __init__.py
│   │   ├── router.py       # 路由汇总
│   │   ├── watermark.py    # 水印去除接口
│   │   └── task.py         # 任务状态查询接口
├── models/
│   ├── __init__.py
│   ├── request.py          # 请求模型
│   └── response.py         # 响应模型
├── services/
│   ├── __init__.py
│   ├── watermark_service.py    # 水印去除核心逻辑
│   ├── image_processor.py      # 图片处理
│   ├── video_processor.py      # 视频处理
│   └── url_downloader.py       # URL 下载
├── tasks/
│   ├── __init__.py
│   └── video_tasks.py      # Celery 异步任务
├── utils/
│   ├── __init__.py
│   ├── file_utils.py       # 文件操作工具
│   └── validators.py       # 验证工具
├── storage/
│   └── temp/               # 临时文件存储
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

## Risks / Trade-offs

| Risk | Impact | Mitigation |
|------|--------|------------|
| LaMa 模型加载慢 | 首次请求延迟高 | 应用启动时预加载模型 |
| GPU 依赖 | 部署复杂度增加 | 支持 CPU 模式（降级方案） |
| 大文件处理 OOM | 服务崩溃 | 限制文件大小，流式处理 |
| 视频处理耗时长 | 用户体验差 | 进度回调，预估时间 |
| 临时文件堆积 | 磁盘空间不足 | 定时清理 + 监控告警 |

## Migration Plan

1. **Phase 1**: 部署基础服务（FastAPI + LaMa）
2. **Phase 2**: 添加视频处理能力（Celery + Redis）
3. **Phase 3**: 性能优化（GPU 加速、缓存）
4. **Phase 4**: 生产化（监控、日志、限流）

## Open Questions

1. 是否需要支持自定义水印区域（用户标注 mask）？
   - 建议：V1 支持自动检测，可选传入 mask

2. 视频处理进度是否需要实时推送？
   - 建议：V1 使用轮询，后续可加 WebSocket

3. 文件大小限制？
   - 建议：图片 < 20MB，视频 < 500MB

4. 并发处理能力要求？
   - 需要明确预期 QPS，以确定是否需要多实例部署
