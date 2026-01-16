"""
Complete Database Setup
Safely adds database configuration to existing .env file
"""

import os
import sys
from config_backup_manager import ConfigBackupManager


def add_database_config_to_env():
    """Add database configuration to existing .env file safely"""
    
    # Database configuration to add
    db_config = """# --- DATABASE CONFIGURATION ---
DB_HOST=localhost
DB_PORT=5432
DB_NAME=trading_bot
DB_USER=trading_bot_user
DB_PASSWORD=trading123

# Admin credentials (for setup only)
DB_ADMIN_USER=postgres
DB_ADMIN_PASSWORD=your_postgres_password_here"""
    
    # Initialize backup manager
    manager = ConfigBackupManager()
    
    # Check if .env exists
    if os.path.exists('.env'):
        print("Found existing .env file")
        
        # Read existing content
        with open('.env', 'r') as f:
            existing_content = f.read()
        
        # Check if database config already exists
        if 'DB_HOST' in existing_content:
            print("Database configuration already exists in .env file")
            return True
        
        # Merge configurations
        print("Adding database configuration to existing .env file...")
        updated_content = existing_content + "\n\n" + db_config
        
        # Backup existing file
        backup_path = manager.backup_existing_file('.env')
        
        # Write updated content
        with open('.env', 'w') as f:
            f.write(updated_content)
        
        print("✅ Database configuration added to .env file")
        print(f"📁 Original file backed up to: {backup_path}")
        
    else:
        print("No .env file found, creating new one...")
        with open('.env', 'w') as f:
            f.write(db_config)
        print("✅ Created .env file with database configuration")
    
    return True


def test_database_connection():
    """Test database connection after setup"""
    try:
        print("\nTesting database connection...")
        
        # Test basic connectivity
        import subprocess
        
        # Test psql command
        result = subprocess.run(['psql', '--version'], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print(f"✅ psql available: {result.stdout.strip()}")
        else:
            print("❌ psql command failed")
            return False
        
        # Test connection to postgres
        admin_user = os.getenv('DB_ADMIN_USER', 'postgres')
        admin_password = os.getenv('DB_ADMIN_PASSWORD', '')
        
        if admin_password == 'your_postgres_password_here' or not admin_password:
            print("⚠️  Please update DB_ADMIN_PASSWORD in .env file with your actual postgres password")
            return False
        
        # Test connection
        test_cmd = [
            'psql',
            '-h', 'localhost',
            '-p', '5432',
            '-U', admin_user,
            '-d', 'postgres',
            '-c', 'SELECT version();'
        ]
        
        result = subprocess.run(test_cmd, capture_output=True, text=True, timeout=15)
        
        if result.returncode == 0:
            print("✅ Database connection successful")
            print(f"PostgreSQL version: {result.stdout.strip()}")
            return True
        else:
            print(f"❌ Database connection failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Database test error: {e}")
        return False


def run_database_setup():
    """Run the actual database setup"""
    try:
        print("\nRunning database setup...")
        
        # Import and run safe database setup
        from safe_database_setup import SafeDatabaseSetup
        
        setup = SafeDatabaseSetup()
        
        if setup.run_full_setup():
            print("✅ Database setup completed successfully!")
            return True
        else:
            print("❌ Database setup failed")
            return False
            
    except Exception as e:
        print(f"❌ Database setup error: {e}")
        return False


def main():
    """Main function to complete database setup"""
    print("COMPLETE DATABASE SETUP")
    print("="*40)
    
    # Step 1: Add database configuration
    print("Step 1: Adding database configuration to .env file...")
    if not add_database_config_to_env():
        print("❌ Failed to add database configuration")
        return False
    
    # Step 2: Test database connection
    print("\nStep 2: Testing database connection...")
    if not test_database_connection():
        print("❌ Database connection test failed")
        print("\nManual setup required:")
        print("1. Update DB_ADMIN_PASSWORD in .env file with your postgres password")
        print("2. Start PostgreSQL service")
        print("3. Run: python safe_database_setup.py")
        return False
    
    # Step 3: Run database setup
    print("\nStep 3: Running database setup...")
    if not run_database_setup():
        print("❌ Database setup failed")
        return False
    
    print("\n" + "="*40)
    print("✅ DATABASE SETUP COMPLETED SUCCESSFULLY!")
    print("="*40)
    
    print("\nNext steps:")
    print("1. Run the enhanced trading bot: python enhanced_trading_bot_with_db.py")
    print("2. Monitor the logs for database operations")
    
    return True


if __name__ == "__main__":
    main()