#!/usr/bin/env python3
"""
Exchange authorization code for Upstox access token
"""

import os
import sys

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from upstox_client_wrapper import UpstoxClient

def exchange_code(auth_code):
    # Force live mode
    os.environ['SANDBOX'] = 'FALSE'

    # Initialize client
    client = UpstoxClient()

    print(f"Exchanging authorization code: {auth_code}")

    token_response = client.exchange_code_for_token(auth_code)

    if token_response and 'access_token' in token_response:
        new_token = token_response['access_token']
        print("SUCCESS: New access token obtained!")
        print(f"Token: {new_token}")

        # Update .env file
        env_file = os.path.join(os.path.dirname(__file__), 'src', '.env')
        with open(env_file, 'r') as f:
            content = f.read()

        # Find and replace the old token
        import re
        old_token_pattern = r'UPSTOX_LIVE_ACCESS_TOKEN=.*'
        new_line = f'UPSTOX_LIVE_ACCESS_TOKEN={new_token}'

        if re.search(old_token_pattern, content):
            content = re.sub(old_token_pattern, new_line, content)
            with open(env_file, 'w') as f:
                f.write(content)
            print("SUCCESS: .env file updated with new token!")
        else:
            print("WARNING: Could not find UPSTOX_LIVE_ACCESS_TOKEN in .env file")
            print("Please manually add this line to src/.env:")
            print(new_line)

        return True
    else:
        print("FAILED: Could not exchange code for token")
        print(f"Response: {token_response}")
        return False

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python exchange_code.py <AUTHORIZATION_CODE>")
        sys.exit(1)

    auth_code = sys.argv[1]
    success = exchange_code(auth_code)
    sys.exit(0 if success else 1)