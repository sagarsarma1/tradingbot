#!/usr/bin/env python3
"""
Database Review Script
Provides programmatic access to review database, schema, and data
"""

import sys
import os
from datetime import datetime, timedelta

# Add src directory to path (updated path for test directory)
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from database_manager_fixed_v2 import DatabaseManager


class DatabaseReviewer:
    """Class to review database structure and data"""
    
    def __init__(self):
        self.db = DatabaseManager()
    
    def close(self):
        """Close database connection"""
        self.db.close()
    
    def get_schema_info(self):
        """Get database schema information"""
        print("=" * 80)
        print("DATABASE SCHEMA INFORMATION")
        print("=" * 80)
        
        # Get table list
        tables_query = """
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_type = 'BASE TABLE'
            ORDER BY table_name;
        """
        
        tables = self.db.execute_query(tables_query, fetch=True)
        
        for table in tables:
            table_name = table['table_name']
            print(f"\n--- Table: {table_name} ---")
            
            # Get column information
            columns_query = """
                SELECT 
                    column_name,
                    data_type,
                    is_nullable,
                    column_default
                FROM information_schema.columns 
                WHERE table_schema = 'public' 
                AND table_name = %s
                ORDER BY ordinal_position;
            """
            
            columns = self.db.execute_query(columns_query, [table_name], fetch=True)
            
            for col in columns:
                nullable = "NULL" if col['is_nullable'] == 'YES' else "NOT NULL"
                default = f" DEFAULT {col['column_default']}" if col['column_default'] else ""
                print(f"  {col['column_name']:<20} {col['data_type']:<15} {nullable}{default}")
    
    def get_data_overview(self):
        """Get overview of data in all tables"""
        print("\n" + "=" * 80)
        print("DATA OVERVIEW")
        print("=" * 80)
        
        # Count records in each table
        tables = ['positions', 'trades', 'market_data', 'risk_metrics', 'strategy_performance']
        
        for table in tables:
            try:
                count_query = f"SELECT COUNT(*) as count FROM {table}"
                result = self.db.execute_query(count_query, fetch=True)
                count = result[0]['count'] if result else 0
                print(f"{table:<25} {count:>10,} records")
            except Exception as e:
                print(f"{table:<25} Error: {e}")
    
    def get_positions_summary(self, days=30):
        """Get positions summary for specified days"""
        print(f"\n--- POSITIONS SUMMARY (Last {days} days) ---")
        
        query = f"""
            SELECT 
                status,
                COUNT(*) as count,
                ROUND(AVG(pnl), 2) as avg_pnl,
                ROUND(SUM(pnl), 2) as total_pnl
            FROM positions 
            WHERE entry_timestamp >= CURRENT_DATE - INTERVAL '{days} days'
            GROUP BY status
            ORDER BY status;
        """
        
        result = self.db.execute_query(query, fetch=True)
        
        if result:
            for row in result:
                print(f"Status: {row['status']:<10} Count: {row['count']:>5}  "
                      f"Avg P&L: {row['avg_pnl']:>10}  Total P&L: {row['total_pnl']:>12}")
        
        # Recent positions
        print(f"\n--- RECENT POSITIONS (Last 10) ---")
        recent_query = f"""
            SELECT 
                position_id,
                strategy_name,
                symbol,
                strike_price,
                status,
                pnl,
                entry_timestamp
            FROM positions 
            WHERE entry_timestamp >= CURRENT_DATE - INTERVAL '{days} days'
            ORDER BY entry_timestamp DESC
            LIMIT 10;
        """
        
        recent = self.db.execute_query(recent_query, fetch=True)
        
        if recent:
            print(f"{'Position ID':<25} {'Strategy':<20} {'Symbol':<8} {'Strike':<8} {'Status':<8} {'P&L':<10}")
            print("-" * 85)
            for pos in recent:
                print(f"{pos['position_id']:<25} {pos:<20} {['strategy_name']pos['symbol']:<8} "
                      f"{pos['strike_price']:<8.0f} {pos['status']:<8} {pos['pnl'] or 0:>10.2f}")
    
    def get_trades_summary(self, days=30):
        """Get trades summary for specified days"""
        print(f"\n--- TRADES SUMMARY (Last {days} days) ---")
        
        query = f"""
            SELECT 
                transaction_type,
                option_type,
                COUNT(*) as count,
                ROUND(AVG(price), 2) as avg_price,
                ROUND(SUM(quantity), 2) as total_quantity
            FROM trades 
            WHERE trade_timestamp >= CURRENT_DATE - INTERVAL '{days} days'
            GROUP BY transaction_type, option_type
            ORDER BY transaction_type, option_type;
        """
        
        result = self.db.execute_query(query, fetch=True)
        
        if result:
            print(f"{'Type':<8} {'Option':<8} {'Count':<8} {'Avg Price':<12} {'Total Qty':<12}")
            print("-" * 50)
            for trade in result:
                print(f"{trade['transaction_type']:<8} {trade['option_type']:<8} "
                      f"{trade['count']:<8} {trade['avg_price']:<12.2f} {trade['total_quantity']:<12.0f}")
    
    def get_market_data_summary(self, days=30):
        """Get market data summary for specified days"""
        print(f"\n--- MARKET DATA SUMMARY (Last {days} days) ---")
        
        query = f"""
            SELECT 
                MIN(timestamp) as earliest,
                MAX(timestamp) as latest,
                COUNT(*) as total_records,
                COUNT(DISTINCT symbol) as unique_symbols,
                COUNT(DISTINCT strike_price) as unique_strikes
            FROM market_data 
            WHERE timestamp >= CURRENT_DATE - INTERVAL '{days} days';
        """
        
        result = self.db.execute_query(query, fetch=True)
        
        if result:
            data = result[0]
            print(f"Date Range: {data['earliest']} to {data['latest']}")
            print(f"Total Records: {data['total_records']:,}")
            print(f"Unique Symbols: {data['unique_symbols']}")
            print(f"Unique Strikes: {data['unique_strikes']}")
        
        # Recent market data
        recent_query = f"""
            SELECT 
                symbol,
                timestamp,
                underlying_price,
                strike_price,
                call_price,
                put_price,
                call_iv,
                put_iv
            FROM market_data 
            WHERE timestamp >= CURRENT_DATE - INTERVAL '{days} days'
            ORDER BY timestamp DESC
            LIMIT 5;
        """
        
        recent = self.db.execute_query(recent_query, fetch=True)
        
        if recent:
            print(f"\n--- RECENT MARKET DATA (Last 5) ---")
            print(f"{'Symbol':<8} {'Timestamp':<20} {'Underlying':<10} {'Strike':<8} {'Call':<8} {'Put':<8} {'Call IV':<8} {'Put IV':<8}")
            print("-" * 90)
            for data in recent:
                print(f"{data['symbol']:<8} {str(data['timestamp'])[:19]:<20} "
                      f"{data['underlying_price'] or 0:<10.2f} {data['strike_price'] or 0:<8.0f} "
                      f"{data['call_price'] or 0:<8.2f} {data['put_price'] or 0:<8.2f} "
                      f"{data['call_iv'] or 0:<8.2f} {data['put_iv'] or 0:<8.2f}")
    
    def get_performance_metrics(self, days=30):
        """Get performance metrics for specified days"""
        print(f"\n--- PERFORMANCE METRICS (Last {days} days) ---")
        
        # Overall performance
        perf_query = f"""
            SELECT 
                COUNT(*) as total_positions,
                COUNT(CASE WHEN status = 'CLOSED' THEN 1 END) as closed_positions,
                COUNT(CASE WHEN pnl > 0 THEN 1 END) as winning_positions,
                COUNT(CASE WHEN pnl <= 0 THEN 1 END) as losing_positions,
                ROUND(SUM(pnl), 2) as total_pnl,
                ROUND(AVG(pnl), 2) as avg_pnl_per_trade,
                ROUND(MAX(pnl), 2) as max_win,
                ROUND(MIN(pnl), 2) as max_loss,
                ROUND(
                    COUNT(CASE WHEN pnl > 0 THEN 1 END) * 100.0 / 
                    NULLIF(COUNT(CASE WHEN status = 'CLOSED' THEN 1 END), 0), 2
                ) as win_rate_percent
            FROM positions 
            WHERE entry_timestamp >= CURRENT_DATE - INTERVAL '{days} days';
        """
        
        result = self.db.execute_query(perf_query, fetch=True)
        
        if result:
            perf = result[0]
            print(f"Total Positions: {perf['total_positions']}")
            print(f"Closed Positions: {perf['closed_positions']}")
            print(f"Winning Positions: {perf['winning_positions']}")
            print(f"Losing Positions: {perf['losing_positions']}")
            print(f"Win Rate: {perf['win_rate_percent']:.2f}%")
            print(f"Total P&L: Rs {perf['total_pnl']:,.2f}")
            print(f"Average P&L per Trade: Rs {perf['avg_pnl_per_trade']:,.2f}")
            print(f"Maximum Win: Rs {perf['max_win']:,.2f}")
            print(f"Maximum Loss: Rs {perf['max_loss']:,.2f}")
    
    def get_risk_metrics_summary(self, days=7):
        """Get risk metrics summary"""
        print(f"\n--- RISK METRICS SUMMARY (Last {days} days) ---")
        
        query = f"""
            SELECT 
                MIN(portfolio_value) as min_portfolio_value,
                MAX(portfolio_value) as max_portfolio_value,
                AVG(portfolio_value) as avg_portfolio_value,
                MIN(portfolio_delta) as min_delta,
                MAX(portfolio_delta) as max_delta,
                AVG(portfolio_delta) as avg_delta,
                AVG(positions_count) as avg_positions
            FROM risk_metrics 
            WHERE timestamp >= CURRENT_DATE - INTERVAL '{days} days';
        """
        
        result = self.db.execute_query(query, fetch=True)
        
        if result:
            risk = result[0]
            print(f"Portfolio Value Range: Rs {risk['min_portfolio_value']:,.2f} - Rs {risk['max_portfolio_value']:,.2f}")
            print(f"Average Portfolio Value: Rs {risk['avg_portfolio_value']:,.2f}")
            print(f"Delta Range: {risk['min_delta']:.4f} - {risk['max_delta']:.4f}")
            print(f"Average Delta: {risk['avg_delta']:.4f}")
            print(f"Average Active Positions: {risk['avg_positions']:.1f}")
    
    def export_data_sample(self, table_name, limit=100):
        """Export sample data from a table"""
        try:
            query = f"SELECT * FROM {table_name} ORDER BY 1 DESC LIMIT %s"
            result = self.db.execute_query(query, [limit], fetch=True)
            
            if result:
                filename = f"{table_name}_sample_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                
                # Create CSV content
                if result:
                    import csv
                    with open(filename, 'w', newline='') as csvfile:
                        fieldnames = result[0].keys()
                        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                        writer.writeheader()
                        writer.writerows(result)
                    
                    print(f"\n--- EXPORT COMPLETE ---")
                    print(f"Exported {len(result)} records from {table_name} to {filename}")
                else:
                    print(f"No data found in {table_name}")
        except Exception as e:
            print(f"Error exporting {table_name}: {e}")


def main():
    """Main function to run database review"""
    print("TRADING BOT DATABASE REVIEW")
    print("=" * 80)
    print(f"Review Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        reviewer = DatabaseReviewer()
        
        # Run all reviews
        reviewer.get_schema_info()
        reviewer.get_data_overview()
        reviewer.get_positions_summary(30)
        reviewer.get_trades_summary(30)
        reviewer.get_market_data_summary(30)
        reviewer.get_performance_metrics(30)
        reviewer.get_risk_metrics_summary(7)
        
        # Export samples
        print(f"\n--- EXPORTING SAMPLE DATA ---")
        reviewer.export_data_sample('positions', 50)
        reviewer.export_data_sample('trades', 50)
        reviewer.export_data_sample('market_data', 20)
        
        print(f"\n" + "=" * 80)
        print("DATABASE REVIEW COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        
    except Exception as e:
        print(f"Error during database review: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        try:
            reviewer.close()
        except:
            pass


if __name__ == "__main__":
    main()