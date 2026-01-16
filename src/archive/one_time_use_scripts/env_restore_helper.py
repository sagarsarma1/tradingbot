"""
Environment File Restore Helper
Helps restore and safely update .env files
"""

import os
from config_backup_manager import ConfigBackupManager


def create_env_template():
    """Create a template .env file with database configuration"""
    template_content = """# Database Configuration for Trading Bot
DB_HOST=localhost
DB_PORT=5432
DB_NAME=trading_bot
DB_USER=trading_bot_user
DB_PASSWORD=trading123

# Admin credentials (for setup only)
DB_ADMIN_USER=postgres
DB_ADMIN_PASSWORD=your_postgres_password_here

# Trading Bot Configuration
USE_SANDBOX=TRUE
UPSTOX_SANDBOX_TOKEN=your_sandbox_token_here

# Upstox Live Credentials (for live trading)
UPSTOX_API_KEY=your_api_key_here
UPSTOX_API_SECRET=your_api_secret_here
UPSTOX_REDIRECT_URI=http://127.0.0.1:5000/callback
UPSTOX_TOTP_SEED=your_totp_seed_here
"""
    
    return template_content


def restore_env_instructions():
    """Provide instructions for safely restoring .env"""
    print("ENVIRONMENT FILE RESTORE INSTRUCTIONS")
    print("="*50)
    
    print("\n1. MANUAL RESTORE (Recommended):")
    print("   - Open your original .env file (if you have a backup)")
    print("   - Copy your Upstox configuration settings")
    print("   - Add the database configuration below:")
    
    print("\n2. ADD THESE LINES TO YOUR .env FILE:")
    print("   # Database Configuration")
    print("   DB_HOST=localhost")
    print("   DB_PORT=5432")
    print("   DB_NAME=trading_bot")
    print("   DB_USER=trading_bot_user")
    print("   DB_PASSWORD=trading123")
    print("   ")
    print("   # Admin credentials (for setup only)")
    print("   DB_ADMIN_USER=postgres")
    print("   DB_ADMIN_PASSWORD=your_postgres_password_here")
    
    print("\n3. IMPORTANT:")
    print("   - Replace 'your_postgres_password_here' with your actual postgres password")
    print("   - Keep your original Upstox settings (USE_SANDBOX, UPSTOX_SANDBOX_TOKEN, etc.)")
    print("   - The database settings will be merged with your existing configuration")


def main():
    """Main function"""
    manager = ConfigBackupManager()
    
    # Check if .env exists
    if os.path.exists(".env"):
        print("Current .env file found")
        with open(".env", "r") as f:
            content = f.read()
            if "DB_HOST" in content:
                print("Database configuration already present")
            else:
                print("Database configuration not found")
                print("You need to add database settings to your .env file")
    else:
        print("No .env file found")
    
    # Provide restore instructions
    restore_env_instructions()
    
    # Create template file
    template = create_env_template()
    with open(".env.template", "w") as f:
        f.write(template)
    
    print("\n4. TEMPLATE CREATED:")
    print("   Created .env.template with database configuration")
    print("   Use this as reference for adding database settings")


if __name__ == "__main__":
    main()