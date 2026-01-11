#!/usr/bin/env python3
"""独立测试抖音无水印提取"""
import asyncio
import httpx
import re
import json


async def test_douyin_extract():
    """测试抖音链接提取"""
    print("=" * 60)
    print("🎬 测试抖音无水印提取")
    print("=" * 60)

    url = "https://v.douyin.com/5VjhpjyzNL0/"

    try:
        # 创建HTTP客户端
        async with httpx.AsyncClient(
            timeout=30,
            follow_redirects=True,
            headers={
                'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1'
            }
        ) as client:

            print(f"\n1️⃣ 访问分享链接...")
            print(f"   URL: {url}")

            response = await client.get(url)
            final_url = str(response.url)
            html_content = response.text

            print(f"   ✅ 最终URL: {final_url}")
            print(f"   📄 内容长度: {len(html_content)} 字符")

            # 2. 尝试解析HTML
            print(f"\n2️⃣ 解析HTML数据...")

            # 方法1: 查找 window._ROUTER_DATA
            router_data_match = re.search(
                r'window\._ROUTER_DATA\s*=\s*({.+?});',
                html_content
            )

            video_url = None

            if router_data_match:
                print(f"   ✅ 找到 window._ROUTER_DATA")

                try:
                    data_str = router_data_match.group(1)
                    data = json.loads(data_str)

                    # 从路由数据中提取视频信息
                    loader_data = data.get('loaderData', {})

                    for key in loader_data:
                        if 'videoData' in loader_data[key]:
                            video_data = loader_data[key]['videoData']
                            video_info = video_data.get('video_info', {})

                            title = video_info.get('desc', '未命名视频')
                            author = video_info.get('author', {}).get('nickname', '未知作者')

                            play_addr = video_info.get('play_addr', {})
                            url_list = play_addr.get('url_list', [])

                            if url_list:
                                watermark_url = url_list[0]
                                # 替换为无水印URL
                                no_watermark_url = watermark_url.replace('/playwm/', '/play/')

                                print(f"\n3️⃣ 提取成功!")
                                print(f"   📺 标题: {title}")
                                print(f"   👤 作者: {author}")
                                print(f"   🔗 原始URL(带水印):")
                                print(f"      {watermark_url[:100]}...")
                                print(f"   ✨ 无水印URL:")
                                print(f"      {no_watermark_url[:100]}...")

                                video_url = no_watermark_url
                                break

                except Exception as e:
                    print(f"   ⚠️ 解析JSON失败: {str(e)}")

            # 方法2: 如果方法1失败，尝试查找 video 标签
            if not video_url:
                print(f"\n   尝试方法2: 查找video标签...")
                video_url_match = re.search(r'<video[^>]*src="([^"]*)"', html_content)

                if video_url_match:
                    video_url = video_url_match.group(1)
                    print(f"   ✅ 找到video标签URL")

            # 方法3: 查找 playAddr
            if not video_url:
                print(f"\n   尝试方法3: 查找playAddr...")
                playaddr_match = re.search(r'"playAddr":"([^"]*)"', html_content)

                if playaddr_match:
                    url = playaddr_match.group(1).replace('\\u002F', '/')
                    video_url = url.replace('/playwm/', '/play/')
                    print(f"   ✅ 找到playAddr URL")

            if video_url:
                print(f"\n4️⃣ 最终结果:")
                print(f"   ✅ 成功提取无水印视频链接")
                print(f"\n🎉 完整的无水印视频URL:")
                print(f"   {video_url}")

                # 测试下载视频头
                print(f"\n5️⃣ 测试视频URL有效性...")
                try:
                    head_response = await client.head(video_url)
                    print(f"   HTTP状态码: {head_response.status_code}")

                    if head_response.status_code == 200:
                        content_length = head_response.headers.get('content-length', 'unknown')
                        content_type = head_response.headers.get('content-type', 'unknown')
                        print(f"   ✅ 视频可访问")
                        print(f"   📦 大小: {content_length} bytes")
                        print(f"   📋 类型: {content_type}")
                    else:
                        print(f"   ⚠️ 视频访问异常")

                except Exception as e:
                    print(f"   ⚠️ 访问测试失败: {str(e)}")

                return True

            else:
                print(f"\n❌ 未能提取到视频URL")
                print(f"   提示: 可能是视频已删除、私密视频或平台策略变化")
                return False

    except Exception as e:
        print(f"\n❌ 异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    asyncio.run(test_douyin_extract())
