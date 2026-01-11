# Tasks: Watermark Removal API

## 1. Project Setup
- [x] 1.1 初始化 Python 项目结构
- [x] 1.2 创建 requirements.txt（FastAPI, Pydantic, OpenCV, lama-cleaner 等）
- [x] 1.3 配置 Dockerfile 和 docker-compose.yml
- [x] 1.4 设置环境变量和配置管理（config.py）

## 2. Core API Framework
- [x] 2.1 创建 FastAPI 应用入口（main.py）
- [x] 2.2 定义请求/响应 Pydantic 模型（models/）
- [x] 2.3 实现 API 路由结构（api/v1/）
- [x] 2.4 添加全局错误处理和中间件

## 3. Image Watermark Removal
- [x] 3.1 集成 LaMa 模型（lama-cleaner）- 使用 OpenCV 作为备选方案
- [x] 3.2 实现图片预处理（格式转换、尺寸限制）
- [x] 3.3 实现 `/api/v1/watermark/image` 接口
- [x] 3.4 添加水印自动检测能力（可选）
- [x] 3.5 编写图片处理单元测试

## 4. Video Watermark Removal
- [x] 4.1 配置 Celery + Redis 任务队列
- [x] 4.2 实现视频帧提取（OpenCV）
- [x] 4.3 实现逐帧水印去除
- [x] 4.4 实现帧合成为视频
- [x] 4.5 实现 `/api/v1/watermark/video` 接口
- [x] 4.6 实现任务状态查询接口 `/api/v1/watermark/task/{task_id}`
- [x] 4.7 编写视频处理单元测试

## 5. URL Download Handler
- [x] 5.1 实现 URL 下载器（支持重定向、超时处理）
- [x] 5.2 实现文件类型检测（图片/视频）
- [x] 5.3 实现 `/api/v1/watermark/url` 接口
- [x] 5.4 添加 URL 安全校验（防止 SSRF）

## 6. File Storage Management
- [x] 6.1 实现临时文件存储管理
- [x] 6.2 实现文件清理定时任务
- [x] 6.3 添加文件大小限制检查

## 7. Testing & Documentation
- [x] 7.1 编写集成测试
- [x] 7.2 配置 OpenAPI 文档
- [x] 7.3 编写 API 使用示例

## 8. Deployment
- [x] 8.1 测试 Docker 构建
- [x] 8.2 配置生产环境变量
- [ ] 8.3 部署到服务器
- [ ] 8.4 验证所有接口功能
