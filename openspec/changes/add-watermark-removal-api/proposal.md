# Change: Add Watermark Removal API

## Why

需要提供图片和视频水印去除服务，支持直接上传文件或通过 URL 下载后处理，为用户提供便捷的水印去除能力。

## What Changes

- **ADDED** 图片水印去除 API 接口 (`POST /api/v1/watermark/image`)
- **ADDED** 视频水印去除 API 接口 (`POST /api/v1/watermark/video`)
- **ADDED** URL 水印去除 API 接口 (`POST /api/v1/watermark/url`)
- **ADDED** 基于开源框架的水印去除核心处理模块
- **ADDED** 文件上传和临时存储管理
- **ADDED** 异步任务处理机制（视频处理耗时较长）

## Impact

- Affected specs: `watermark-removal` (新增)
- Affected code:
  - `app/` - 主应用入口
  - `app/api/` - API 路由定义
  - `app/services/` - 水印去除服务逻辑
  - `app/models/` - 请求/响应数据模型
  - `app/utils/` - 工具函数（文件处理、URL下载等）
