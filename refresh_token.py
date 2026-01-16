#!/usr/bin/env python3
"""
Script to refresh the Upstox live access token using OAuth2 flow
"""

import os
import sys

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from upstox_client_wrapper import UpstoxClient

def main():
    print("Upstox Live Token Refresh")
    print("=" * 40)

    # Force live mode
    os.environ['SANDBOX'] = 'FALSE'

    # Initialize client
    client = UpstoxClient()

    # Get authorization URL
    auth_url = client.get_authorization_url()

    if auth_url:
        print("\n1. Visit this URL in your browser:")
        print(auth_url)
        print("\n2. Login to Upstox and authorize the application")
        print("3. You will be redirected to a URL like:")
        print("   http://127.0.0.1:5000/callback?code=AUTHORIZATION_CODE")
        print("\n4. Copy the 'code' parameter from the redirected URL")

        print("\nNext steps:")
        print("1. Visit the URL above in your browser")
        print("2. Login to Upstox and authorize the application")
        print("3. Copy the authorization code from the redirected URL")
        print("4. Run this command to exchange the code:")
        print("   python exchange_code.py <AUTHORIZATION_CODE>")
        print("\nOr manually update the UPSTOX_LIVE_ACCESS_TOKEN in src/.env")
    else:
        print("ERROR: Could not generate authorization URL")

if __name__ == "__main__":
    main()