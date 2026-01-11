"""
优化版抖音无水印提取器
使用API接口获取视频信息
"""
import asyncio
import httpx
import re
import json
from urllib.parse import parse_qs, urlparse


async def extract_douyin_v2(share_url: str) -> dict:
    """
    优化的抖音视频提取方法

    原理:
    1. 访问分享链接获取视频ID
    2. 调用抖音web API获取视频详情
    3. 替换 playwm → play 获取无水印版本
    """

    headers = {
        'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1',
        'Referer': 'https://www.douyin.com/',
        'Accept-Language': 'zh-CN,zh;q=0.9'
    }

    try:
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:

            # 步骤1: 访问分享链接，获取真实URL
            print("📥 访问分享链接...")
            response = await client.get(share_url, headers=headers)
            final_url = str(response.url)

            print(f"✅ 重定向URL: {final_url}")

            # 步骤2: 从URL中提取视频ID
            # 格式: https://www.iesdouyin.com/share/video/7565823755713383695/...
            video_id_match = re.search(r'/video/(\d+)', final_url)

            if not video_id_match:
                return {
                    'success': False,
                    'error': '无法从URL中提取视频ID'
                }

            video_id = video_id_match.group(1)
            print(f"🆔 视频ID: {video_id}")

            # 步骤3: 调用抖音API获取视频详情
            api_url = f"https://www.iesdouyin.com/web/api/v2/aweme/iteminfo/?item_ids={video_id}"

            print("📡 调用API获取视频信息...")
            api_response = await client.get(api_url, headers=headers)

            if api_response.status_code != 200:
                return {
                    'success': False,
                    'error': f'API调用失败: {api_response.status_code}'
                }

            api_data = api_response.json()

            # 检查响应
            if 'item_list' not in api_data or not api_data['item_list']:
                return {
                    'success': False,
                    'error': 'API返回数据格式错误'
                }

            item = api_data['item_list'][0]
            video_data = item.get('video', {})
            desc = item.get('desc', '未命名视频')
            author_info = item.get('author', {})
            author = author_info.get('nickname', '未知作者')

            print(f"📺 标题: {desc}")
            print(f"👤 作者: {author}")

            # 步骤4: 获取视频地址
            play_addr = video_data.get('play_addr', {})
            url_list = play_addr.get('url_list', [])

            if not url_list:
                return {
                    'success': False,
                    'error': '未找到视频地址'
                }

            watermark_url = url_list[0]
            print(f"🔗 原始URL(带水印): {watermark_url[:100]}...")

            # 步骤5: 替换为无水印URL
            # 抖音的URL格式: .../playwm/... → .../play/...
            no_watermark_url = watermark_url.replace('/playwm/', '/play/')

            print(f"✨ 无水印URL: {no_watermark_url[:100]}...")

            # 步骤6: 验证无水印URL
            print("\n🔍 验证无水印URL...")
            head_response = await client.head(no_watermark_url, headers=headers)

            if head_response.status_code == 200:
                content_length = head_response.headers.get('content-length', '0')
                print(f"✅ 视频可访问 - 大小: {int(content_length)/1024/1024:.2f}MB")
            else:
                print(f"⚠️  视频访问异常: {head_response.status_code}")
                # 即使HEAD失败，也返回URL，让用户尝试

            # 获取封面图
            cover_url = ''
            cover_data = video_data.get('cover', {})
            if cover_data and 'url_list' in cover_data and cover_data['url_list']:
                cover_url = cover_data['url_list'][0]

            return {
                'success': True,
                'platform': 'douyin',
                'title': desc,
                'author': author,
                'video_url': no_watermark_url,
                'original_url': watermark_url,
                'cover_url': cover_url,
                'video_id': video_id
            }

    except Exception as e:
        import traceback
        return {
            'success': False,
            'error': f'异常: {str(e)}',
            'traceback': traceback.format_exc()
        }


# 测试
async def test():
    url = "https://v.douyin.com/5VjhpjyzNL0/"

    print("=" * 60)
    print("🎬 优化版抖音无水印提取测试")
    print("=" * 60)
    print(f"\n链接: {url}\n")

    result = await extract_douyin_v2(url)

    print("\n" + "=" * 60)
    print("📊 最终结果")
    print("=" * 60)

    if result['success']:
        print(f"\n✅ 提取成功!")
        print(f"平台: {result['platform']}")
        print(f"标题: {result['title']}")
        print(f"作者: {result['author']}")
        print(f"视频ID: {result['video_id']}")
        print(f"\n无水印视频URL:")
        print(f"{result['video_url']}")
        print(f"\n封面图:")
        print(f"{result['cover_url']}")
    else:
        print(f"\n❌ 提取失败")
        print(f"错误: {result['error']}")
        if 'traceback' in result:
            print(f"\n详细错误:\n{result['traceback']}")


if __name__ == "__main__":
    asyncio.run(test())
