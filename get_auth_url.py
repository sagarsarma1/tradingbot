#!/usr/bin/env python3
"""Get Upstox OAuth2 authorization URL for live trading"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from config import load_config
from upstox_client_wrapper import UpstoxClient

def main():
    # Force live mode
    os.environ['USE_SANDBOX'] = 'FALSE'

    try:
        cfg = load_config()
        print(f"Environment: {'Sandbox' if cfg.get('use_sandbox', True) else 'Live'}")

        client = UpstoxClient()
        auth_url = client.get_authorization_url()

        if auth_url:
            print("\n=== UPSTOX OAUTH2 AUTHORIZATION URL ===")
            print(auth_url)
            print("\n=== INSTRUCTIONS ===")
            print("1. Visit the URL above in your browser")
            print("2. Log in to your Upstox account")
            print("3. Authorize the application")
            print("4. You will be redirected to the callback URL")
            print("5. Copy the 'code' parameter from the redirect URL")
            print("6. Use the code to exchange for access token")
        else:
            print("Failed to generate authorization URL")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()