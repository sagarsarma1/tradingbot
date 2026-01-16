#!/usr/bin/env python3
"""
Final Database Review Script
Complete database review with working connection and data analysis
"""

import sys
import os
from datetime import datetime

# Add src directory to path (updated path for test directory)
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

def main():
    """Main database review function"""
    print("FINAL DATABASE REVIEW")
    print("=" * 80)
    print(f"Review Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Show credentials
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        print("Database Credentials:")
        print(f"  Host: {os.getenv('DB_HOST', 'NOT SET')}")
        print(f"  Port: {os.getenv('DB_PORT', 'NOT SET')}")
        print(f"  Database: {os.getenv('DB_NAME', 'NOT SET')}")
        print(f"  User: {os.getenv('DB_USER', 'NOT SET')}")
        print()
    except Exception as e:
        print(f"Error loading .env: {e}")
    
    # Test connection and show data
    try:
        from database_manager_fixed_v2 import DatabaseManager
        print("Connecting to database...")
        
        db = DatabaseManager()
        print("SUCCESS: Database connected!")
        print()
        
        # Show table overview
        print("TABLE OVERVIEW:")
        print("-" * 40)
        tables = ['positions', 'trades', 'market_data', 'risk_metrics', 'strategy_performance']
        
        for table in tables:
            try:
                count_query = f"SELECT COUNT(*) as count FROM {table}"
                result = db.execute_query(count_query, fetch=True)
                count = result[0]['count'] if result else 0
                print(f"  {table:<25} {count:>10,} records")
            except Exception as e:
                print(f"  {table:<25} Error: {str(e)[:40]}...")
        
        # Show positions summary
        print(f"\nPOSITIONS ANALYSIS:")
        print("-" * 40)
        
        try:
            # Get positions summary
            summary_query = """
                SELECT 
                    COUNT(*) as total_positions,
                    COUNT(CASE WHEN status = 'OPEN' THEN 1 END) as open_positions,
                    COUNT(CASE WHEN status = 'CLOSED' THEN 1 END) as closed_positions,
                    COUNT(CASE WHEN pnl > 0 THEN 1 END) as winning_positions,
                    COUNT(CASE WHEN pnl <= 0 THEN 1 END) as losing_positions,
                    ROUND(SUM(pnl), 2) as total_pnl,
                    ROUND(AVG(pnl), 2) as avg_pnl,
                    ROUND(MAX(pnl), 2) as max_win,
                    ROUND(MIN(pnl), 2) as max_loss
                FROM positions;
            """
            
            result = db.execute_query(summary_query, fetch=True)
            if result:
                pos = result[0]
                print(f"Total Positions: {pos['total_positions']}")
                print(f"Open Positions: {pos['open_positions']}")
                print(f"Closed Positions: {pos['closed_positions']}")
                print(f"Winning Positions: {pos['winning_positions']}")
                print(f"Losing Positions: {pos['losing_positions']}")
                
                if pos['total_positions'] > 0:
                    win_rate = (pos['winning_positions'] / pos['total_positions']) * 100
                    print(f"Win Rate: {win_rate:.1f}%")
                
                print(f"Total P&L: Rs {pos['total_pnl'] or 0:,.2f}")
                print(f"Average P&L: Rs {pos['avg_pnl'] or 0:,.2f}")
                print(f"Maximum Win: Rs {pos['max_win'] or 0:,.2f}")
                print(f"Maximum Loss: Rs {pos['max_loss'] or 0:,.2f}")
            
            # Show recent positions
            print(f"\nRECENT POSITIONS (Last 10):")
            print("-" * 40)
            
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
                LIMIT 10;
            """
            
            recent = db.execute_query(recent_query, fetch=True)
            if recent:
                print(f"{'Position ID':<25} {'Symbol':<8} {'Strike':<8} {'Status':<8} {'P&L':<12}")
                print("-" * 70)
                for pos in recent:
                    pnl_val = pos['pnl'] if pos['pnl'] is not None else 0
                    print(f"{pos['position_id']:<25} {pos['symbol']:<8} "
                          f"{pos['strike_price']:<8.0f} {pos['status']:<8} {pnl_val:>12.2f}")
            else:
                print("No position data found")
                
        except Exception as e:
            print(f"Error getting positions data: {e}")
        
        # Show market data summary
        print(f"\nMARKET DATA SUMMARY:")
        print("-" * 40)
        
        try:
            market_query = """
                SELECT 
                    MIN(timestamp) as earliest,
                    MAX(timestamp) as latest,
                    COUNT(*) as total_records,
                    COUNT(DISTINCT symbol) as unique_symbols,
                    COUNT(DISTINCT strike_price) as unique_strikes
                FROM market_data;
            """
            
            result = db.execute_query(market_query, fetch=True)
            if result:
                data = result[0]
                print(f"Date Range: {data['earliest']} to {data['latest']}")
                print(f"Total Records: {data['total_records']:,}")
                print(f"Unique Symbols: {data['unique_symbols']}")
                print(f"Unique Strikes: {data['unique_strikes']}")
            
            # Show recent market data
            recent_market_query = """
                SELECT 
                    symbol,
                    timestamp,
                    underlying_price,
                    strike_price,
                    call_price,
                    put_price
                FROM market_data 
                ORDER BY timestamp DESC
                LIMIT 5;
            """
            
            recent_market = db.execute_query(recent_market_query, fetch=True)
            if recent_market:
                print(f"\nRecent Market Data (Last 5):")
                print(f"{'Symbol':<8} {'Timestamp':<20} {'Underlying':<10} {'Strike':<8} {'Call':<8} {'Put':<8}")
                print("-" * 75)
                for data in recent_market:
                    print(f"{data['symbol']:<8} {str(data['timestamp'])[:19]:<20} "
                          f"{data['underlying_price'] or 0:<10.2f} {data['strike_price'] or 0:<8.0f} "
                          f"{data['call_price'] or 0:<8.2f} {data['put_price'] or 0:<8.2f}")
                    
        except Exception as e:
            print(f"Error getting market data: {e}")
        
        db.close()
        print(f"\nSUCCESS: Database review completed!")
        
    except Exception as e:
        print(f"ERROR: {e}")
        print()
        print("Troubleshooting:")
        print("1. Start PostgreSQL: net start postgresql-x64-14")
        print("2. Check DATABASE_TROUBLESHOOTING.md")
        return False
    
    print("\n" + "=" * 80)
    print("DATABASE REVIEW COMPLETED SUCCESSFULLY!")
    print("=" * 80)
    print()
    print("Next steps:")
    print("- Run backtests: python generic_backtest_runner.py --from-month 2 --from-year 2025 --to-month 11 --to-year 2025")
    print("- Review documentation: DATABASE_REVIEW_COMMANDS.md")
    print("- Check schema: DATABASE_SCHEMA_SUMMARY.md")
    
    return True

if __name__ == "__main__":
    main()