import requests
import json

# --- 1. CONFIGURATION ---
# Use the credentials you provided earlier
API_KEY = "ab9c6ec1-853c-4553-8607-1be9053facc6"
API_SECRET = "bzbn84t8fc"
REDIRECT_URI = "http://127.0.0.1:5000/callback"
AUTH_CODE = "sABUDR"  # The code you just generated

# --- 2. TOKEN EXCHANGE ---
url = 'https://api.upstox.com/v2/login/authorization/token'

headers = {
    'accept': 'application/json',
    'Content-Type': 'application/x-www-form-urlencoded',
}

data = {
    'code': AUTH_CODE,
    'client_id': API_KEY,
    'client_secret': API_SECRET,
    'redirect_uri': REDIRECT_URI,
    'grant_type': 'authorization_code',
}

print(f"Attempting to get Access Token with code: {AUTH_CODE}...")

try:
    response = requests.post(url, headers=headers, data=data)
    
    if response.status_code == 200:
        json_response = response.json()
        access_token = json_response.get('access_token')
        print("\n✅ SUCCESS!")
        print(f"Your Access Token: {access_token}")
        print("-" * 50)
        print("💡 NOTE: This token is valid until 3:30 AM tomorrow.")
        print("Save this token to your .env file as: UPSTOX_ACCESS_TOKEN")
    else:
        print(f"\n❌ FAILED (Status Code: {response.status_code})")
        print(f"Error Details: {response.text}")
        print("\nTIP: Authorization codes are single-use. If this failed, generate a new code in the browser.")

except Exception as e:
    print(f"An error occurred: {e}")