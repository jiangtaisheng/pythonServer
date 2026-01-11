"""
水印去除 API 使用范例
Watermark Removal API Usage Examples
"""

import requests
from pathlib import Path


# API 配置
API_BASE_URL = "http://114.55.225.210:8000"


def example_1_remove_image_watermark():
    """范例1: 去除图片水印"""
    print("=" * 60)
    print("范例1: 去除图片水印")
    print("=" * 60)

    # 准备图片文件
    image_path = "test_image.jpg"  # 替换为你的图片路径

    # 发送请求
    url = f"{API_BASE_URL}/api/v1/watermark/image"
    files = {
        'file': (image_path, open(image_path, 'rb'), 'image/jpeg')
    }
    data = {
        'sid': 'test_request_001'  # 请求追踪ID
    }

    print(f"正在处理图片: {image_path}")
    response = requests.post(url, files=files, data=data)

    # 处理响应
    if response.status_code == 200:
        result = response.json()
        print(f"✅ 状态: {result['status']}")
        print(f"✅ SID: {result['sid']}")

        if result['status'] == 'success':
            # 下载处理后的图片
            result_url = f"{API_BASE_URL}{result['result_url']}"
            result_response = requests.get(result_url)

            output_path = "output_no_watermark.jpg"
            with open(output_path, 'wb') as f:
                f.write(result_response.content)

            print(f"✅ 结果已保存到: {output_path}")
        else:
            print(f"❌ 错误: {result.get('message', '处理失败')}")
    else:
        print(f"❌ 请求失败: {response.status_code}")


def example_2_remove_image_with_mask():
    """范例2: 使用自定义蒙版去除指定区域的水印"""
    print("\n" + "=" * 60)
    print("范例2: 使用自定义蒙版去除指定区域的水印")
    print("=" * 60)

    # 准备图片和蒙版文件
    image_path = "image_with_watermark.png"
    mask_path = "mask.png"  # 白色区域 = 水印区域

    url = f"{API_BASE_URL}/api/v1/watermark/image"
    files = {
        'file': (image_path, open(image_path, 'rb'), 'image/png'),
        'mask': (mask_path, open(mask_path, 'rb'), 'image/png')
    }
    data = {
        'sid': 'test_request_002'
    }

    print(f"正在处理图片（使用自定义蒙版）: {image_path}")
    response = requests.post(url, files=files, data=data)

    if response.status_code == 200:
        result = response.json()
        print(f"✅ 状态: {result['status']}")

        if result['status'] == 'success':
            result_url = f"{API_BASE_URL}{result['result_url']}"
            result_response = requests.get(result_url)

            output_path = "output_with_mask.png"
            with open(output_path, 'wb') as f:
                f.write(result_response.content)

            print(f"✅ 结果已保存到: {output_path}")


def example_3_remove_video_watermark():
    """范例3: 去除视频水印（异步处理）"""
    print("\n" + "=" * 60)
    print("范例3: 去除视频水印（异步处理）")
    print("=" * 60)

    # 准备视频文件
    video_path = "video_with_watermark.mp4"

    url = f"{API_BASE_URL}/api/v1/watermark/video"
    files = {
        'file': (video_path, open(video_path, 'rb'), 'video/mp4')
    }
    data = {
        'sid': 'test_request_003',
        # 可选：指定水印区域 JSON 格式
        # 'mask_regions': '[{"x": 100, "y": 100, "width": 200, "height": 50}]'
    }

    print(f"正在提交视频处理任务: {video_path}")
    response = requests.post(url, files=files, data=data)

    if response.status_code == 200:
        result = response.json()
        print(f"✅ 状态: {result['status']}")
        print(f"✅ 任务ID: {result['task_id']}")
        print(f"✅ SID: {result['sid']}")

        # 轮询任务状态
        task_id = result['task_id']
        print(f"\n正在轮询任务状态...")

        import time
        max_attempts = 60  # 最多等待60次（约5分钟）

        for attempt in range(max_attempts):
            time.sleep(5)  # 每5秒检查一次

            status_response = requests.get(
                f"{API_BASE_URL}/api/v1/watermark/task/{task_id}"
            )

            if status_response.status_code == 200:
                status_data = status_response.json()
                progress = status_data.get('progress', 0)
                status = status_data['status']

                print(f"进度: {progress}% | 状态: {status}")

                if status == 'completed':
                    # 下载处理后的视频
                    result_url = f"{API_BASE_URL}{status_data['result_url']}"
                    result_response = requests.get(result_url)

                    output_path = "output_video_no_watermark.mp4"
                    with open(output_path, 'wb') as f:
                        f.write(result_response.content)

                    print(f"\n✅ 视频处理完成！")
                    print(f"✅ 结果已保存到: {output_path}")
                    break
                elif status == 'failed':
                    print(f"\n❌ 视频处理失败: {status_data.get('message')}")
                    break
            else:
                print(f"❌ 无法获取任务状态")
                break


def example_4_remove_from_url():
    """范例4: 从URL处理图片"""
    print("\n" + "=" * 60)
    print("范例4: 从URL处理图片")
    print("=" * 60)

    url = f"{API_BASE_URL}/api/v1/watermark/url"
    payload = {
        "sid": "test_request_004",
        "url": "https://example.com/image_with_watermark.jpg",
        "type": "image",
        # 可选：指定水印区域
        "mask_regions": [
            {"x": 0, "y": 0, "width": 150, "height": 50}  # 左上角
        ]
    }

    print(f"正在从URL下载并处理图片...")
    response = requests.post(url, json=payload)

    if response.status_code == 200:
        result = response.json()
        print(f"✅ 状态: {result['status']}")

        if result['status'] == 'success':
            result_url = f"{API_BASE_URL}{result['result_url']}"
            result_response = requests.get(result_url)

            output_path = "output_from_url.jpg"
            with open(output_path, 'wb') as f:
                f.write(result_response.content)

            print(f"✅ 结果已保存到: {output_path}")
        else:
            print(f"❌ 错误: {result.get('message', '处理失败')}")
    else:
        print(f"❌ 请求失败: {response.status_code}")


def example_5_batch_process():
    """范例5: 批量处理多张图片"""
    print("\n" + "=" * 60)
    print("范例5: 批量处理多张图片")
    print("=" * 60)

    # 要处理的图片列表
    image_files = [
        "image1.jpg",
        "image2.png",
        "image3.jpg"
    ]

    url = f"{API_BASE_URL}/api/v1/watermark/image"

    for i, image_path in enumerate(image_files, 1):
        print(f"\n处理图片 {i}/{len(image_files)}: {image_path}")

        try:
            files = {
                'file': (image_path, open(image_path, 'rb'), 'image/jpeg')
            }
            data = {
                'sid': f'batch_request_{i:03d}'
            }

            response = requests.post(url, files=files, data=data)

            if response.status_code == 200:
                result = response.json()

                if result['status'] == 'success':
                    result_url = f"{API_BASE_URL}{result['result_url']}"
                    result_response = requests.get(result_url)

                    output_path = f"output_batch_{i}.jpg"
                    with open(output_path, 'wb') as f:
                        f.write(result_response.content)

                    print(f"✅ 已保存: {output_path}")
                else:
                    print(f"❌ 处理失败: {result.get('message')}")
            else:
                print(f"❌ 请求失败: {response.status_code}")

        except FileNotFoundError:
            print(f"⚠️ 文件不存在: {image_path}")


def example_6_python_async():
    """范例6: 使用异步Python客户端"""
    print("\n" + "=" * 60)
    print("范例6: 使用异步Python客户端（推荐用于高性能场景）")
    print("=" * 60)

    import asyncio
    import httpx

    async def remove_watermark_async(image_path: str):
        """异步去除水印"""
        async with httpx.AsyncClient(timeout=60.0) as client:
            # 上传图片
            url = f"{API_BASE_URL}/api/v1/watermark/image"

            with open(image_path, 'rb') as f:
                files = {'file': (image_path, f, 'image/jpeg')}
                data = {'sid': 'async_request_001'}

                response = await client.post(url, files=files, data=data)

            if response.status_code == 200:
                result = response.json()

                if result['status'] == 'success':
                    # 下载结果
                    result_url = f"{API_BASE_URL}{result['result_url']}"
                    result_response = await client.get(result_url)

                    output_path = "output_async.jpg"
                    with open(output_path, 'wb') as f:
                        f.write(result_response.content)

                    print(f"✅ 异步处理完成: {output_path}")
                    return output_path

    # 运行异步函数
    asyncio.run(remove_watermark_async("test_image.jpg"))


def example_7_curl_commands():
    """范例7: cURL 命令行工具"""
    print("\n" + "=" * 60)
    print("范例7: cURL 命令行工具使用方法")
    print("=" * 60)

    print("\n1️⃣ 去除图片水印:")
    print(f'''curl -X POST "{API_BASE_URL}/api/v1/watermark/image" \\
  -F "sid=test_001" \\
  -F "file=@/path/to/image.jpg" \\
  -o response.json''')

    print("\n2️⃣ 去除视频水印:")
    print(f'''curl -X POST "{API_BASE_URL}/api/v1/watermark/video" \\
  -F "sid=test_002" \\
  -F "file=@/path/to/video.mp4" \\
  -F 'mask_regions=[{"x":100,"y":100,"width":200,"height":50}]' \\
  -o response.json''')

    print("\n3️⃣ 从URL处理:")
    print(f'''curl -X POST "{API_BASE_URL}/api/v1/watermark/url" \\
  -H "Content-Type: application/json" \\
  -d '{{"sid":"test_003","url":"https://example.com/img.jpg","type":"image"}}' \\
  -o response.json''')

    print("\n4️⃣ 检查任务状态:")
    print(f'''curl "{API_BASE_URL}/api/v1/watermark/task/{{task_id}}"''')

    print("\n5️⃣ 下载结果文件:")
    print(f'''curl "{API_BASE_URL}/api/v1/files/result_abc123.jpg" -o output.jpg''')


def example_8_error_handling():
    """范例8: 错误处理和重试"""
    print("\n" + "=" * 60)
    print("范例8: 完整的错误处理和重试机制")
    print("=" * 60)

    def remove_watermark_with_retry(image_path: str, max_retries: int = 3):
        """带重试的水印去除函数"""

        for attempt in range(max_retries):
            try:
                url = f"{API_BASE_URL}/api/v1/watermark/image"

                with open(image_path, 'rb') as f:
                    files = {'file': (image_path, f, 'image/jpeg')}
                    data = {'sid': f'retry_{attempt}'}

                    response = requests.post(url, files=files, data=data, timeout=60)

                if response.status_code == 200:
                    result = response.json()

                    if result['status'] == 'success':
                        # 下载结果
                        result_url = f"{API_BASE_URL}{result['result_url']}"
                        result_response = requests.get(result_url)

                        output_path = "output_with_retry.jpg"
                        with open(output_path, 'wb') as f:
                            f.write(result_response.content)

                        print(f"✅ 成功！结果已保存: {output_path}")
                        return True
                    else:
                        print(f"⚠️ 处理失败: {result.get('message')}")
                        if attempt < max_retries - 1:
                            print(f"🔄 正在重试... ({attempt + 1}/{max_retries})")
                else:
                    print(f"❌ HTTP错误: {response.status_code}")
                    if attempt < max_retries - 1:
                        print(f"🔄 正在重试... ({attempt + 1}/{max_retries})")

            except requests.exceptions.Timeout:
                print(f"⏰ 请求超时")
                if attempt < max_retries - 1:
                    print(f"🔄 正在重试... ({attempt + 1}/{max_retries})")
            except requests.exceptions.ConnectionError:
                print(f"❌ 连接错误")
                if attempt < max_retries - 1:
                    print(f"🔄 正在重试... ({attempt + 1}/{max_retries})")
            except Exception as e:
                print(f"❌ 未知错误: {str(e)}")
                break

        print(f"❌ 所有重试均失败")
        return False

    # 使用示例（需要实际文件）
    # remove_watermark_with_retry("test_image.jpg")


def example_9_javascript():
    """范例9: JavaScript/Node.js 客户端"""
    print("\n" + "=" * 60)
    print("范例9: JavaScript/Node.js 客户端代码")
    print("=" * 60)

    js_code = '''
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

async function removeWatermark(imagePath) {
  try {
    // 创建表单数据
    const form = new FormData();
    form.append('sid', 'js_request_001');
    form.append('file', fs.createReadStream(imagePath));

    // 发送请求
    const response = await axios.post(
      'http://114.55.225.210:8000/api/v1/watermark/image',
      form,
      { headers: form.getHeaders(), timeout: 60000 }
    );

    if (response.data.status === 'success') {
      // 下载结果
      const resultUrl = `http://114.55.225.210:8000${response.data.result_url}`;
      const resultResponse = await axios({
        method: 'GET',
        url: resultUrl,
        responseType: 'stream'
      });

      // 保存文件
      const writer = fs.createWriteStream('output_js.jpg');
      resultResponse.data.pipe(writer);

      return new Promise((resolve, reject) => {
        writer.on('finish', resolve);
        writer.on('error', reject);
      });
    }
  } catch (error) {
    console.error('处理失败:', error.message);
  }
}

// 使用
removeWatermark('./image.jpg').then(() => console.log('完成!'));
'''
    print(js_code)


def example_10_check_health():
    """范例10: 检查API健康状态"""
    print("\n" + "=" * 60)
    print("范例10: 检查API健康状态")
    print("=" * 60)

    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)

        if response.status_code == 200:
            result = response.json()
            print(f"✅ API 状态: {result['status']}")
            print(f"✅ 服务正常运行")
            return True
        else:
            print(f"❌ API 异常: {response.status_code}")
            return False

    except requests.exceptions.ConnectionError:
        print(f"❌ 无法连接到服务器")
        return False
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        return False


# 主程序
if __name__ == "__main__":
    print("🎯 水印去除 API 使用范例集")
    print(f"📍 API 地址: {API_BASE_URL}")
    print("=" * 60)

    # 检查API健康状态
    if example_10_check_health():
        print("\n✅ API 服务正常，可以开始使用！\n")

        # 取消注释你想运行的范例：
        # example_1_remove_image_watermark()
        # example_2_remove_image_with_mask()
        # example_3_remove_video_watermark()
        # example_4_remove_from_url()
        # example_5_batch_process()
        # example_6_python_async()
        # example_7_curl_commands()
        # example_8_error_handling()
        # example_9_javascript()

        print("\n📚 请取消注释你想运行的范例代码")
        print("📖 更多信息请查看: /var/www/watermark-api/README.md")
    else:
        print("\n❌ API 服务未响应，请检查服务器状态")
