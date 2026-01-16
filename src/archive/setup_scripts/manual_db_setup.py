"""
Manual Database Setup Instructions
For when automated setup fails due to connection issues
"""

import os
import sys

def main():
    print("MANUAL DATABASE SETUP INSTRUCTIONS")
    print("="*50)
    
    # Check if .env exists
    if not os.path.exists('.env'):
        print("ERROR: .env file not found!")
        print("Please create a .env file with your database configuration first.")
        return
    
    # Load and display configuration
    print("\n1. CHECKING YOUR CONFIGURATION:")
    print("-" * 30)
    
    admin_user = os.getenv('DB_ADMIN_USER', 'postgres')
    admin_password = os.getenv('DB_ADMIN_PASSWORD', 'NOT_SET')
    db_name = os.getenv('DB_NAME', 'trading_bot')
    db_user = os.getenv('DB_USER', 'trading_bot_user')
    db_password = os.getenv('DB_PASSWORD', 'NOT_SET')
    
    print(f"Admin User: {admin_user}")
    print(f"Admin Password: {'SET' if admin_password != 'NOT_SET' and admin_password else 'NOT_SET'}")
    print(f"Database: {db_name}")
    print(f"DB User: {db_user}")
    print(f"DB Password: {'SET' if db_password != 'NOT_SET' and db_password else 'NOT_SET'}")
    
    print("\n2. MANUAL SETUP STEPS:")
    print("-" * 30)
    
    print("\nStep 1: Start PostgreSQL Service")
    print("   - Open Windows Services (services.msc)")
    print("   - Find 'postgresql-x64-18' service")
    print("   - Right-click and select 'Start'")
    
    print("\nStep 2: Connect to PostgreSQL")
    print("   Open Command Prompt and run:")
    print(f"   psql -U {admin_user} -h localhost")
    print("   (Enter your postgres password when prompted)")
    
    print("\nStep 3: Create Database and User")
    print("   Inside psql, run these commands one by one:")
    print(f"   CREATE DATABASE {db_name};")
    print(f"   CREATE USER {db_user} WITH PASSWORD '{db_password}';")
    print(f"   GRANT ALL PRIVILEGES ON DATABASE {db_name} TO {db_user};")
    print("   \\q")
    
    print("\nStep 4: Test Connection")
    print("   Run this command to test:")
    print(f"   psql -U {db_user} -h localhost -d {db_name}")
    
    print("\nStep 5: Create Tables")
    print("   Once database is set up, run:")
    print("   python enhanced_trading_bot_with_db.py")
    
    print("\n3. TROUBLESHOOTING:")
    print("-" * 30)
    
    print("\nIf you get 'connection refused':")
    print("   - PostgreSQL service is not running")
    print("   - Start it from Windows Services")
    
    print("\nIf you get 'authentication failed':")
    print("   - Check your postgres password in .env file")
    print("   - Make sure it's the password you set during PostgreSQL installation")
    
    print("\nIf you get 'role does not exist':")
    print("   - You're not connected as the postgres user")
    print("   - Use: psql -U postgres -h localhost")
    
    print("\n4. QUICK TEST:")
    print("-" * 30)
    print("Run this command to test if PostgreSQL is accessible:")
    print("   psql -U postgres -h localhost -c 'SELECT version();'")
    
    print("\nIf this works, your PostgreSQL is ready for database setup!")
    
    # Check if psql is available
    try:
        import subprocess
        result = subprocess.run(['psql', '--version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print(f"\n✅ psql is available: {result.stdout.strip()}")
        else:
            print("\n❌ psql command failed")
    except:
        print("\n❌ psql command not found in PATH")
        print("   Make sure PostgreSQL 18.1 is properly installed")


if __name__ == "__main__":
    main()