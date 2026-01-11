"""WeChat login service (Mock implementation)."""
from typing import Tuple, Optional
import requests
from flask import current_app


class WeChatService:
    """Service for WeChat OAuth operations.

    This is a mock implementation. Configure WECHAT_APP_ID and
    WECHAT_APP_SECRET in production for real OAuth flow.
    """

    # Mock user database for testing
    _mock_users = {
        'mock_code_123': {
            'openid': 'mock_openid_abc123',
            'nickname': 'MockUser',
            'headimgurl': 'https://example.com/avatar.jpg'
        }
    }

    @classmethod
    def get_user_info(cls, code: str) -> Tuple[bool, str, Optional[dict]]:
        """Exchange code for user info.

        Args:
            code: WeChat authorization code

        Returns:
            Tuple of (success, message, user_info)
            user_info contains: openid, nickname, headimgurl (if available)
        """
        mock_mode = current_app.config.get('WECHAT_MOCK_MODE', True)

        if mock_mode:
            return cls._mock_get_user_info(code)
        else:
            return cls._real_get_user_info(code)

    @classmethod
    def _mock_get_user_info(cls, code: str) -> Tuple[bool, str, Optional[dict]]:
        """Mock implementation for testing.

        Any code starting with 'mock_' will succeed.
        """
        if code.startswith('mock_'):
            # Return mock user for any mock code
            if code in cls._mock_users:
                return True, 'Success', cls._mock_users[code]
            else:
                # Generate mock user for unknown mock codes
                return True, 'Success', {
                    'openid': f'mock_openid_{code[5:]}',
                    'nickname': f'User_{code[5:8]}',
                    'headimgurl': ''
                }
        else:
            return False, 'Invalid WeChat code (use mock_xxx for testing)', None

    @classmethod
    def _real_get_user_info(cls, code: str) -> Tuple[bool, str, Optional[dict]]:
        """Real WeChat OAuth implementation.

        Flow:
        1. Exchange code for access_token and openid
        2. Use access_token to get user info
        """
        app_id = current_app.config.get('WECHAT_APP_ID')
        app_secret = current_app.config.get('WECHAT_APP_SECRET')

        if not app_id or not app_secret:
            return False, 'WeChat not configured', None

        try:
            # Step 1: Get access_token
            token_url = (
                f'https://api.weixin.qq.com/sns/oauth2/access_token'
                f'?appid={app_id}'
                f'&secret={app_secret}'
                f'&code={code}'
                f'&grant_type=authorization_code'
            )

            resp = requests.get(token_url, timeout=10)
            token_data = resp.json()

            if 'errcode' in token_data:
                return False, f'WeChat error: {token_data.get("errmsg", "Unknown")}', None

            access_token = token_data['access_token']
            openid = token_data['openid']

            # Step 2: Get user info (optional, depends on scope)
            user_info = {'openid': openid}

            if 'scope' in token_data and 'snsapi_userinfo' in token_data['scope']:
                info_url = (
                    f'https://api.weixin.qq.com/sns/userinfo'
                    f'?access_token={access_token}'
                    f'&openid={openid}'
                    f'&lang=zh_CN'
                )

                info_resp = requests.get(info_url, timeout=10)
                info_data = info_resp.json()

                if 'errcode' not in info_data:
                    user_info['nickname'] = info_data.get('nickname', '')
                    user_info['headimgurl'] = info_data.get('headimgurl', '')

            return True, 'Success', user_info

        except requests.RequestException as e:
            return False, f'Network error: {str(e)}', None
        except (KeyError, ValueError) as e:
            return False, f'Parse error: {str(e)}', None
