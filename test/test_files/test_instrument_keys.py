#!/usr/bin/env python3
"""
Test script to try different instrument key formats for NIFTY 50
and fetch real-time price using live Upstox API
"""

import os
import sys

# Set environment to use live mode (even though token is expired, to test API format)
os.environ['SANDBOX'] = 'FALSE'

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from upstox_client_wrapper import UpstoxClient

def test_instrument_keys():
    """Test different instrument key formats for NIFTY 50"""

    # Initialize client
    client = UpstoxClient()

    # List of instrument keys to test
    instrument_keys = [
        'NSE_INDEX|Nifty 50',  # Current format
        'NSE_INDEX|NIFTY50',   # All caps
        'NSE_INDEX|NIFTY_50',  # Underscore
        'NSE_INDEX|Nifty50'    # No space
    ]

    print("Testing NIFTY 50 instrument key formats...")
    print("=" * 50)

    for key in instrument_keys:
        print(f"\nTesting: {key}")
        try:
            # Fetch market quote using the instrument key
            quote_response = client.get_market_quote(key)
            print(f"Raw response: {quote_response}")

            if quote_response and quote_response.get('status_code') == 200:
                data = quote_response.get('json', {}).get('data', {})
                instrument_data = data.get(key)
                if instrument_data:
                    price = (instrument_data.get('last_price') or
                            instrument_data.get('ltp') or
                            instrument_data.get('close') or
                            instrument_data.get('open'))
                    if price:
                        print(f"SUCCESS: Price = {price}")
                    else:
                        print("FAILED: No price field found in instrument data")
                        print(f"Instrument data: {instrument_data}")
                else:
                    print("FAILED: Instrument key not found in response data")
                    print(f"Available keys: {list(data.keys()) if data else 'None'}")
            else:
                print("FAILED: API request failed")
                if quote_response:
                    print(f"Status: {quote_response.get('status_code')}, Error: {quote_response.get('error')}")
                    if quote_response.get('response'):
                        print(f"Response body: {quote_response['response'][:500]}")
                else:
                    print("No response object returned")

        except Exception as e:
            print(f"ERROR: {e}")

    print("\n" + "=" * 50)
    print("Test completed.")

if __name__ == "__main__":
    test_instrument_keys()