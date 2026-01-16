"""
Example usage of the Upstox configuration.
Demonstrates how to use the config.py module.
"""

from config import load_config, get_upstox_client


def main():
    """
    Example function showing how to use the Upstox configuration.
    """
    try:
        # Method 1: Load configuration directly
        print("=== Method 1: Loading Configuration Directly ===")
        config = load_config()
        print(f"Sandbox mode: {config['sandbox']}")
        print(f"API Base URL: {config['host']}")
        
        # Method 2: Get configured client
        print("\n=== Method 2: Getting Configured Client ===")
        client = get_upstox_client()
        if client:
            print("Client created successfully!")
        else:
            print("Client creation skipped (upstox-client not installed)")
        
        # You can now use the configuration for API calls
        # Example: Access configuration values
        print(f"\n=== Configuration Summary ===")
        if config['sandbox']:
            print(f"Environment: Sandbox")
            print(f"Token: {config['access_token'][:20]}...")
        else:
            print(f"Environment: Live")
            print(f"API Key: {config['api_key'][:8]}...")
        
        print(f"API Base URL: {config['host']}")
        print(f"Headers: {config['headers']}")
        
        print("\nCONFIG: Configuration loaded successfully!")
        print("You can now use the configuration for API operations.")
        
    except Exception as e:
        print(f"CONFIG: Error: {e}")
        print("Make sure you have installed the required dependencies:")
        print("pip install python-dotenv upstox-client")


if __name__ == "__main__":
    main()