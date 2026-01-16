import os
import requests
import urllib.parse
from dotenv import load_dotenv

# Load environment variables
load_dotenv('src/.env')

ACCESS_TOKEN = os.getenv('UPSTOX_LIVE_ACCESS_TOKEN')
if not ACCESS_TOKEN:
    print("ERROR: UPSTOX_LIVE_ACCESS_TOKEN not found in src/.env")
    exit(1)

print(f"Using Access Token: {ACCESS_TOKEN[:10]}...{ACCESS_TOKEN[-10:]}")

BASE_URL = "https://api.upstox.com/v2"

def make_request(endpoint, params=None):
    url = f"{BASE_URL}/{endpoint}"
    headers = {
        'Authorization': f'Bearer {ACCESS_TOKEN}',
        'Accept': 'application/json'
    }
    
    print(f"\n--- Requesting: {endpoint} ---")
    if params:
        print(f"Params: {params}")
    
    try:
        response = requests.get(url, params=params, headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print(f"Response Body: {response.text}")
        return response
    except Exception as e:
        print(f"Error: {e}")
        return None

# 1. Test Profile (Validate Token)
print("\nSTEP 1: Testing Token Validity (User Profile)...")
make_request("user/profile")

# 2. Test Market Quote for Nifty 50
print("\nSTEP 2: Testing Nifty 50 Quote...")
make_request("market/quote/ltp", {'instrument_key': 'NSE_INDEX|Nifty 50'})

# 3. Test Market Quote for Reliance (Equity)
print("\nSTEP 3: Testing Reliance Equity Quote (NSE_EQ|INE002A01018)...")
make_request("market/quote/ltp", {'instrument_key': 'NSE_EQ|INE002A01018'})

# 4. Search for Nifty 50
print("\nSTEP 4: Searching for 'Nifty 50'...")
make_request("market/search/instruments", {'search_string': 'Nifty 50'})

# 5. Test Sandbox (to verify script logic)
print("\nSTEP 5: Testing Sandbox Connection...")
SANDBOX_TOKEN = os.getenv('UPSTOX_SANDBOX_TOKEN')
if SANDBOX_TOKEN:
    BASE_URL = "https://api-sandbox.upstox.com/v2"
    ACCESS_TOKEN = SANDBOX_TOKEN # Temporarily switch to sandbox token
    print(f"Switched to Sandbox Token: {ACCESS_TOKEN[:10]}...")
    
    # Sandbox often has different endpoints or limited data, but let's try profile
    make_request("user/profile")
    
    # And try a quote (Sandbox might not have live quotes, but let's see)
    make_request("market/quote/ltp", {'instrument_key': 'NSE_INDEX|Nifty 50'})
else:
    print("No Sandbox Token found.")
