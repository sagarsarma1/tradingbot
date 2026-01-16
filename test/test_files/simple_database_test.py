#!/usr/bin/env python3
"""
Simple Database Test
Tests database connection and shows basic information
"""

import sys
import os
from datetime import datetime

# Add src directory to path (updated path for test directory)
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

def test_database_connection():
    """Test database connection and show basic info"""
    print("SIMPLE DATABASE CONNECTION TEST")
    print("=" * 60)
    print(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Show credentials being used
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        print("Credentials from .env file:")
        print(f"  Host: {os.getenv('DB_HOST', 'NOT SET')}")
        print(f"  Port: {os.getenv('DB_PORT', 'NOT SET')}")
        print(f"  Database: {os.getenv('DB_NAME', 'NOT SET')}")
        print(f"  User: {os.getenv('DB_USER', 'NOT SET')}")
        print(f"  Password: {os.getenv('DB_PASSWORD', 'NOT SET')}")
        print()
    except Exception as e:
        print(f"Error loading .env file: {e}")
        print()
    
    # Test connection
    try:
        from database_manager_fixed_v2 import DatabaseManager
        print("Testing database connection...")
        
        db = DatabaseManager()
        print("SUCCESS: Database connection established!")
        
        # Test a simple query
        result = db.execute_query('SELECT current_timestamp as server_time', fetch=True)
        if result:
            print(f"Server time: {result[0]['server_time']}")
        
        # Test table existence
        print("\nTesting table access...")
        tables = ['positions', 'trades', 'market_data', 'risk_metrics', 'strategy_performance']
        
        for table in tables:
            try:
                count_query = f"SELECT COUNT(*) as count FROM {table}"
                result = db.execute_query(count_query, fetch=True)
                count = result[0]['count'] if result else 0
                print(f"  {table:<25} {count:>10,} records")
            except Exception as e:
                print(f"  {table:<25} Error: {str(e)[:50]}...")
        
        # Test positions data
        try:
            print("\nTesting positions data...")
            pos_query = """
                SELECT 
                    COUNT(*) as total_positions,
                    COUNT(CASE WHEN status = 'OPEN' THEN 1 END) as open_positions,
                    COUNT(CASE WHEN status = 'CLOSED' THEN 1 END) as closed_positions,
                    ROUND(SUM(pnl), 2) as total_pnl
                FROM positions;
            """
            
            result = db.execute_query(pos_query, fetch=True)
            if result:
                pos = result[0]
                print(f"Total Positions: {pos['total_positions']}")
                print(f"Open Positions: {pos['open_positions']}")
                print(f"Closed Positions: {pos['closed_positions']}")
                print(f"Total P&L: Rs {pos['total_pnl']:,.2f}")
            
            # Show recent positions
            recent_query = """
                SELECT 
                    position_id,
                    symbol,
                    strike_price,
                    status,
                    pnl,
                    entry_timestamp
                FROM positions 
                ORDER BY entry_timestamp DESC
                LIMIT 5;
            """
            
            recent = db.execute_query(recent_query, fetch=True)
            if recent:
                print(f"\nRecent Positions (Last 5):")
                print(f"{'Position ID':<25} {'Symbol':<8} {'Strike':<8} {'Status':<8} {'P&L':<10}")
                print("-" * 65)
                for pos in recent:
                    print(f"{pos['position_id']:<25} {pos['symbol']:<8} "
                          f"{pos['strike_price']:<8.0f} {pos['status']:<8} {pos['pnl'] or 0:>10.2f}")
            
        except Exception as e:
            print(f"Error getting positions data: {e}")
        
        db.close()
        print("\nSUCCESS: Database test completed successfully!")
        return True
        
    except Exception as e:
        print(f"ERROR: Database connection failed: {e}")
        print()
        print("Troubleshooting steps:")
        print("1. Start PostgreSQL service: net start postgresql-x64-14")
        print("2. Check .env file has correct credentials")
        print("3. Verify database exists: psql -h localhost -U trading_bot_user -d trading_bot")
        print("4. See DATABASE_TROUBLESHOOTING.md for detailed help")
        return False

def show_schema_info():
    """Show schema information from source code"""
    print("\n" + "=" * 60)
    print("DATABASE SCHEMA (FROM SOURCE CODE)")
    print("=" * 60)
    
    db_file = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'database_manager_fixed_v2.py')
    
    if not os.path.exists(db_file):
        print(f"Error: {db_file} not found")
        return
    
    try:
        import re
        with open(db_file, 'r') as f:
            content = f.read()
        
        # Extract CREATE TABLE statements
        create_table_pattern = r'CREATE TABLE.*?;'
        tables = re.findall(create_table_pattern, content, re.DOTALL)
        
        print(f"Found {len(tables)} tables in source code:")
        print()
        
        for i, table_sql in enumerate(tables, 1):
            # Extract table name
            table_name_match = re.search(r'CREATE TABLE\s+(?:IF NOT EXISTS\s+)?(\w+)', table_sql, re.IGNORECASE)
            table_name = table_name_match.group(1) if table_name_match else f"Table_{i}"
            
            print(f"TABLE {i}: {table_name}")
            print("-" * 40)
            
            # Show basic structure
            lines = table_sql.split('\n')
            for line in lines:
                line = line.strip()
                if line and not line.startswith('--'):
                    print(f"  {line}")
            print()
            
    except Exception as e:
        print(f"Error reading schema: {e}")
    
def main():
    """Main function"""
    try:
        # Test database connection
        connection_success = test_database_connection()
        
        # Validate monitoring configuration
        try:
            from config import load_config
            cfg = load_config()
            monitor_interval = cfg.get('monitor_interval_seconds', 30)
            print(f"Monitor interval from config: {monitor_interval} seconds")
        except Exception as config_error:
            print(f"Error loading monitoring config: {config_error}")
        
        # Show schema info (always available)
        show_schema_info()
        
        print("\n" + "=" * 60)
        if connection_success:
            print("DATABASE TEST COMPLETED SUCCESSFULLY!")
        else:
            print("DATABASE TEST COMPLETED WITH ERRORS")
        print("=" * 60)
        
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
