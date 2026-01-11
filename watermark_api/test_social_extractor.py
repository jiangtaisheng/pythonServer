#!/usr/bin/env python3
"""测试社交媒体无水印提取功能"""
import sys
sys.path.append('/Users/jiaangtaisheng/Desktop/PythonServer/watermark_api')

import asyncio
from services.social_media_extractor import SocialMediaExtractor


async def test_douyin_extract():
    """测试抖音链接提取"""
    print("=" * 60)
    print("测试抖音无水印提取")
    print("=" * 60)

    url = "https://v.douyin.com/5VjhpjyzNL0/"

    extractor = SocialMediaExtractor()

    try:
        print(f"\n📥 正在提取: {url}")
        result = await extractor.extract(url)

        print(f"\n📊 提取结果:")
        print(f"  平台: {result.get('platform', 'unknown')}")
        print(f"  状态: {'✅ 成功' if result.get('success') else '❌ 失败'}")

        if result.get('success'):
            print(f"  标题: {result.get('title', 'N/A')}")
            print(f"  作者: {result.get('author', 'N/A')}")
            print(f"  封面: {result.get('cover_url', 'N/A')}")
            print(f"\n🎬 无水印视频URL:")
            print(f"  {result.get('video_url', 'N/A')}")
            print(f"\n📝 原始URL:")
            print(f"  {result.get('original_url', 'N/A')}")
        else:
            print(f"  错误: {result.get('error', 'Unknown error')}")

    except Exception as e:
        print(f"\n❌ 异常: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        await extractor.close()


if __name__ == "__main__":
    asyncio.run(test_douyin_extract())
