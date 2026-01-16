"""
Updated Database Setup Script for PostgreSQL 18.1
Handles PostgreSQL 18.1 installation at C:\Program Files\PostgreSQL\18\
"""

import os
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import logging
import platform
import subprocess

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class UpdatedDatabaseSetup:
    """Handles database setup for PostgreSQL 18.1"""
    
    def __init__(self):
        # Detect PostgreSQL installation path
        self.pg_path = self.detect_postgresql_path()
        
        self.admin_params = {
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': os.getenv('DB_PORT', '5432'),
            'database': 'postgres',  # Connect to default database first
            'user': os.getenv('DB_ADMIN_USER', 'postgres'),
            'password': os.getenv('DB_ADMIN_PASSWORD', 'password')
        }
        
        self.target_db = os.getenv('DB_NAME', 'trading_bot')
        self.target_user = os.getenv('DB_USER', 'trading_bot_user')
        self.target_password = os.getenv('DB_PASSWORD', 'secure_password')
        
        logger.info(f"PostgreSQL installation detected at: {self.pg_path}")
    
    def detect_postgresql_path(self):
        """Detect PostgreSQL installation path"""
        system = platform.system().lower()
        
        if system == "windows":
            # Check for PostgreSQL 18 first
            paths_to_check = [
                r"C:\Program Files\PostgreSQL\18\bin",
                r"C:\Program Files\PostgreSQL\17\bin", 
                r"C:\Program Files\PostgreSQL\16\bin",
                r"C:\Program Files\PostgreSQL\15\bin"
            ]
            
            for path in paths_to_check:
                if os.path.exists(path) and os.path.exists(os.path.join(path, 'psql.exe')):
                    logger.info(f"Found PostgreSQL at: {path}")
                    return path
            
            # If no specific version found, check the most common location
            default_path = r"C:\Program Files\PostgreSQL\18\bin"
            logger.warning(f"Using default PostgreSQL path: {default_path}")
            return default_path
            
        else:
            # For non-Windows systems, use default locations
            return "/usr/bin"  # Linux/macOS default
    
    def add_to_path_temporarily(self):
        """Add PostgreSQL to PATH for this session"""
        current_path = os.environ.get('PATH', '')
        if self.pg_path not in current_path:
            os.environ['PATH'] = f"{self.pg_path};{current_path}"
            logger.info(f"Added {self.pg_path} to PATH for this session")
    
    def test_psql_connection(self):
        """Test if psql command works"""
        try:
            # Add to PATH temporarily
            self.add_to_path_temporarily()
            
            # Test psql command
            result = subprocess.run(['psql', '--version'], 
                                  capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                logger.info(f"psql command works: {result.stdout.strip()}")
                return True
            else:
                logger.error(f"psql command failed: {result.stderr}")
                return False
                
        except FileNotFoundError:
            logger.error("psql command not found. Please ensure PostgreSQL is properly installed.")
            return False
        except Exception as e:
            logger.error(f"Error testing psql: {e}")
            return False
    
    def create_database(self):
        """Create the trading bot database"""
        try:
            # Test psql first
            if not self.test_psql_connection():
                raise Exception("psql command is not available")
            
            # Connect to postgres database using psql command
            cmd = [
                'psql',
                '-h', self.admin_params['host'],
                '-p', self.admin_params['port'],
                '-U', self.admin_params['user'],
                '-d', self.admin_params['database'],
                '-c', f"SELECT 1 FROM pg_database WHERE datname = '{self.target_db}'"
            ]
            
            # Run command and capture output
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                if '1' in result.stdout:
                    logger.info(f"Database {self.target_db} already exists")
                else:
                    # Create database
                    create_cmd = [
                        'psql',
                        '-h', self.admin_params['host'],
                        '-p', self.admin_params['port'],
                        '-U', self.admin_params['user'],
                        '-d', self.admin_params['database'],
                        '-c', f"CREATE DATABASE {self.target_db}"
                    ]
                    
                    create_result = subprocess.run(create_cmd, capture_output=True, text=True, timeout=30)
                    
                    if create_result.returncode == 0:
                        logger.info(f"Database {self.target_db} created successfully")
                    else:
                        logger.error(f"Failed to create database: {create_result.stderr}")
                        raise Exception(f"Database creation failed: {create_result.stderr}")
            else:
                logger.error(f"Failed to check database existence: {result.stderr}")
                raise Exception(f"Database check failed: {result.stderr}")
            
        except Exception as e:
            logger.error(f"Error creating database: {e}")
            raise
    
    def create_user(self):
        """Create database user with appropriate privileges"""
        try:
            # Test psql first
            if not self.test_psql_connection():
                raise Exception("psql command is not available")
            
            # Check if user exists
            check_cmd = [
                'psql',
                '-h', self.admin_params['host'],
                '-p', self.admin_params['port'],
                '-U', self.admin_params['user'],
                '-d', self.admin_params['database'],
                '-c', f"SELECT 1 FROM pg_roles WHERE rolname = '{self.target_user}'"
            ]
            
            result = subprocess.run(check_cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                if '1' in result.stdout:
                    logger.info(f"User {self.target_user} already exists")
                else:
                    # Create user
                    create_user_cmd = [
                        'psql',
                        '-h', self.admin_params['host'],
                        '-p', self.admin_params['port'],
                        '-U', self.admin_params['user'],
                        '-d', self.admin_params['database'],
                        '-c', f"CREATE USER {self.target_user} WITH PASSWORD '{self.target_password}'"
                    ]
                    
                    create_result = subprocess.run(create_user_cmd, capture_output=True, text=True, timeout=30)
                    
                    if create_result.returncode == 0:
                        logger.info(f"User {self.target_user} created successfully")
                    else:
                        logger.error(f"Failed to create user: {create_result.stderr}")
                        raise Exception(f"User creation failed: {create_result.stderr}")
            
            # Grant privileges
            grant_cmd = [
                'psql',
                '-h', self.admin_params['host'],
                '-p', self.admin_params['port'],
                '-U', self.admin_params['user'],
                '-d', self.admin_params['database'],
                '-c', f"GRANT ALL PRIVILEGES ON DATABASE {self.target_db} TO {self.target_user}"
            ]
            
            grant_result = subprocess.run(grant_cmd, capture_output=True, text=True, timeout=30)
            
            if grant_result.returncode == 0:
                logger.info(f"Privileges granted to {self.target_user}")
            else:
                logger.warning(f"Failed to grant privileges: {grant_result.stderr}")
            
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            raise
    
    def test_connection(self):
        """Test connection to the created database"""
        try:
            # Test psql first
            if not self.test_psql_connection():
                raise Exception("psql command is not available")
            
            # Connect with the new user
            test_cmd = [
                'psql',
                '-h', self.admin_params['host'],
                '-p', self.admin_params['port'],
                '-U', self.target_user,
                '-d', self.target_db,
                '-c', "SELECT version()"
            ]
            
            result = subprocess.run(test_cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                logger.info("Database connection test successful")
                logger.info(f"PostgreSQL version: {result.stdout.strip()}")
                return True
            else:
                logger.error(f"Database connection test failed: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Database connection test error: {e}")
            return False
    
    def setup_tables(self):
        """Create database tables"""
        try:
            # Import database manager and create tables
            from database_manager import DatabaseManager
            
            # Update connection parameters for the target user
            db = DatabaseManager()
            db.connection_params.update({
                'host': self.admin_params['host'],
                'port': self.admin_params['port'],
                'database': self.target_db,
                'user': self.target_user,
                'password': self.target_password
            })
            
            db.create_tables()
            db.close()
            
            logger.info("Database tables created successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error creating tables: {e}")
            return False
    
    def run_full_setup(self):
        """Run complete database setup"""
        try:
            logger.info("Starting database setup for PostgreSQL 18.1...")
            
            # Step 1: Test psql
            logger.info("Step 1: Testing psql command...")
            if not self.test_psql_connection():
                raise Exception("psql command is not working. Please check PostgreSQL installation.")
            
            # Step 2: Create database
            logger.info("Step 2: Creating database...")
            self.create_database()
            
            # Step 3: Create user
            logger.info("Step 3: Creating database user...")
            self.create_user()
            
            # Step 4: Test connection
            logger.info("Step 4: Testing database connection...")
            if not self.test_connection():
                raise Exception("Database connection test failed.")
            
            # Step 5: Create tables
            logger.info("Step 5: Creating database tables...")
            if not self.setup_tables():
                raise Exception("Failed to create database tables.")
            
            logger.info("Database setup completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Database setup failed: {e}")
            return False


def create_updated_env_file():
    """Create updated .env file with PostgreSQL 18.1 configuration"""
    env_content = """# Database Configuration for Trading Bot - PostgreSQL 18.1
DB_HOST=localhost
DB_PORT=5432
DB_NAME=trading_bot
DB_USER=trading_bot_user
DB_PASSWORD=secure_password

# Admin credentials (for setup only)
DB_ADMIN_USER=postgres
DB_ADMIN_PASSWORD=your_postgres_password

# Trading Bot Configuration
USE_SANDBOX=TRUE
UPSTOX_SANDBOX_TOKEN=your_sandbox_token_here

# Upstox Live Credentials (for live trading)
UPSTOX_API_KEY=your_api_key_here
UPSTOX_API_SECRET=your_api_secret_here
UPSTOX_REDIRECT_URI=http://127.0.0.1:5000/callback
UPSTOX_TOTP_SEED=your_totp_seed_here
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    logger.info("Created updated .env file with PostgreSQL 18.1 configuration")


def main():
    """Main setup function for PostgreSQL 18.1"""
    print("Trading Bot Database Setup - PostgreSQL 18.1")
    print("="*50)
    print("Detected PostgreSQL installation: C:\\Program Files\\PostgreSQL\\18\\")
    
    # Create updated .env file
    create_updated_env_file()
    print("Created updated .env file")
    
    # Initialize setup
    setup = UpdatedDatabaseSetup()
    
    try:
        # Run full setup
        if setup.run_full_setup():
            print("\n" + "="*50)
            print("DATABASE SETUP COMPLETED SUCCESSFULLY!")
            print("="*50)
            
            print(f"\nDatabase Details:")
            print(f"Host: {setup.admin_params['host']}")
            print(f"Port: {setup.admin_params['port']}")
            print(f"Database: {setup.target_db}")
            print(f"User: {setup.target_user}")
            print(f"PostgreSQL Version: 18.1")
            print(f"Installation Path: {setup.pg_path}")
            
            print(f"\nNext Steps:")
            print(f"1. Update your .env file with the postgres password")
            print(f"2. Run the enhanced trading bot: python enhanced_trading_bot_with_db.py")
            print(f"3. Monitor the logs for database operations")
            
        else:
            print("\nDatabase setup failed. Please check the error messages above.")
            
    except Exception as e:
        print(f"\nSetup failed: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure PostgreSQL 18.1 service is running")
        print("2. Check that psql command works: psql -U postgres")
        print("3. Verify database credentials in .env file")
        print("4. Ensure you have admin privileges")


if __name__ == "__main__":
    main()