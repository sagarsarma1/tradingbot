"""
Test order placement script for Upstox trading
Fetches LTP for Reliance and places a market buy order
"""

import sys
import os
import json
import time
import urllib.parse

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from upstox_client_wrapper import UpstoxClient


def fetch_ltp(client, instrument_key):
    """Fetch Last Traded Price for an instrument"""
    try:
        print(f"Fetching LTP for {instrument_key}...")
        
        # Use market quote endpoint to get LTP
        url = f"{client.config['host']}/market-quote/ltp"
        params = {'instrument_key': instrument_key}
        full_url = f"{url}?{urllib.parse.urlencode(params)}"
        
        response = client._make_request(full_url)
        
        if response.get('status_code') == 200:
            data = response.get('json')
            if data and 'data' in data:
                ltp_data = data['data']
                if 'ltp' in ltp_data:
                    ltp = ltp_data['ltp']
                    print(f"SUCCESS: LTP fetched - ₹{ltp}")
                    return ltp
                else:
                    print(f"INFO: LTP data structure: {ltp_data}")
                    # Try alternative structure
                    if 'last_price' in ltp_data:
                        ltp = ltp_data['last_price']
                        print(f"SUCCESS: LTP fetched (alt format) - ₹{ltp}")
                        return ltp
            else:
                print(f"INFO: Response structure: {data}")
        else:
            print(f"FAILED: Could not fetch LTP - Status: {response.get('status_code')}")
            if response.get('response'):
                print(f"Response: {response['response'][:200]}...")
        
        return None
        
    except Exception as e:
        print(f"ERROR fetching LTP: {e}")
        return None


def place_market_order(client, symbol, quantity=1):
    """Place a market buy order"""
    try:
        print(f"Placing market buy order for {quantity} share(s) of {symbol}...")
        
        # Define order data according to Upstox API v2 format
        order_data = {
            "symbol": symbol,
            "quantity": quantity,
            "transaction_type": "BUY",
            "order_type": "MARKET",
            "product": "DELIVERY",  # or "INTRADAY" for intraday trading
            "validity": "DAY"
        }
        
        print(f"Order data: {json.dumps(order_data, indent=2)}")
        
        # Place the order
        result = client.place_order(order_data)
        
        if result:
            print("SUCCESS: Order placed successfully!")
            
            # Extract order details
            if 'data' in result:
                order_info = result['data']
                order_id = order_info.get('order_id', 'Unknown')
                status = order_info.get('status', 'Unknown')
                
                print(f"ORDER ID: {order_id}")
                print(f"ORDER STATUS: {status}")
                
                return order_id, status
            else:
                print(f"Order response: {result}")
                return None, None
        else:
            print("FAILED: Order placement failed")
            return None, None
            
    except Exception as e:
        print(f"ERROR placing order: {e}")
        return None, None


def get_order_status(client, order_id):
    """Get the status of a specific order"""
    try:
        print(f"Checking status for order {order_id}...")
        
        url = f"{client.config['host']}/orders/{order_id}"
        response = client._make_request(url)
        
        if response.get('status_code') == 200:
            data = response.get('json')
            if data and 'data' in data:
                order_info = data['data']
                status = order_info.get('status', 'Unknown')
                print(f"ORDER STATUS: {status}")
                return status
            else:
                print(f"Order info: {data}")
                return None
        else:
            print(f"Could not fetch order status - Status: {response.get('status_code')}")
            return None
            
    except Exception as e:
        print(f"ERROR fetching order status: {e}")
        return None


def main():
    """Main function to execute the test order flow"""
    print("UPSTOX TEST ORDER PLACEMENT")
    print("="*50)
    
    try:
        # Initialize client
        client = UpstoxClient()
        
        # Check if we're in sandbox mode
        if not client.config['sandbox']:
            print("WARNING: Not in sandbox mode. This will place real orders!")
            response = input("Continue? (yes/no): ")
            if response.lower() != 'yes':
                print("Order placement cancelled.")
                return
        
        # Define the instrument
        instrument_key = "NSE_EQ|INE002A01018"  # Reliance Industries
        symbol = "RELIANCE"
        
        print(f"\nStep 1: Fetching LTP for {symbol} ({instrument_key})")
        ltp = fetch_ltp(client, instrument_key)
        
        if ltp:
            print(f"Current LTP: ₹{ltp}")
        else:
            print("WARNING: Could not fetch LTP, proceeding with order placement anyway...")
        
        print(f"\nStep 2: Placing Market Buy Order")
        order_id, status = place_market_order(client, symbol, quantity=1)
        
        if order_id and status:
            print(f"\nStep 3: Order placed successfully!")
            print(f"Order ID: {order_id}")
            print(f"Initial Status: {status}")
            
            # Wait a moment and check status again
            print(f"\nStep 4: Checking order status after 5 seconds...")
            time.sleep(5)
            
            final_status = get_order_status(client, order_id)
            if final_status:
                print(f"Final Status: {final_status}")
            
            print(f"\nSUCCESS: Test order process completed!")
            print(f"Order ID: {order_id}")
            print(f"Final Status: {final_status or status}")
            
        else:
            print(f"\nFAILED: Could not place order")
            print("Please check your configuration and try again.")
        
    except Exception as e:
        print(f"ERROR in main execution: {e}")


if __name__ == "__main__":
    main()