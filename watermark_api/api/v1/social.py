"""社交媒体无水印提取API路由"""
from typing import Optional
from fastapi import APIRouter, HTTPException, Request, Form
from pydantic import BaseModel, Field, HttpUrl

from services.social_media_extractor import SocialMediaExtractor
from models.response import ProcessingStatus

router = APIRouter(prefix="/social", tags=["social-media"])
extractor = SocialMediaExtractor()


class SocialMediaRequest(BaseModel):
    """社交媒体内容提取请求"""
    url: HttpUrl = Field(..., description="社交媒体分享链接")
    sid: str = Field(..., description="请求追踪标识符")


class SocialMediaResponse(BaseModel):
    """社交媒体内容提取响应"""
    sid: str
    platform: str
    status: ProcessingStatus
    title: Optional[str] = None
    author: Optional[str] = None
    content_type: str = "unknown"  # video 或 image
    video_url: Optional[str] = None
    images: Optional[list[str]] = None
    cover_url: Optional[str] = None
    download_url: Optional[str] = None
    message: Optional[str] = None


@router.post("/extract", response_model=SocialMediaResponse)
async def extract_social_media(
    request: Request,
    body: SocialMediaRequest
):
    """
    提取社交媒体无水印内容

    支持的平台：
    - 抖音 (douyin.com)
    - 快手 (kuaishou.com)
    - 小红书 (xiaohongshu.com)
    - 更多平台持续添加中...

    ## 原理说明

    ### 抖音视频无水印提取原理：
    1. 抖音服务器提供两种视频版本：
       - playwm: 带水印版本 (play with watermark)
       - play: 无水印版本

    2. 在HTML数据中找到 video.play_addr.url_list 字段
       该字段包含带水印的视频URL (包含 playwm)

    3. 将URL中的 playwm 替换为 play
       即可获取无水印版本

    示例：
    - 带水印: https://aweme.snssdk.com/aweme/v1/playwm/...
    - 无水印: https://aweme.snssdk.com/aweme/v1/play/...

    ## 使用示例

    ### 抖音视频
    ```json
    {
      "sid": "req_001",
      "url": "https://v.douyin.com/5VjhpjyzNL0/"
    }
    ```

    ### 响应
    ```json
    {
      "sid": "req_001",
      "platform": "douyin",
      "status": "success",
      "title": "视频标题",
      "author": "作者名称",
      "content_type": "video",
      "video_url": "https://aweme.snssdk.com/aweme/v1/play/...",
      "cover_url": "https://封面图.jpg",
      "download_url": "/api/v1/files/download/xxx.mp4"
    }
    ```

    - **sid**: 请求追踪ID (必填)
    - **url**: 社交媒体分享链接 (必填)
    """
    try:
        # 提取内容
        result = await extractor.extract(str(body.url))

        if not result.get('success'):
            return SocialMediaResponse(
                sid=body.sid,
                platform=result.get('platform', 'unknown'),
                status=ProcessingStatus.ERROR,
                message=result.get('error', '提取失败')
            )

        # 构建响应
        platform = result['platform']
        video_url = result.get('video_url')
        images = result.get('images', [])

        # 确定内容类型
        if video_url:
            content_type = "video"
        elif images:
            content_type = "image"
        else:
            content_type = "unknown"

        # 生成下载链接
        download_url = None
        if video_url:
            # 对于视频，直接返回原始URL（让用户自己下载）
            download_url = video_url

        response = SocialMediaResponse(
            sid=body.sid,
            platform=platform,
            status=ProcessingStatus.SUCCESS,
            title=result.get('title'),
            author=result.get('author'),
            content_type=content_type,
            video_url=video_url,
            images=images if images else None,
            cover_url=result.get('cover_url'),
            download_url=download_url
        )

        return response

    except Exception as e:
        return SocialMediaResponse(
            sid=body.sid,
            platform="unknown",
            status=ProcessingStatus.ERROR,
            message=f"处理失败: {str(e)}"
        )


@router.post("/download")
async def download_social_media(
    sid: str = Form(..., description="请求追踪ID"),
    url: str = Form(..., description="无水印内容URL")
):
    """
    下载无水印内容（从提取的URL下载）

    将提取到的无水印内容URL下载并保存到服务器
    """
    pass  # 可选实现：下载到本地并提供文件服务
