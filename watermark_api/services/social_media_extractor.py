"""
社交媒体无水印提取服务
支持：抖音、快手、小红书等平台
"""
import re
import json
import httpx
from typing import Optional, Dict, Tuple
from urllib.parse import urlparse
import asyncio


class SocialMediaExtractor:
    """社交媒体无水印内容提取器"""

    def __init__(self):
        self.client = None
        self.timeout = 30

    async def get_client(self):
        """获取异步HTTP客户端"""
        if self.client is None:
            self.client = httpx.AsyncClient(
                timeout=self.timeout,
                follow_redirects=True,
                headers={
                    'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1'
                }
            )
        return self.client

    async def close(self):
        """关闭客户端"""
        if self.client:
            await self.client.aclose()
            self.client = None

    def detect_platform(self, url: str) -> str:
        """检测社交媒体平台"""
        if 'douyin.com' in url or 'iesdouyin.com' in url:
            return 'douyin'
        elif 'kuaishou.com' in url:
            return 'kuaishou'
        elif 'xiaohongshu.com' in url or 'xhslink.com' in url:
            return 'xiaohongshu'
        elif 'bilibili.com' in url or 'b23.tv' in url:
            return 'bilibili'
        elif 'weibo.com' in url or 'weibo.cn' in url:
            return 'weibo'
        else:
            return 'unknown'

    async def extract_douyin(self, share_url: str) -> Dict[str, any]:
        """
        提取抖音无水印视频

        原理：
        1. 抖音视频URL中 playwm 表示带水印 (play with watermark)
        2. 将 playwm 替换为 play 即可获取无水印版本
        """
        try:
            client = await self.get_client()

            # 1. 访问分享链接，获取真实页面
            response = await client.get(share_url)
            final_url = str(response.url)
            html_content = response.text

            # 2. 尝试从HTML中提取视频数据
            video_data = self._parse_douyin_html(html_content)

            if video_data and 'video_url' in video_data:
                # 3. 将带水印URL转换为无水印URL
                watermark_url = video_data['video_url']

                # 替换 playwm -> play
                no_watermark_url = watermark_url.replace('/playwm/', '/play/')

                return {
                    'platform': 'douyin',
                    'title': video_data.get('title', '抖音视频'),
                    'author': video_data.get('author', '未知作者'),
                    'cover_url': video_data.get('cover', ''),
                    'video_url': no_watermark_url,
                    'original_url': watermark_url,
                    'success': True
                }

            # 3. 如果HTML解析失败，尝试从页面URL中提取视频ID
            video_id = self._extract_douyin_video_id(final_url)

            if video_id:
                # 构造API请求获取视频信息
                api_url = f"https://www.iesdouyin.com/web/api/v2/aweme/iteminfo/?item_ids={video_id}"
                api_response = await client.get(api_url)

                if api_response.status_code == 200:
                    api_data = api_response.json()

                    try:
                        item_list = api_data.get('item_list', [])
                        if item_list:
                            video_info = item_list[0]
                            video_data = video_info.get('video', {})

                            # 获取播放地址列表
                            play_addr = video_data.get('play_addr', {})
                            url_list = play_addr.get('url_list', [])

                            if url_list:
                                watermark_url = url_list[0]
                                # 替换为无水印URL
                                no_watermark_url = watermark_url.replace('/playwm/', '/play/')

                                return {
                                    'platform': 'douyin',
                                    'title': video_info.get('desc', '抖音视频'),
                                    'author': video_info.get('author', {}).get('nickname', '未知作者'),
                                    'cover_url': video_data.get('cover', {}).get('url_list', [''])[0],
                                    'video_url': no_watermark_url,
                                    'original_url': watermark_url,
                                    'success': True
                                }
                    except Exception as e:
                        pass

            return {
                'platform': 'douyin',
                'success': False,
                'error': '无法提取视频信息'
            }

        except Exception as e:
            return {
                'platform': 'douyin',
                'success': False,
                'error': str(e)
            }

    def _parse_douyin_html(self, html: str) -> Optional[Dict]:
        """解析抖音HTML页面，提取视频信息"""
        try:
            # 方法1: 查找 window._ROUTER_DATA
            router_data_match = re.search(
                r'window\._ROUTER_DATA\s*=\s*({.+?});',
                html
            )

            if router_data_match:
                data_str = router_data_match.group(1)
                data = json.loads(data_str)

                # 从路由数据中提取视频信息
                try:
                    # 抖音新版页面结构
                    loader_data = data.get('loaderData', {})
                    for key in loader_data:
                        if 'videoData' in loader_data[key]:
                            video_data = loader_data[key]['videoData']
                            video_info = video_data.get('video_info', {})

                            return {
                                'title': video_info.get('desc', ''),
                                'author': video_info.get('author', {}).get('nickname', ''),
                                'cover': video_info.get('cover', ''),
                                'video_url': video_info.get('play_addr', {}).get('url_list', [''])[0]
                            }
                except:
                    pass

            # 方法2: 查找 video 标签
            video_url_match = re.search(r'<video[^>]*src="([^"]*)"', html)
            if video_url_match:
                return {
                    'video_url': video_url_match.group(1)
                }

            # 方法3: 查找 playAddr
            playaddr_match = re.search(r'"playAddr":"([^"]*)"', html)
            if playaddr_match:
                url = playaddr_match.group(1).replace('\\u002F', '/')
                return {
                    'video_url': url
                }

        except Exception as e:
            pass

        return None

    def _extract_douyin_video_id(self, url: str) -> Optional[str]:
        """从URL中提取抖音视频ID"""
        # 匹配 /video/数字 格式
        match = re.search(r'/video/(\d+)', url)
        if match:
            return match.group(1)

        # 匹配 share/video/数字 格式
        match = re.search(r'/share/video/(\d+)', url)
        if match:
            return match.group(1)

        return None

    async def extract_kuaishou(self, share_url: str) -> Dict[str, any]:
        """
        提取快手无水印视频

        原理：快手视频URL中的 playwm 表示带水印，替换为 play
        """
        try:
            client = await self.get_client()

            # 访问分享链接
            response = await client.get(share_url)
            final_url = str(response.url)
            html_content = response.text

            # 从HTML中提取视频URL
            video_data = self._parse_kuaishou_html(html_content)

            if video_data and 'video_url' in video_data:
                watermark_url = video_data['video_url']
                # 快手也使用 playwm/play 机制
                no_watermark_url = watermark_url.replace('/playwm/', '/play/')

                return {
                    'platform': 'kuaishou',
                    'title': video_data.get('title', '快手视频'),
                    'author': video_data.get('author', '快手用户'),
                    'cover_url': video_data.get('cover', ''),
                    'video_url': no_watermark_url,
                    'original_url': watermark_url,
                    'success': True
                }

            return {
                'platform': 'kuaishou',
                'success': False,
                'error': '无法提取视频信息'
            }

        except Exception as e:
            return {
                'platform': 'kuaishou',
                'success': False,
                'error': str(e)
            }

    def _parse_kuaishou_html(self, html: str) -> Optional[Dict]:
        """解析快手HTML页面"""
        try:
            # 查找视频URL
            video_url_match = re.search(r'"src":"([^"]*\.(mp4|flv))"', html)
            if video_url_match:
                url = video_url_match.group(1).replace('\\u002F', '/').replace('\\u003A', ':').replace('\\u003F', '?').replace('\\u003D', '=')
                return {
                    'video_url': url
                }

            # 查找 title
            title_match = re.search(r'<title>([^<]+)</title>', html)
            title = title_match.group(1) if title_match else '快手视频'

            return {'title': title}

        except Exception as e:
            return None

    async def extract_xiaohongshu(self, share_url: str) -> Dict[str, any]:
        """提取小红书无水印图片/视频"""
        try:
            client = await self.get_client()

            response = await client.get(share_url)
            html_content = response.text

            # 解析小红书数据
            data = self._parse_xiaohongshu_html(html_content)

            if data and data.get('success'):
                return {
                    'platform': 'xiaohongshu',
                    'title': data.get('title', '小红书内容'),
                    'images': data.get('images', []),
                    'video_url': data.get('video_url', ''),
                    'success': True
                }

            return {
                'platform': 'xiaohongshu',
                'success': False,
                'error': '无法提取内容信息'
            }

        except Exception as e:
            return {
                'platform': 'xiaohongshu',
                'success': False,
                'error': str(e)
            }

    def _parse_xiaohongshu_html(self, html: str) -> Optional[Dict]:
        """解析小红书HTML页面"""
        try:
            # 小红书数据在 window.__INITIAL_STATE__ 中
            initial_state_match = re.search(
                r'window\.__INITIAL_STATE__\s*=\s*({.+?});',
                html
            )

            if initial_state_match:
                data_str = initial_state_match.group(1)
                data = json.loads(data_str)

                try:
                    # 提取图片或视频信息
                    note = data.get('note', {})
                    note_detail = note.get('noteDetailMap', {})

                    if note_detail:
                        note_id = list(note_detail.keys())[0]
                        note_data = note_detail[note_id]
                        image_list = note_data.get('imageList', [])

                        images = []
                        for img in image_list:
                            info = img.get('infoList', [{}])[0]
                            url = info.get('url', '')
                            if url:
                                # 小红书图片URL参数处理
                                # 移除可能导致水印的参数
                                clean_url = re.sub(r'\?.*$', '', url)
                                images.append(clean_url)

                        return {
                            'success': True,
                            'title': note_data.get('title', ''),
                            'images': images
                        }

                except Exception as e:
                    pass

        except Exception as e:
            pass

        return None

    async def extract(self, url: str) -> Dict[str, any]:
        """
        智能提取社交媒体无水印内容

        Args:
            url: 社交媒体分享链接

        Returns:
            包含无水印内容URL的字典
        """
        platform = self.detect_platform(url)

        if platform == 'douyin':
            return await self.extract_douyin(url)
        elif platform == 'kuaishou':
            return await self.extract_kuaishou(url)
        elif platform == 'xiaohongshu':
            return await self.extract_xiaohongshu(url)
        else:
            return {
                'platform': platform,
                'success': False,
                'error': f'不支持的平台: {platform}'
            }
