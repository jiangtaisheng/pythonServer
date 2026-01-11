#!/usr/bin/env python3
"""调试抖音HTML内容"""
import asyncio
import httpx
import re


async def inspect_douyin_html():
    """检查抖音HTML内容"""
    url = "https://v.douyin.com/5VjhpjyzNL0/"

    async with httpx.AsyncClient(
        timeout=30,
        follow_redirects=True,
        headers={
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1'
        }
    ) as client:

        response = await client.get(url)
        html = response.text

        print(f"HTML长度: {len(html)}")
        print(f"\n查找关键词...")

        # 查找各种可能的数据标记
        keywords = [
            'window._ROUTER_DATA',
            'window.__INITIAL_STATE__',
            'videoUrl',
            'playAddr',
            'play_addr',
            '"src":"',
            'video_id'
        ]

        found = []
        for keyword in keywords:
            if keyword in html:
                count = html.count(keyword)
                found.append(f"  ✅ '{keyword}': 出现 {count} 次")
            else:
                found.append(f"  ❌ '{keyword}': 未找到")

        print(f"\n关键词搜索结果:")
        for f in found:
            print(f)

        # 尝试找到JSON数据
        print(f"\n\n查找JSON数据...")

        # 查找 routerData
        router_match = re.search(r'window\._ROUTER_DATA\s*=\s*({.+?});', html)
        if router_match:
            print("  找到 window._ROUTER_DATA")
            data_str = router_match.group(1)[:500]  # 只显示前500字符
            print(f"  内容预览: {data_str}...")

        # 查找 video 标签
        video_match = re.search(r'<video[^>]*>', html)
        if video_match:
            print(f"\n  找到video标签: {video_match.group(0)}")

        # 查找script标签中的数据
        scripts = re.findall(r'<script[^>]*>(.+?)</script>', html, re.DOTALL)
        print(f"\n  找到 {len(scripts)} 个script标签")

        # 查找包含 video 的script
        for i, script in enumerate(scripts):
            if 'video' in script.lower() and len(script) > 1000:
                print(f"\n  Script #{i+1} 包含 video 关键词")
                print(f"  长度: {len(script)} 字符")
                # 显示前300字符
                preview = script[:300].replace('\n', ' ')
                print(f"  预览: {preview}...")
                if i >= 2:  # 只显示前3个
                    break

        # 保存完整HTML用于调试
        with open('douyin_html.html', 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"\n  完整HTML已保存到: douyin_html.html")


if __name__ == "__main__":
    asyncio.run(inspect_douyin_html())
