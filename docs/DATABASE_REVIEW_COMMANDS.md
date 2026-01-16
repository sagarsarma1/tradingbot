# Database Review Commands Guide

This guide provides specific commands to review the PostgreSQL database, schema, and data for the trading bot project.

## Prerequisites

Ensure PostgreSQL is running and you have the connection details from your `.env` file:

```bash
# Check your .env file for database credentials
cat src/.env
```

## Database Connection Commands

### 1. Connect to PostgreSQL
```bash
# Using psql directly (replace with your credentials)
psql -h localhost -p 5432 -U postgres -d trading_bot

# Or using the connection parameters from your .env
psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME
```

### 2. List All Databases
```sql
\l
```

### 3. Connect to Trading Bot Database
```sql
\c trading_bot
```

## Schema Review Commands

### 4. List All Tables
```sql
\dt
```

### 5. Get Detailed Table Information
```sql
-- List all tables with details
\dt+

-- Get specific table schema
\d positions
\d trades
\d market_data
\d risk_metrics
\d strategy_performance
```

### 6. Get CREATE TABLE Statements
```sql
-- Get the CREATE statement for each table
SELECT pg_get_tabledd('positions') AS positions_schema;
SELECT pg_get_tabledd('trades') AS trades_schema;
SELECT pg_get_tabledd('market_data') AS market_data_schema;
SELECT pg_get_tabledd('risk_metrics') AS risk_metrics_schema;
SELECT pg_get_tabledd('strategy_performance') AS strategy_performance_schema;
```

### 7. Check Indexes
```sql
-- List all indexes
\di

-- Get indexes for specific table
SELECT 
    schemaname,
    tablename,
    indexname,
    indexdef
FROM pg_indexes 
WHERE tablename IN ('positions', 'trades', 'market_data', 'risk_metrics', 'strategy_performance');
```

### 8. Check Table Statistics
```sql
-- Get table sizes and row counts
SELECT 
    schemaname,
    tablename,
    attname,
    n_distinct,
    correlation
FROM pg_stats 
WHERE schemaname = 'public' 
AND tablename IN ('positions', 'trades', 'market_data', 'risk_metrics', 'strategy_performance');
```

## Data Review Commands

### 9. Basic Data Overview
```sql
-- Count records in each table
SELECT 'positions' as table_name, COUNT(*) as record_count FROM positions
UNION ALL
SELECT 'trades', COUNT(*) FROM trades
UNION ALL
SELECT 'market_data', COUNT(*) FROM market_data
UNION ALL
SELECT 'risk_metrics', COUNT(*) FROM risk_metrics
UNION ALL
SELECT 'strategy_performance', COUNT(*) FROM strategy_performance;
```

### 10. Review Positions Data
```sql
-- Show recent positions
SELECT * FROM positions ORDER BY entry_timestamp DESC LIMIT 10;

-- Show positions by status
SELECT status, COUNT(*) as count FROM positions GROUP BY status;

-- Show positions by strategy
SELECT strategy_name, COUNT(*) as count FROM positions GROUP BY strategy_name;

-- Show positions with P&L
SELECT 
    position_id,
    strategy_name,
    symbol,
    strike_price,
    status,
    pnl,
    entry_timestamp,
    exit_timestamp
FROM positions 
ORDER BY entry_timestamp DESC LIMIT 20;
```

### 11. Review Trades Data
```sql
-- Show recent trades
SELECT * FROM trades ORDER BY trade_timestamp DESC LIMIT 10;

-- Show trades by transaction type
SELECT transaction_type, COUNT(*) as count FROM trades GROUP BY transaction_type;

-- Show trades by option type
SELECT option_type, COUNT(*) as count FROM trades GROUP BY option_type;

-- Show trades with position details
SELECT 
    t.position_id,
    t.symbol,
    t.strike_price,
    t.transaction_type,
    t.option_type,
    t.quantity,
    t.price,
    t.trade_timestamp,
    p.status as position_status
FROM trades t
LEFT JOIN positions p ON t.position_id = p.position_id
ORDER BY t.trade_timestamp DESC LIMIT 20;
```

### 12. Review Market Data
```sql
-- Show recent market data
SELECT * FROM market_data ORDER BY timestamp DESC LIMIT 10;

-- Show market data by symbol
SELECT symbol, COUNT(*) as count FROM market_data GROUP BY symbol;

-- Show market data date range
SELECT 
    MIN(timestamp) as earliest_data,
    MAX(timestamp) as latest_data,
    COUNT(*) as total_records
FROM market_data;

-- Show unique strikes and expiries
SELECT 
    DISTINCT strike_price,
    expiry_date,
    COUNT(*) as data_points
FROM market_data 
GROUP BY strike_price, expiry_date
ORDER BY expiry_date, strike_price;
```

### 13. Review Risk Metrics
```sql
-- Show recent risk metrics
SELECT * FROM risk_metrics ORDER BY timestamp DESC LIMIT 10;

-- Show portfolio value over time
SELECT 
    DATE(timestamp) as date,
    portfolio_value,
    total_pnl,
    daily_pnl,
    positions_count,
    portfolio_delta
FROM risk_metrics 
ORDER BY timestamp DESC LIMIT 30;

-- Show risk metrics summary
SELECT 
    MIN(portfolio_value) as min_portfolio_value,
    MAX(portfolio_value) as max_portfolio_value,
    AVG(portfolio_value) as avg_portfolio_value,
    MIN(portfolio_delta) as min_delta,
    MAX(portfolio_delta) as max_delta,
    AVG(portfolio_delta) as avg_delta
FROM risk_metrics;
```

### 14. Review Strategy Performance
```sql
-- Show strategy performance summary
SELECT 
    strategy_name,
    period_start,
    period_end,
    total_trades,
    winning_trades,
    win_rate,
    total_pnl,
    avg_win,
    avg_loss,
    profit_factor,
    max_drawdown
FROM strategy_performance
ORDER BY created_at DESC;

-- Show performance by strategy
SELECT 
    strategy_name,
    COUNT(*) as performance_periods,
    AVG(total_trades) as avg_trades_per_period,
    AVG(win_rate) as avg_win_rate,
    AVG(total_pnl) as avg_pnl,
    SUM(total_pnl) as cumulative_pnl
FROM strategy_performance
GROUP BY strategy_name;
```

## Performance Analysis Commands

### 15. Calculate Performance Metrics
```sql
-- Overall performance summary
SELECT 
    COUNT(*) as total_positions,
    COUNT(CASE WHEN status = 'CLOSED' THEN 1 END) as closed_positions,
    COUNT(CASE WHEN pnl > 0 THEN 1 END) as winning_positions,
    COUNT(CASE WHEN pnl <= 0 THEN 1 END) as losing_positions,
    ROUND(
        COUNT(CASE WHEN pnl > 0 THEN 1 END) * 100.0 / 
        NULLIF(COUNT(CASE WHEN status = 'CLOSED' THEN 1 END), 0), 2
    ) as win_rate_percent,
    ROUND(SUM(pnl), 2) as total_pnl,
    ROUND(AVG(pnl), 2) as avg_pnl_per_trade,
    ROUND(MAX(pnl), 2) as max_win,
    ROUND(MIN(pnl), 2) as max_loss
FROM positions;

-- Monthly performance breakdown
SELECT 
    DATE_TRUNC('month', entry_timestamp) as month,
    COUNT(*) as total_positions,
    COUNT(CASE WHEN status = 'CLOSED' THEN 1 END) as closed_positions,
    ROUND(SUM(pnl), 2) as monthly_pnl,
    ROUND(AVG(pnl), 2) as avg_pnl
FROM positions
GROUP BY DATE_TRUNC('month', entry_timestamp)
ORDER BY month DESC;
```

### 16. Risk Analysis
```sql
-- Drawdown analysis
WITH daily_pnl AS (
    SELECT 
        DATE(exit_timestamp) as trade_date,
        SUM(pnl) as daily_pnl
    FROM positions 
    WHERE status = 'CLOSED' 
    AND exit_timestamp IS NOT NULL
    GROUP BY DATE(exit_timestamp)
),
cumulative_pnl AS (
    SELECT 
        trade_date,
        daily_pnl,
        SUM(daily_pnl) OVER (ORDER BY trade_date) as cumulative_pnl
    FROM daily_pnl
),
peak_values AS (
    SELECT 
        trade_date,
        daily_pnl,
        cumulative_pnl,
        MAX(cumulative_pnl) OVER (ORDER BY trade_date) as peak
    FROM cumulative_pnl
)
SELECT 
    trade_date,
    daily_pnl,
    cumulative_pnl,
    peak,
    ROUND(((cumulative_pnl - peak) / peak * 100), 2) as drawdown_percent
FROM peak_values
WHERE cumulative_pnl < peak
ORDER BY drawdown_percent ASC
LIMIT 10;
```

### 17. Position Lifecycle Analysis
```sql
-- Average holding period
SELECT 
    AVG(EXTRACT(EPOCH FROM (exit_timestamp - entry_timestamp))/3600) as avg_holding_hours,
    MIN(EXTRACT(EPOCH FROM (exit_timestamp - entry_timestamp))/3600) as min_holding_hours,
    MAX(EXTRACT(EPOCH FROM (exit_timestamp - entry_timestamp))/3600) as max_holding_hours
FROM positions 
WHERE status = 'CLOSED' 
AND exit_timestamp IS NOT NULL;

-- Exit reasons analysis
SELECT 
    exit_reason,
    COUNT(*) as count,
    ROUND(AVG(pnl), 2) as avg_pnl,
    ROUND(SUM(pnl), 2) as total_pnl
FROM positions 
WHERE status = 'CLOSED' 
AND exit_reason IS NOT NULL
GROUP BY exit_reason
ORDER BY count DESC;
```

## Data Export Commands

### 18. Export Data to CSV
```sql
-- Export positions data
COPY (
    SELECT * FROM positions ORDER BY entry_timestamp DESC
) TO '/tmp/positions_export.csv' WITH CSV HEADER;

-- Export trades data
COPY (
    SELECT * FROM trades ORDER BY trade_timestamp DESC
) TO '/tmp/trades_export.csv' WITH CSV HEADER;

-- Export market data sample
COPY (
    SELECT * FROM market_data WHERE timestamp >= CURRENT_DATE - INTERVAL '30 days'
    ORDER BY timestamp DESC LIMIT 1000
) TO '/tmp/market_data_export.csv' WITH CSV HEADER;
```

### 19. Generate Performance Report
```sql
-- Create a comprehensive performance report
SELECT 
    'PERFORMANCE_SUMMARY' as report_section,
    '' as details,
    COUNT(*)::text as value
FROM positions
UNION ALL
SELECT 
    'WIN_RATE',
    'Winning Trades',
    ROUND(
        COUNT(CASE WHEN pnl > 0 THEN 1 END) * 100.0 / 
        NULLIF(COUNT(CASE WHEN status = 'CLOSED' THEN 1 END), 0), 2
    )::text || '%'
FROM positions
UNION ALL
SELECT 
    'TOTAL_PNL',
    'Total P&L',
    ROUND(SUM(pnl), 2)::text
FROM positions
WHERE status = 'CLOSED'
UNION ALL
SELECT 
    'AVG_TRADE_PNL',
    'Average P&L per Trade',
    ROUND(AVG(pnl), 2)::text
FROM positions
WHERE status = 'CLOSED';
```

## Database Maintenance Commands

### 20. Database Size Analysis
```sql
-- Database size
SELECT 
    pg_size_pretty(pg_database_size('trading_bot')) as database_size;

-- Table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size,
    pg_total_relation_size(schemaname||'.'||tablename) as size_bytes
FROM pg_tables 
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

### 21. Vacuum and Analyze
```sql
-- Analyze table statistics
ANALYZE;

-- Vacuum tables (optional, for maintenance)
VACUUM positions;
VACUUM trades;
VACUUM market_data;
VACUUM risk_metrics;
VACUUM strategy_performance;
```

## Quick Health Check Script

### 22. Database Health Check
```sql
-- Quick health check query
SELECT 
    'DATABASE_HEALTH' as check_type,
    'Connection' as item,
    'OK' as status
UNION ALL
SELECT 
    'DATA_INTEGRITY',
    'Positions with missing P&L',
    CASE WHEN COUNT(*) = 0 THEN 'OK' ELSE 'WARNING' END
FROM positions 
WHERE status = 'CLOSED' AND pnl IS NULL
UNION ALL
SELECT 
    'DATA_INTEGRITY',
    'Trades without positions',
    CASE WHEN COUNT(*) = 0 THEN 'OK' ELSE 'WARNING' END
FROM trades t
LEFT JOIN positions p ON t.position_id = p.position_id
WHERE p.position_id IS NULL;
```

## Usage Notes

1. **Replace Connection Details**: Update the connection commands with your actual database credentials from the `.env` file.

2. **File Paths**: Adjust file paths in COPY commands based on your system (Windows vs Linux/Mac).

3. **Date Ranges**: Modify date ranges in queries to match your analysis period.

4. **Performance**: For large datasets, consider adding LIMIT clauses or using date filters.

5. **Export Location**: Ensure you have write permissions to the export directory.

## Python Integration

You can also use the Python database manager for programmatic access:

```python
import sys
sys.path.append('src')
from database_manager_fixed_v2 import DatabaseManager

# Initialize and connect
db = DatabaseManager()

# Get data programmatically
positions = db.get_position_history(30)
performance = db.get_performance_summary(30)
daily_pnl = db.get_daily_pnl(30)

print(f"Total positions: {len(positions)}")
print(f"Performance summary: {performance}")

db.close()
```

This provides a comprehensive set of commands to review your database, schema, and data effectively.