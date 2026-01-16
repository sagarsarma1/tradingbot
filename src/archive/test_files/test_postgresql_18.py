"""
Test script for PostgreSQL 18.1 installation
Verifies connection and basic functionality
"""

import os
import subprocess
import platform
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_postgresql_18():
    """Test PostgreSQL 18.1 installation"""
    print("Testing PostgreSQL 18.1 Installation")
    print("="*40)
    
    # Check installation path
    pg_path = r"C:\Program Files\PostgreSQL\18\bin"
    
    print(f"Checking installation path: {pg_path}")
    
    if os.path.exists(pg_path):
        print("✅ PostgreSQL 18 installation found")
    else:
        print("❌ PostgreSQL 18 installation not found at expected path")
        return False
    
    # Test psql command
    print("\nTesting psql command...")
    try:
        result = subprocess.run(['psql', '--version'], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print(f"✅ psql command works: {result.stdout.strip()}")
        else:
            print(f"❌ psql command failed: {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("❌ psql command not found. Please check PATH or installation.")
        return False
    except Exception as e:
        print(f"❌ Error testing psql: {e}")
        return False
    
    # Test connection to postgres database
    print("\nTesting connection to postgres database...")
    try:
        cmd = [
            'psql',
            '-h', 'localhost',
            '-p', '5432',
            '-U', 'postgres',
            '-d', 'postgres',
            '-c', 'SELECT version();'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Connection to postgres database successful")
            print(f"PostgreSQL version: {result.stdout.strip()}")
        else:
            print(f"❌ Connection failed: {result.stderr}")
            print("This is expected if you haven't set the postgres password yet.")
            return False
            
    except Exception as e:
        print(f"❌ Error testing connection: {e}")
        return False
    
    # Test creating a simple database
    print("\nTesting database creation...")
    try:
        cmd = [
            'psql',
            '-h', 'localhost',
            '-p', '5432',
            '-U', 'postgres',
            '-d', 'postgres',
            '-c', 'CREATE DATABASE test_db;'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Database creation successful")
            
            # Clean up test database
            cleanup_cmd = [
                'psql',
                '-h', 'localhost',
                '-p', '5432',
                '-U', 'postgres',
                '-d', 'postgres',
                '-c', 'DROP DATABASE test_db;'
            ]
            
            cleanup_result = subprocess.run(cleanup_cmd, capture_output=True, text=True, timeout=30)
            
            if cleanup_result.returncode == 0:
                print("✅ Test database cleaned up")
            else:
                print("⚠️  Could not clean up test database (this is OK)")
                
        else:
            print(f"❌ Database creation failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing database creation: {e}")
        return False
    
    print("\n" + "="*40)
    print("✅ PostgreSQL 18.1 installation test PASSED!")
    print("="*40)
    print("\nNext steps:")
    print("1. Run the updated database setup: python updated_database_setup.py")
    print("2. Configure your .env file with the postgres password")
    print("3. Run the enhanced trading bot")
    
    return True


if __name__ == "__main__":
    test_postgresql_18()