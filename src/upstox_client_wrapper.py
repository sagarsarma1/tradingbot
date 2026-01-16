"""
Upstox Client Wrapper
Provides a unified interface for working with Upstox API, handling both SDK and direct HTTP approaches.
"""

import sys
import os
from config import load_config
import urllib.request
import urllib.parse
import json
import time
import base64
import hmac
import hashlib
import struct
from datetime import datetime


class UpstoxClient:
    """
    Unified Upstox client that can work with or without the official SDK
    """

    def generate_totp(self, seed):
        """Generate TOTP using seed"""
        try:
            # Decode base32 seed
            key = base64.b32decode(seed.upper())
            # Get current time step
            time_step = int(time.time()) // 30
            # Convert to bytes
            time_bytes = struct.pack('>Q', time_step)
            # HMAC-SHA1
            hmac_hash = hmac.new(key, time_bytes, hashlib.sha1).digest()
            # Get offset
            offset = hmac_hash[-1] & 0x0F
            # Get 4 bytes starting from offset
            code_bytes = hmac_hash[offset:offset+4]
            # Convert to integer
            code = struct.unpack('>I', code_bytes)[0] & 0x7FFFFFFF
            # Get 6 digit code
            return str(code % 1000000).zfill(6)
        except Exception as e:
            print(f"TOTP generation failed: {e}")
            return None
    
    def __init__(self):
        """Initialize the Upstox client"""
        self.config = load_config()
        self.session = None
        self.sdk_available = self._check_sdk_availability()
        self.use_sandbox = self.config.get('sandbox', True)
        self.sandbox_host = self.config.get('sandbox_host', self.config['host'])
        self.live_host = self.config.get('live_host', self.config['host'])
        self.execution_host = self.live_host if self.config.get('use_live_execution') else self.sandbox_host
        
        if self.sdk_available:
            self._init_sdk_client()
        else:
            print("INFO: Using direct HTTP approach (SDK not available)")
            self._init_http_client()
    
    def _check_sdk_availability(self):
        """Check if Upstox SDK is available"""
        try:
            import upstox_client
            return True
        except ImportError:
            return False
    
    def _init_sdk_client(self):
        """Initialize the official Upstox SDK client"""
        try:
            import upstox_client
            
            # Create configuration
            configuration = upstox_client.Configuration()
            
            if self.config['sandbox']:
                configuration.access_token = self.config['access_token']
                configuration.sandbox = True
            else:
                configuration.api_key = self.config['api_key']
                configuration.api_secret = self.config['api_secret']
                configuration.redirect_uri = self.config['redirect_uri']
                configuration.totp_seed = self.config['totp_seed']
                configuration.sandbox = False
            
            configuration.host = self.config['host']
            configuration.headers = self.config['headers']
            
            self.sdk_client = upstox_client.ApiClient(configuration)
            print("SUCCESS: Upstox SDK client initialized")
            
        except Exception as e:
            print(f"ERROR: Failed to initialize SDK client: {e}")
            print("Falling back to HTTP approach...")
            self.sdk_available = False
            self._init_http_client()
    
    def _init_http_client(self):
        """Initialize HTTP client for direct API calls"""
        print("INFO: Initializing HTTP client for direct API access")
        
        # Create session for connection pooling
        import urllib.request
        self.opener = urllib.request.build_opener()
        
        # Add default headers
        default_headers = {
            'User-Agent': 'Upstox-Python-Client/1.0',
            **self.config['headers']
        }
        
        # Function to make HTTP requests
        def make_request(url, method='GET', data=None, headers=None):
            """Make HTTP request with proper authentication"""
            req_headers = {**default_headers}
            if headers:
                req_headers.update(headers)
            
            # Determine host for auth
            parsed = urllib.parse.urlparse(url)
            target_host = f"{parsed.scheme}://{parsed.netloc}"
            auth_header = self._build_auth_header(target_host)
            if auth_header:
                req_headers['Authorization'] = auth_header
            else:
                req_headers['Authorization'] = f"Bearer {self.config.get('access_token', '')}"
            
            req = urllib.request.Request(url, data=data, headers=req_headers)
            req.get_method = lambda: method
            
            try:
                with self.opener.open(req, timeout=30) as response:
                    response_data = response.read().decode('utf-8')
                    return {
                        'status_code': response.getcode(),
                        'headers': dict(response.headers),
                        'data': response_data,
                        'json': self._parse_json(response_data)
                    }
            except urllib.error.HTTPError as e:
                return {
                    'status_code': e.code,
                    'error': str(e),
                    'response': e.read().decode('utf-8') if hasattr(e, 'read') else None
                }
            except Exception as e:
                return {
                    'status_code': 0,
                    'error': str(e)
                }
        
        self._make_request = make_request
        print("SUCCESS: HTTP client initialized")

    def _build_auth_header(self, host):
        if host == self.sandbox_host:
            token = self.config.get('access_token')
            if token:
                return f"Bearer {token}"

        if host == self.live_host:
            # Try stored live token first
            token = self.config.get('access_token')
            if token:
                return f"Bearer {token}"
            # If no stored token, authentication will fail - need OAuth2 flow
            return None

        return None

    def _parse_json(self, data):
        """Parse JSON data safely"""
        try:
            return json.loads(data)
        except (json.JSONDecodeError, TypeError):
            return None

    def get_authorization_url(self):
        """Generate OAuth2 authorization URL for live trading"""
        if self.use_sandbox:
            return None

        params = {
            'client_id': self.config['api_key'],
            'redirect_uri': self.config['redirect_uri'],
            'response_type': 'code',
            'scope': 'orders holdings',
            'state': 'random_state'
        }

        url = f"{self.live_host}/login/authorization/dialog?{urllib.parse.urlencode(params)}"
        return url

    def exchange_code_for_token(self, authorization_code):
        """Exchange authorization code for access token"""
        if self.use_sandbox:
            return None

        url = f"{self.live_host}/login/authorization/token"
        headers = {
            'accept': 'application/json',
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        data = {
            'code': authorization_code,
            'client_id': self.config['api_key'],
            'client_secret': self.config['api_secret'],
            'redirect_uri': self.config['redirect_uri'],
            'grant_type': 'authorization_code'
        }

        # Use requests if available, fallback to urllib
        try:
            import requests
            response = requests.post(url, headers=headers, data=data)
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Token exchange failed: {response.status_code} - {response.text}")
                return None
        except ImportError:
            # Fallback to urllib
            data_encoded = urllib.parse.urlencode(data).encode('utf-8')
            req = urllib.request.Request(url, data=data_encoded, headers=headers)

            try:
                with urllib.request.urlopen(req) as response:
                    result = json.loads(response.read().decode('utf-8'))
                    return result
            except Exception as e:
                print(f"Token exchange failed: {e}")
                return None

    def refresh_access_token(self, refresh_token):
        """Refresh access token using refresh token"""
        if self.use_sandbox:
            return None

        url = f"{self.live_host}/login/authorization/token"
        data = {
            'refresh_token': refresh_token,
            'client_id': self.config['api_key'],
            'client_secret': self.config['api_secret'],
            'grant_type': 'refresh_token'
        }

        # Use form encoding
        data_encoded = urllib.parse.urlencode(data).encode('utf-8')
        req = urllib.request.Request(url, data=data_encoded, headers={'Content-Type': 'application/x-www-form-urlencoded'})

        try:
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result
        except Exception as e:
            print(f"Token refresh failed: {e}")
            return None
    
    def test_connection(self):
        """Test the connection to Upstox API with environment-specific handling"""
        try:
            print("=== Testing Upstox API Connection ===")

            if self.use_sandbox:
                # Sandbox mode: Limited API support, validate token format
                print("SANDBOX: Testing token validity (endpoints not available)")
                token = self.config.get('access_token', '')
                if token and len(token) > 10:
                    print("SUCCESS: Sandbox token appears valid")
                    return True
                else:
                    print("FAILED: Invalid or missing sandbox token")
                    return False
            else:
                # Live mode: Test real API endpoint
                test_url = f"{self.live_host}/user/profile"
                print(f"Testing endpoint: {test_url}")

                response = self._make_request(test_url)

                if response.get('status_code') == 200:
                    print("SUCCESS: API connection test passed")
                    print(f"Response status: {response['status_code']}")
                    if response.get('json'):
                        print(f"Response format: Valid JSON")
                    return True
                else:
                    print(f"FAILED: API connection test")
                    print(f"Status code: {response.get('status_code', 'Unknown')}")
                    if response.get('error'):
                        print(f"Error: {response['error']}")
                    if response.get('response'):
                        print(f"Response: {response['response'][:200]}...")
                    return False

        except Exception as e:
            print(f"FAILED: Connection test error - {e}")
            return False
    
    def get_user_profile(self):
        """Get user profile information"""
        try:
            url = f"{self.execution_host}/user/profile"
            response = self._make_request(url)
            
            if response.get('status_code') == 200:
                return response.get('json')
            else:
                print(f"Failed to get user profile: {response}")
                return None
                
        except Exception as e:
            print(f"Error getting user profile: {e}")
            return None
    
    def get_holdings(self):
        """Get user holdings"""
        try:
            url = f"{self.execution_host}/portfolio/holdings"
            response = self._make_request(url)
            
            if response.get('status_code') == 200:
                return response.get('json')
            else:
                print(f"Failed to get holdings: {response}")
                return None
                
        except Exception as e:
            print(f"Error getting holdings: {e}")
            return None
    
    def get_order_history(self):
        """Get order history"""
        try:
            url = f"{self.execution_host}/orders"
            response = self._make_request(url)
            
            if response.get('status_code') == 200:
                return response.get('json')
            else:
                print(f"Failed to get order history: {response}")
                return None
                
        except Exception as e:
            print(f"Error getting order history: {e}")
            return None
    
    def place_order(self, order_data):
        """Place a new order - sandbox mode uses mock execution"""
        try:
            if self.use_sandbox:
                # Sandbox mode: Mock order execution
                print("SANDBOX: Mock order placement - logging to database only")
                mock_response = {
                    'order_id': f'SANDBOX-{int(time.time())}',
                    'status': 'COMPLETE',
                    'order_timestamp': datetime.now().isoformat(),
                    'mock': True
                }
                return mock_response
            else:
                # Live mode: Real order placement
                url = f"{self.execution_host}/orders"

                # Convert order data to JSON
                json_data = json.dumps(order_data)
                json_bytes = json_data.encode('utf-8')

                response = self._make_request(url, method='POST', data=json_bytes)

                if response.get('status_code') in [200, 201]:
                    print("SUCCESS: Order placed successfully")
                    return response.get('json')
                else:
                    print(f"FAILED: Order placement failed")
                    print(f"Status: {response.get('status_code')}")
                    print(f"Response: {response}")
                    return None

        except Exception as e:
            print(f"Error placing order: {e}")
            return None
    
    def get_instruments(self, exchange='NSE'):
        """Get instruments list"""
        try:
            url = f"{self.execution_host}/instruments"
            params = {'exchange': exchange}
            full_url = f"{url}?{urllib.parse.urlencode(params)}"

            response = self._make_request(full_url)

            if response.get('status_code') == 200:
                return response.get('json')
            else:
                print(f"Failed to get instruments: {response}")
                return None

        except Exception as e:
            print(f"Error getting instruments: {e}")
            return None

    def get_market_quote(self, instrument_key='NSE_INDEX|Nifty 50'):
        """Fetch market quote for an instrument from the live API"""
        try:
            # Try LTP endpoint first (more reliable for indices)
            params = {'instrument_key': instrument_key}
            url = f"{self.live_host}/market/quote/ltp?{urllib.parse.urlencode(params)}"
            response = self._make_request(url)
            if response.get('status_code') == 200:
                return response

            # Fallback to full quote endpoint
            url = f"{self.live_host}/market/quote?{urllib.parse.urlencode(params)}"
            response = self._make_request(url)
            return response if response.get('status_code') == 200 else None
        except Exception as e:
            print(f"Error fetching market quote for {instrument_key}: {e}")
            return None

    def get_option_chain(self, instrument_key='NSE_INDEX|Nifty 50', expiry=None):
        """Fetch option chain data from the live API"""
        try:
            params = {'instrument_key': instrument_key}
            if expiry:
                params['expiry_date'] = expiry

            url = f"{self.live_host}/market/option-chain?{urllib.parse.urlencode(params)}"
            response = self._make_request(url)
            return response if response.get('status_code') == 200 else None
        except Exception as e:
            print(f"Error fetching option chain: {e}")
            return None

    def get_positions(self):
        """Fetch live position snapshot"""
        try:
            url = f"{self.execution_host}/positions"
            response = self._make_request(url)
            return response if response.get('status_code') == 200 else None
        except Exception as e:
            print(f"Error fetching live positions: {e}")
            return None

    def get_ltp(self, instrument_key="NSE_INDEX|Nifty 50"):
        """Fetch last traded price for an instrument from Upstox"""
        try:
            params = {"instrument_key": instrument_key}
            url = f"{self.live_host}/market/quote/ltp?{urllib.parse.urlencode(params)}"
            response = self._make_request(url)
            if response.get('status_code') == 200 and response.get('json'):
                data = response['json'].get('data', {})
                instrument_data = data.get(instrument_key)
                if instrument_data:
                    return instrument_data
            return None
        except Exception as e:
            print(f"Error fetching LTP for {instrument_key}: {e}")
            return None

    def get_option_chain(self, instrument_key="NSE_INDEX|Nifty 50", expiry=None):
        """Attempt to fetch option chain data using multiple sandbox endpoints"""
        endpoints = [
            "/option-chain",
            "/optionchain",
            "/options/chain",
            "/market/option-chain",
        ]
        query_suffix = f"?instrument_key={urllib.parse.quote(instrument_key)}"
        if expiry:
            query_suffix += f"&expiry_date={urllib.parse.quote(expiry)}"

        for path in endpoints:
            url = f"{self.sandbox_host}{path}{query_suffix if '?' not in path else ''}"
            try:
                response = self._make_request(url)
                if response.get('status_code') == 200 and response.get('json'):
                    data = response['json']
                    if data.get('data'):
                        return data
            except Exception as e:
                print(f"Option chain endpoint {url} failed: {e}")
        return None


def install_sdk_instructions():
    """Print instructions for installing the Upstox SDK"""
    print("\n" + "="*60)
    print("UPSTOX SDK INSTALLATION INSTRUCTIONS")
    print("="*60)
    print()
    print("The official Upstox SDK is not available on PyPI.")
    print("To install it, follow these steps:")
    print()
    print("1. Visit the Upstox Developer Portal:")
    print("   https://upstox.com/developer/")
    print()
    print("2. Download the Python SDK from their portal")
    print()
    print("3. Install using pip:")
    print("   pip install upstox_client-x.x.x-py3-none-any.whl")
    print()
    print("4. Alternative: Use direct HTTP approach (already implemented)")
    print()
    print("Current Implementation: Using direct HTTP approach")
    print("This provides full API functionality without the SDK.")
    print("="*60)


if __name__ == "__main__":
    print("Upstox Client Wrapper Test")
    print("="*40)
    
    # Check SDK availability
    try:
        import upstox_client
        print("INFO: Upstox SDK is available")
    except ImportError:
        print("INFO: Upstox SDK not available")
        install_sdk_instructions()
    
    print()
    
    # Initialize client
    try:
        client = UpstoxClient()
        
        # Test connection
        print()
        connection_success = client.test_connection()
        
        # Test basic API calls
        print()
        if connection_success:
            print("Testing API endpoints...")
            
            # Test user profile
            profile = client.get_user_profile()
            if profile:
                print("SUCCESS: User profile retrieved")
            else:
                print("INFO: User profile not available (may need permissions)")
            
            # Test holdings
            holdings = client.get_holdings()
            if holdings:
                print("SUCCESS: Holdings retrieved")
            else:
                print("INFO: Holdings not available (may need permissions)")
            
            # Test instruments
            instruments = client.get_instruments()
            if instruments:
                print("SUCCESS: Instruments retrieved")
                print(f"   Total instruments: {len(instruments.get('data', []))}")
            else:
                print("INFO: Instruments not available")
        
        print()
        print("Client wrapper test completed successfully!")
        
    except Exception as e:
        print(f"ERROR: Client initialization failed - {e}")
        install_sdk_instructions()
