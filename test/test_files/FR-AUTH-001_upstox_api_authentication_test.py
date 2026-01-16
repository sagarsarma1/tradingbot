#!/usr/bin/env python3
"""Authentication Test for Upstox API (FR-AUTH-001)"""

import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from config import load_config
from upstox_client_wrapper import UpstoxClient


def run_auth_test():
    """Execute the authentication and profile validation test"""
    print("FR-AUTH-001: UPSTOX API AUTHENTICATION TEST")
    print("=" * 60)

    try:
        cfg = load_config()
        token = cfg.get('access_token') or cfg.get('access_token_live')
        sandbox_mode = cfg.get('use_sandbox', True)
        print(f"Config loaded. Live data: {cfg['use_live_market_data']}, Sandbox execution: {cfg['use_sandbox_execution']}")
        print(f"Sandbox mode: {sandbox_mode}")
        print(f"Using token: {token[:30]}..." if token else "No token available")
    except Exception as e:
        print(f"Failed to load config: {e}")
        return False

    try:
        client = UpstoxClient()
        print("Client initialized. Testing connection...")

        success = client.test_connection()
        print(f"Connection test result: {'PASS' if success else 'FAIL'}")

        # User profile test
        if cfg.get('use_sandbox', True):
            print("Skipping user profile test (not available in sandbox mode)")
        else:
            # Live mode: test user profile if token available
            if cfg.get('access_token'):
                profile = client.get_user_profile()
                if profile:
                    print("User profile retrieved successfully")
                else:
                    print("User profile not available (check token validity)")
            else:
                print("Live mode: No access token available - OAuth2 flow required")
                auth_url = client.get_authorization_url()
                if auth_url:
                    print(f"OAuth2 authorization URL: {auth_url}")
                    print("Complete OAuth2 flow to obtain access token")

        print("Authentication test completed. Refresh tokens before expiry if needed.")
        return success
    except Exception as e:
        print(f"Authentication test failed: {e}")
        return False


if __name__ == "__main__":
    success = run_auth_test()
    if success:
        print("\nFR-AUTH-001 passed")
    else:
        print("\nFR-AUTH-001 encountered issues")
