"""
社交媒体无水印提取 API 使用示例
支持：抖音、快手、小红书等平台
"""

import requests
import json


API_BASE_URL = "http://114.55.225.210:8000"


def example_1_extract_douyin_video():
    """示例1: 提取抖音无水印视频"""
    print("=" * 60)
    print("示例1: 提取抖音无水印视频")
    print("=" * 60)

    url = "https://v.douyin.com/5VjhpjyzNL0/"

    # 发送提取请求
    response = requests.post(
        f"{API_BASE_URL}/api/v1/social/extract",
        json={
            "sid": "douyin_001",
            "url": url
        }
    )

    if response.status_code == 200:
        result = response.json()

        print(f"✅ 平台: {result['platform']}")
        print(f"✅ 标题: {result.get('title', 'N/A')}")
        print(f"✅ 作者: {result.get('author', 'N/A')}")
        print(f"✅ 内容类型: {result['content_type']}")

        if result['status'] == 'success':
            # 获取无水印视频URL
            video_url = result.get('video_url')
            print(f"\n🎬 无水印视频URL:")
            print(f"   {video_url}")

            # 下载视频
            if video_url:
                print(f"\n📥 正在下载视频...")

                # 使用 httpx 或 requests 下载，需要处理重定向
                download_response = requests.get(
                    video_url,
                    headers={
                        'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X)'
                    },
                    stream=True
                )

                if download_response.status_code == 200:
                    filename = f"douyin_no_watermark_{result['sid']}.mp4"

                    with open(filename, 'wb') as f:
                        for chunk in download_response.iter_content(chunk_size=8192):
                            f.write(chunk)

                    print(f"✅ 视频已保存: {filename}")
                else:
                    print(f"❌ 下载失败: {download_response.status_code}")
        else:
            print(f"❌ 提取失败: {result.get('message')}")
    else:
        print(f"❌ 请求失败: {response.status_code}")


def example_2_extract_with_curl():
    """示例2: 使用 cURL 提取抖音视频"""
    print("\n" + "=" * 60)
    print("示例2: 使用 cURL 提取抖音无水印视频")
    print("=" * 60)

    print("""
# 1. 发送提取请求
curl -X POST "http://114.55.225.210:8000/api/v1/social/extract" \\
  -H "Content-Type: application/json" \\
  -d '{
    "sid": "douyin_002",
    "url": "https://v.douyin.com/5VjhpjyzNL0/"
  }' \\
  -o response.json

# 2. 查看响应
cat response.json | jq .

# 3. 从响应中提取 video_url
VIDEO_URL=$(cat response.json | jq -r '.video_url')

# 4. 下载无水印视频
curl -L "$VIDEO_URL" \\
  -H "User-Agent: Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X)" \\
  -o douyin_video.mp4

echo "✅ 视频已保存: douyin_video.mp4"
    """)


def example_3_batch_extract():
    """示例3: 批量提取多个抖音视频"""
    print("\n" + "=" * 60)
    print("示例3: 批量提取多个抖音视频")
    print("=" * 60)

    # 要提取的视频链接列表
    video_urls = [
        "https://v.douyin.com/5VjhpjyzNL0/",
        "https://v.douyin.com/another_link/",
        # 添加更多链接...
    ]

    results = []

    for i, url in enumerate(video_urls, 1):
        print(f"\n处理视频 {i}/{len(video_urls)}: {url}")

        response = requests.post(
            f"{API_BASE_URL}/api/v1/social/extract",
            json={
                "sid": f"batch_douyin_{i:03d}",
                "url": url
            }
        )

        if response.status_code == 200:
            result = response.json()

            if result['status'] == 'success':
                video_url = result.get('video_url')
                results.append({
                    'url': url,
                    'title': result.get('title'),
                    'video_url': video_url
                })

                print(f"✅ 标题: {result.get('title')}")
                print(f"✅ 视频URL: {video_url}")
            else:
                print(f"❌ 失败: {result.get('message')}")

    # 保存结果到文件
    with open('batch_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 批量提取完成！结果已保存到 batch_results.json")


def example_4_python_script():
    """示例4: 完整的Python脚本"""
    print("\n" + "=" * 60)
    print("示例4: 完整的Python脚本")
    print("=" * 60)

    script_code = '''
#!/usr/bin/env python3
"""
抖音无水印视频下载器
使用方法: python download_douyin.py <抖音分享链接>
"""

import requests
import sys
from urllib.parse import unquote


API_BASE_URL = "http://114.55.225.210:8000"


def download_no_watermark_video(share_url, output_file=None):
    """下载抖音无水印视频"""

    # 1. 提取无水印视频信息
    print("📤 正在提取视频信息...")
    response = requests.post(
        f"{API_BASE_URL}/api/v1/social/extract",
        json={
            "sid": "download_req",
            "url": share_url
        }
    )

    if response.status_code != 200:
        print(f"❌ API请求失败: {response.status_code}")
        return False

    result = response.json()

    if result['status'] != 'success':
        print(f"❌ 提取失败: {result.get('message')}")
        return False

    # 2. 获取视频信息
    title = result.get('title', '抖音视频')
    author = result.get('author', '未知作者')
    video_url = result.get('video_url')

    print(f"📺 标题: {title}")
    print(f"👤 作者: {author}")
    print(f"🔗 无水印URL: {video_url}")

    # 3. 下载视频
    print(f"\\n📥 正在下载视频...")

    download_response = requests.get(
        video_url,
        headers={
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X)'
        },
        stream=True
    )

    if download_response.status_code != 200:
        print(f"❌ 下载失败: {download_response.status_code}")
        return False

    # 4. 保存视频
    if not output_file:
        # 从标题生成文件名
        safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        output_file = f"{safe_title}.mp4"

    total_size = int(download_response.headers.get('content-length', 0))
    downloaded = 0

    with open(output_file, 'wb') as f:
        for chunk in download_response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)

                if total_size > 0:
                    progress = (downloaded / total_size) * 100
                    print(f"\\r进度: {progress:.1f}%", end='', flush=True)

    print(f"\\n✅ 视频已保存: {output_file}")
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使用方法: python download_douyin.py <抖音分享链接>")
        print("示例: python download_douyin.py https://v.douyin.com/5VjhpjyzNL0/")
        sys.exit(1)

    share_url = sys.argv[1]
    download_no_watermark_video(share_url)
'''
    print(script_code)


def example_5_fastapi_integration():
    """示例5: 集成到FastAPI应用中"""
    print("\n" + "=" * 60)
    print("示例5: 集成到FastAPI应用中")
    print("=" * 60)

    integration_code = '''
from fastapi import FastAPI, HTTPException
import httpx


app = FastAPI()


@app.post("/download/douyin")
async def download_douyin_video(url: str):
    """接收抖音链接，返回无水印视频"""

    # 调用水印API提取服务
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://114.55.225.210:8000/api/v1/social/extract",
            json={
                "sid": "app_request",
                "url": url
            }
        )

    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="提取失败")

    result = response.json()

    if result['status'] != 'success':
        raise HTTPException(status_code=400, detail=result.get('message'))

    # 返回无水印视频信息
    return {
        "title": result.get('title'),
        "author": result.get('author'),
        "video_url": result.get('video_url'),
        "cover_url": result.get('cover_url')
    }
'''
    print(integration_code)


def example_6_error_handling():
    """示例6: 完整的错误处理"""
    print("\n" + "=" * 60)
    print("示例6: 完整的错误处理和重试")
    print("=" * 60)

    error_handling_code = '''
import requests
import time


def extract_with_retry(url, max_retries=3):
    """带重试机制的提取函数"""

    for attempt in range(max_retries):
        try:
            response = requests.post(
                "http://114.55.225.210:8000/api/v1/social/extract",
                json={
                    "sid": f"retry_{attempt}",
                    "url": url
                },
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()

                if result['status'] == 'success':
                    return result
                else:
                    print(f"⚠️ 提取失败: {result.get('message')}")
            else:
                print(f"❌ HTTP错误: {response.status_code}")

        except requests.exceptions.Timeout:
            print(f"⏰ 请求超时")
        except requests.exceptions.ConnectionError:
            print(f"❌ 连接错误")
        except Exception as e:
            print(f"❌ 未知错误: {str(e)}")

        if attempt < max_retries - 1:
            print(f"🔄 重试中... ({attempt + 1}/{max_retries})")
            time.sleep(2)

    return None


# 使用
result = extract_with_retry("https://v.douyin.com/5VjhpjyzNL0/")
if result:
    print("✅ 提取成功!")
    print(f"视频URL: {result.get('video_url')}")
'''
    print(error_handling_code)


def example_7_web_interface():
    """示例7: 简单的Web界面"""
    print("\n" + "=" * 60)
    print("示例7: HTML/JavaScript Web界面")
    print("=" * 60)

    html_code = '''
<!DOCTYPE html>
<html>
<head>
    <title>抖音无水印视频下载器</title>
    <meta charset="utf-8">
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
        .container { background: #f5f5f5; padding: 30px; border-radius: 10px; }
        input[type="text"] { width: 70%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
        button { padding: 10px 20px; background: #007bff; color: white; border: none; border-radius: 5px; cursor: pointer; }
        button:hover { background: #0056b3; }
        .result { margin-top: 20px; padding: 15px; background: white; border-radius: 5px; display: none; }
        .error { color: red; }
        .success { color: green; }
        .download-link { display: block; margin-top: 10px; padding: 10px; background: #28a745; color: white; text-decoration: none; border-radius: 5px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎬 抖音无水印视频下载器</h1>

        <div>
            <input type="text" id="videoUrl" placeholder="粘贴抖音视频分享链接..." />
            <button onclick="extractVideo()">提取</button>
        </div>

        <div id="result" class="result"></div>
    </div>

    <script>
        async function extractVideo() {
            const url = document.getElementById('videoUrl').value;
            const resultDiv = document.getElementById('result');

            if (!url) {
                resultDiv.innerHTML = '<p class="error">请输入视频链接</p>';
                resultDiv.style.display = 'block';
                return;
            }

            resultDiv.innerHTML = '<p>⏳ 正在提取...</p>';
            resultDiv.style.display = 'block';

            try {
                const response = await fetch('http://114.55.225.210:8000/api/v1/social/extract', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        sid: 'web_' + Date.now(),
                        url: url
                    })
                });

                const result = await response.json();

                if (result.status === 'success') {
                    resultDiv.innerHTML = `
                        <p class="success">✅ 提取成功！</p>
                        <p><strong>标题:</strong> ${result.title || 'N/A'}</p>
                        <p><strong>作者:</strong> ${result.author || 'N/A'}</p>
                        <p><strong>平台:</strong> ${result.platform}</p>
                        <a href="${result.video_url}" class="download-link" download>📥 下载无水印视频</a>
                    `;
                } else {
                    resultDiv.innerHTML = `<p class="error">❌ ${result.message || '提取失败'}</p>`;
                }
            } catch (error) {
                resultDiv.innerHTML = `<p class="error">❌ 网络错误: ${error.message}</p>`;
            }
        }
    </script>
</body>
</html>
'''
    print(html_code)


# 主程序
if __name__ == "__main__":
    print("🎯 社交媒体无水印提取 API 使用示例")
    print("=" * 60)

    # 运行示例
    example_1_extract_douyin_video()
    example_2_extract_with_curl()
    example_3_batch_extract()
    example_4_python_script()
    example_5_fastapi_integration()
    example_6_error_handling()
    example_7_web_interface()

    print("\n" + "=" * 60)
    print("📚 更多信息:")
    print("📖 API文档: http://114.55.225.210:8000/docs")
    print("📖 示例代码: /var/www/watermark-api/example_social_media.py")
    print("=" * 60)
