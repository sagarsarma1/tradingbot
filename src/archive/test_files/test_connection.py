"""
Test script to verify Upstox sandbox connection
"""

import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from config import load_config
import urllib.request
import json


def test_sandbox_connection():
    """Test connection to Upstox sandbox API"""
    try:
        print("=== Testing Upstox Sandbox Connection ===")
        
        # Load configuration
        config = load_config()
        
        # Check if we're in sandbox mode
        if not config['sandbox']:
            print("ERROR: Not in sandbox mode. Set USE_SANDBOX=TRUE in .env")
            return False
        
        # Test API endpoint with authorization (charges endpoint is commonly available)
        api_url = f"{config['host']}/charges"
        print(f"Testing API endpoint: {api_url}")
        
        # Create request with headers
        req = urllib.request.Request(api_url)
        req.add_header('Authorization', f"Bearer {config['access_token']}")
        req.add_header('Content-Type', 'application/json')
        req.add_header('Accept', 'application/json')
        req.add_header('X-API-Version', '2.0')
        
        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                response_data = response.read().decode('utf-8')
                print(f"SUCCESS: API authorization test passed")
                print(f"   Response status: {response.getcode()}")
                print(f"   Response headers: {dict(response.headers)}")
                
                # Try to parse JSON response
                try:
                    json_data = json.loads(response_data)
                    print(f"   Response format: Valid JSON")
                    if 'data' in json_data:
                        print(f"   Data available: YES")
                        print(f"   Sample data keys: {list(json_data['data'].keys()) if isinstance(json_data['data'], dict) else 'List/Other'}")
                    else:
                        print(f"   Data available: Response structure: {json_data}")
                except json.JSONDecodeError:
                    print(f"   Response format: Non-JSON (length: {len(response_data)})")
                    print(f"   Response preview: {response_data[:200]}...")
                
                return True
                
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            print(f"FAILED: API authorization test")
            print(f"   HTTP Error: {e.code} - {e.reason}")
            print(f"   Error details: {error_body}")
            
            # Check for specific error types
            if e.code == 401:
                print("   DIAGNOSIS: Authentication failed - check your token")
                return False
            elif e.code == 403:
                print("   DIAGNOSIS: Access forbidden - endpoint may require different permissions")
                return False
            elif e.code == 404:
                print("   DIAGNOSIS: Endpoint not found - check API version/URL")
                return False
            else:
                print(f"   DIAGNOSIS: Other HTTP error - may need investigation")
                return False
                
        except urllib.error.URLError as e:
            print(f"FAILED: Network error - {e}")
            print("   DIAGNOSIS: Check internet connection and API availability")
            return False
            
        except Exception as e:
            print(f"FAILED: Unexpected error - {e}")
            return False
            
    except Exception as e:
        print(f"FAILED: Configuration loading failed - {e}")
        return False


def test_live_configuration():
    """Test live configuration (without making actual API calls)"""
    try:
        print("\n=== Testing Upstox Live Configuration ===")
        
        # Temporarily switch to live mode for testing
        original_sandbox = os.getenv('USE_SANDBOX')
        os.environ['USE_SANDBOX'] = 'FALSE'
        
        try:
            config = load_config()
            print(f"SUCCESS: Live configuration loaded successfully")
            print(f"   API Key: {config['api_key'][:8]}...")
            print(f"   Base URL: {config['host']}")
            print(f"   Sandbox mode: {config['sandbox']}")
            print(f"   Headers configured: {len(config['headers'])} headers set")
            
            # Verify all required fields are present
            required_fields = ['api_key', 'api_secret', 'redirect_uri', 'totp_seed']
            missing_fields = [field for field in required_fields if not config.get(field)]
            
            if missing_fields:
                print(f"   WARNING: Missing fields: {missing_fields}")
                return False
            else:
                print(f"   All required fields present: YES")
            
            return True
            
        finally:
            # Restore original setting
            if original_sandbox:
                os.environ['USE_SANDBOX'] = original_sandbox
            else:
                os.environ['USE_SANDBOX'] = 'TRUE'
                
    except Exception as e:
        print(f"FAILED: Live configuration test - {e}")
        return False


def test_environment_variables():
    """Test environment variable loading"""
    try:
        print("\n=== Testing Environment Variables ===")
        
        # Test sandbox variables
        sandbox_token = os.getenv('UPSTOX_SANDBOX_TOKEN')
        if sandbox_token:
            print(f"SUCCESS: UPSTOX_SANDBOX_TOKEN found (length: {len(sandbox_token)})")
            print(f"   Token preview: {sandbox_token[:20]}...")
        else:
            print("FAILED: UPSTOX_SANDBOX_TOKEN not found")
            return False
        
        # Test live variables
        api_key = os.getenv('UPSTOX_API_KEY')
        api_secret = os.getenv('UPSTOX_API_SECRET')
        redirect_uri = os.getenv('UPSTOX_REDIRECT_URI')
        totp_seed = os.getenv('UPSTOX_TOTP_SEED')
        
        live_vars = {
            'UPSTOX_API_KEY': api_key,
            'UPSTOX_API_SECRET': api_secret,
            'UPSTOX_REDIRECT_URI': redirect_uri,
            'UPSTOX_TOTP_SEED': totp_seed
        }
        
        for var_name, var_value in live_vars.items():
            if var_value:
                print(f"SUCCESS: {var_name} found")
            else:
                print(f"WARNING: {var_name} not found")
        
        return True
        
    except Exception as e:
        print(f"FAILED: Environment variable test - {e}")
        return False


if __name__ == "__main__":
    print("Upstox API Connection Test")
    print("=" * 50)
    
    # Test environment variables first
    env_success = test_environment_variables()
    
    # Test sandbox connection
    sandbox_success = test_sandbox_connection()
    
    # Test live configuration (without actual API call)
    live_success = test_live_configuration()
    
    print("\n=== Summary ===")
    print(f"Environment variables: {'SUCCESS' if env_success else 'FAILED'}")
    print(f"Sandbox connection: {'SUCCESS' if sandbox_success else 'FAILED'}")
    print(f"Live configuration: {'SUCCESS' if live_success else 'FAILED'}")
    
    if sandbox_success:
        print("\nRESULT: Your config.py is working correctly with Upstox Sandbox!")
        print("You can now use this configuration for trading bot development.")
    elif env_success:
        print("\nRESULT: Configuration is properly set up but API test failed.")
        print("This might be due to network issues or API endpoint changes.")
    else:
        print("\nRESULT: Please check your configuration and credentials.")
        print("Make sure your .env file has the correct values.")