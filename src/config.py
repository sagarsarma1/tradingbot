"""
Upstox API Configuration
Loads environment variables and configures the Upstox client for Sandbox or Live trading.
Updated for API v2 standards with proper base paths and headers.
"""

import os
from dotenv import load_dotenv


def load_config():
    """
    Load environment variables from .env file and configure Upstox client.
    
    Returns:
        dict: Configuration dictionary with all necessary parameters
    """
    # Load environment variables from .env file
    load_dotenv()

    # Get sandbox setting - complete environment isolation
    use_sandbox = os.getenv('SANDBOX', os.getenv('USE_SANDBOX', 'TRUE')).upper() == 'TRUE'
    monitor_interval_seconds = int(os.getenv('MONITOR_INTERVAL_SECONDS', '30'))
    sandbox_host = 'https://api-sandbox.upstox.com/v2'
    live_host = 'https://api.upstox.com/v2'

    # Complete separation: sandbox mode uses simulation only, live mode uses real APIs
    if use_sandbox:
        use_live_market_data = False
        use_live_execution = False
        use_sandbox_execution = True
        data_host = sandbox_host  # Not used in sandbox, but for consistency
    else:
        use_live_market_data = True
        use_live_execution = True
        use_sandbox_execution = False
        data_host = live_host
    
    if use_sandbox:
        # Sandbox configuration for execution
        access_token = os.getenv('UPSTOX_SANDBOX_TOKEN')
        if not access_token:
            raise ValueError("UPSTOX_SANDBOX_TOKEN not found in environment variables")

        # Create configuration for sandbox
        config = {
            'access_token': access_token,
            'sandbox': True,
            'host': sandbox_host,
            'headers': {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'X-API-Version': '2.0'
            }
        }
        
        print("CONFIG: Configured for Upstox SANDBOX environment")
        print(f"CONFIG: Using Sandbox Token: {access_token[:20]}...")
        print(f"CONFIG: API Base URL: {config['host']}")
        
    else:
        # Live configuration (full real API access)
        api_key = os.getenv('UPSTOX_API_KEY')
        api_secret = os.getenv('UPSTOX_API_SECRET')
        redirect_uri = os.getenv('UPSTOX_REDIRECT_URI')
        totp_seed = os.getenv('UPSTOX_TOTP_SEED')
        access_token = os.getenv('UPSTOX_LIVE_ACCESS_TOKEN')  # For stored token

        if not all([api_key, api_secret, redirect_uri, totp_seed]):
            raise ValueError("Missing required live trading credentials. Check UPSTOX_API_KEY, UPSTOX_API_SECRET, UPSTOX_REDIRECT_URI, and UPSTOX_TOTP_SEED")

        # Create configuration for live trading
        config = {
            'api_key': api_key,
            'api_secret': api_secret,
            'redirect_uri': redirect_uri,
            'totp_seed': totp_seed,
            'access_token': access_token,  # May be None if not stored
            'sandbox': False,
            'host': 'https://api.upstox.com/v2',
            'headers': {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'X-API-Version': '2.0'
            }
        }

        print("CONFIG: Configured for Upstox LIVE environment")
        print(f"CONFIG: API Key: {api_key[:8]}...")
        print(f"CONFIG: API Base URL: {config['host']}")

    config['use_live_market_data'] = use_live_market_data
    config['use_live_execution'] = use_live_execution
    config['use_sandbox_execution'] = use_sandbox_execution
    config['monitor_interval_seconds'] = monitor_interval_seconds
    config['sandbox_host'] = sandbox_host
    config['live_host'] = live_host
    config['data_host'] = data_host
    return config


def get_upstox_client():
    """
    Get a configured Upstox client instance.
    
    Returns:
        object: Configured Upstox API client or None if upstox-client not installed
    """
    try:
        import upstox_client
        config = load_config()
        
        # Create Upstox client configuration
        configuration = upstox_client.Configuration()
        
        if config['sandbox']:
            configuration.access_token = config['access_token']
            configuration.sandbox = True
        else:
            configuration.api_key = config['api_key']
            configuration.api_secret = config['api_secret']
            configuration.redirect_uri = config['redirect_uri']
            configuration.totp_seed = config['totp_seed']
            configuration.sandbox = False
        
        configuration.host = config['host']
        configuration.headers = config['headers']
        
        api_client = upstox_client.ApiClient(configuration)
        return api_client
        
    except ImportError:
        print("CONFIG: upstox-client package not installed. Configuration loaded successfully but client creation skipped.")
        print("CONFIG: Install with: pip install upstox-client")
        return None
    except Exception as e:
        print(f"CONFIG: Error creating Upstox client: {e}")
        return None


# Example usage and testing
if __name__ == "__main__":
    try:
        print("Loading Upstox configuration...")
        config = load_config()
        print(f"CONFIG: Configuration loaded successfully!")
        print(f"CONFIG: Sandbox mode: {config['sandbox']}")
        print(f"CONFIG: API Base URL: {config['host']}")
        
        # Test client creation
        client = get_upstox_client()
        if client:
            print("CONFIG: Upstox client created successfully!")
        else:
            print("CONFIG: Client creation skipped (upstox-client not installed)")
        
    except Exception as e:
        print(f"CONFIG: Error loading configuration: {e}")
