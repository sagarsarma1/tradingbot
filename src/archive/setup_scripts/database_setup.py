"""
Database Setup Script for Trading Bot
PostgreSQL database initialization and configuration
"""

import os
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseSetup:
    """Handles database setup and initialization"""
    
    def __init__(self):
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
    
    def create_database(self):
        """Create the trading bot database"""
        try:
            # Connect to postgres database
            conn = psycopg2.connect(**self.admin_params)
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            
            cursor = conn.cursor()
            
            # Check if database exists
            cursor.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s", 
                (self.target_db,)
            )
            
            if cursor.fetchone():
                logger.info(f"Database {self.target_db} already exists")
            else:
                # Create database
                cursor.execute(f'CREATE DATABASE {self.target_db}')
                logger.info(f"Database {self.target_db} created successfully")
            
            cursor.close()
            conn.close()
            
        except Exception as e:
            logger.error(f"Error creating database: {e}")
            raise
    
    def create_user(self):
        """Create database user with appropriate privileges"""
        try:
            # Connect to the target database
            db_params = self.admin_params.copy()
            db_params['database'] = self.target_db
            
            conn = psycopg2.connect(**db_params)
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            
            cursor = conn.cursor()
            
            # Check if user exists
            cursor.execute(
                "SELECT 1 FROM pg_roles WHERE rolname = %s",
                (self.target_user,)
            )
            
            if cursor.fetchone():
                logger.info(f"User {self.target_user} already exists")
            else:
                # Create user
                cursor.execute(
                    f"CREATE USER {self.target_user} WITH PASSWORD %s",
                    (self.target_password,)
                )
                logger.info(f"User {self.target_user} created successfully")
            
            # Grant privileges
            cursor.execute(f"GRANT ALL PRIVILEGES ON DATABASE {self.target_db} TO {self.target_user}")
            cursor.execute(f"GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO {self.target_user}")
            cursor.execute(f"GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO {self.target_user}")
            
            # Set default privileges for future tables
            cursor.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO {self.target_user}")
            cursor.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO {self.target_user}")
            
            cursor.close()
            conn.close()
            
            logger.info(f"User {self.target_user} configured successfully")
            
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            raise
    
    def test_connection(self):
        """Test connection to the created database"""
        try:
            # Connect with the new user
            connection_params = {
                'host': self.admin_params['host'],
                'port': self.admin_params['port'],
                'database': self.target_db,
                'user': self.target_user,
                'password': self.target_password
            }
            
            conn = psycopg2.connect(**connection_params)
            cursor = conn.cursor()
            
            # Test query
            cursor.execute("SELECT version()")
            version = cursor.fetchone()
            
            cursor.close()
            conn.close()
            
            logger.info("Database connection test successful")
            logger.info(f"PostgreSQL version: {version[0]}")
            
            return True
            
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def setup_complete(self):
        """Check if database setup is complete"""
        try:
            # Test connection
            if not self.test_connection():
                return False
            
            # Check if tables can be created
            from database_manager import DatabaseManager
            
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
            
            logger.info("Database setup completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Database setup verification failed: {e}")
            return False


def create_env_file():
    """Create .env file with database configuration"""
    env_content = """# Database Configuration for Trading Bot
DB_HOST=localhost
DB_PORT=5432
DB_NAME=trading_bot
DB_USER=trading_bot_user
DB_PASSWORD=secure_password

# Admin credentials (for setup only)
DB_ADMIN_USER=postgres
DB_ADMIN_PASSWORD=password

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
    
    logger.info("Created .env file with database configuration")


def main():
    """Main setup function"""
    print("Trading Bot Database Setup")
    print("="*40)
    
    # Create .env file if it doesn't exist
    if not os.path.exists('.env'):
        create_env_file()
        print("Created .env file with database configuration")
        print("Please update the database credentials in .env file")
        return
    
    # Initialize setup
    setup = DatabaseSetup()
    
    try:
        print("\n1. Creating database...")
        setup.create_database()
        
        print("\n2. Creating user...")
        setup.create_user()
        
        print("\n3. Testing connection...")
        if setup.test_connection():
            print("Connection test: SUCCESS")
        else:
            print("Connection test: FAILED")
            return
        
        print("\n4. Setting up tables...")
        from database_manager import DatabaseManager
        
        db = DatabaseManager()
        db.connection_params.update({
            'host': setup.admin_params['host'],
            'port': setup.admin_params['port'],
            'database': setup.target_db,
            'user': setup.target_user,
            'password': setup.target_password
        })
        
        db.create_tables()
        db.close()
        
        print("\n" + "="*40)
        print("DATABASE SETUP COMPLETED SUCCESSFULLY!")
        print("="*40)
        
        print(f"\nDatabase Details:")
        print(f"Host: {setup.admin_params['host']}")
        print(f"Port: {setup.admin_params['port']}")
        print(f"Database: {setup.target_db}")
        print(f"User: {setup.target_user}")
        
        print(f"\nNext Steps:")
        print(f"1. Update your .env file with the database credentials")
        print(f"2. Run the enhanced trading bot: python enhanced_trading_bot_with_db.py")
        print(f"3. Monitor the logs for database operations")
        
    except Exception as e:
        print(f"\nSetup failed: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure PostgreSQL is running")
        print("2. Check database credentials in .env file")
        print("3. Verify user has sufficient privileges")
        print("4. Check if port 5432 is available")


if __name__ == "__main__":
    main()