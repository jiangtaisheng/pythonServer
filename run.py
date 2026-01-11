"""Application entry point."""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from app import create_app

app = create_app(os.environ.get('FLASK_ENV', 'development'))

if __name__ == '__main__':
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV', 'development') == 'development'

    print(f"Starting server on {host}:{port}")
    print(f"Debug mode: {debug}")
    print("\nAPI Endpoints:")
    print("  POST /api/register      - User registration")
    print("  POST /api/login         - Login (password/sms/wechat)")
    print("  POST /api/auto-login    - Refresh session with token")
    print("  POST /api/sms/send      - Send SMS verification code")
    print("  GET  /api/user/info     - Get user info (requires X-SID header)")

    app.run(host=host, port=port, debug=debug)
