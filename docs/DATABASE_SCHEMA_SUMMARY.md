# Database Schema Summary

## Overview
The trading bot uses PostgreSQL with 5 main tables to track positions, trades, market data, risk metrics, and strategy performance.

## Database Connection
- **Host**: localhost (configurable via DB_HOST)
- **Port**: 5432 (configurable via DB_PORT)  
- **Database**: trading_bot (configurable via DB_NAME)
- **User**: postgres (configurable via DB_USER)

## Table Structure

### 1. positions
Stores individual option positions (calls and puts)

**Key Fields:**
- `position_id` (VARCHAR): Unique identifier (e.g., "STR_1640995200000_CALL")
- `strategy_name` (VARCHAR): Strategy used (default: "delta_neutral_straddle")
- `symbol` (VARCHAR): Trading symbol (e.g., "NIFTY")
- `strike_price` (DECIMAL): Strike price of the option
- `expiry_date` (DATE): Option expiry date
- `position_type` (VARCHAR): "LONG" or "SHORT"
- `option_type` (VARCHAR): "CALL" or "PUT"
- `quantity` (INTEGER): Number of shares/contracts
- `entry_price` (DECIMAL): Price when position opened
- `entry_timestamp` (TIMESTAMP): When position was opened
- `exit_price` (DECIMAL): Price when position closed
- `exit_timestamp` (TIMESTAMP): When position was closed
- `exit_reason` (VARCHAR): Reason for closing
- `pnl` (DECIMAL): Profit/Loss for the position
- `status` (VARCHAR): "OPEN", "CLOSED", or "CANCELLED"

**Example Position IDs:**
- `STR_1640995200000_CALL` - Call leg of straddle
- `STR_1640995200000_PUT` - Put leg of straddle

### 2. trades
Stores individual trade transactions

**Key Fields:**
- `position_id` (VARCHAR): References positions.position_id
- `trade_id` (VARCHAR): Unique trade identifier
- `symbol` (VARCHAR): Trading symbol
- `strike_price` (DECIMAL): Strike price
- `expiry_date` (DATE): Option expiry
- `transaction_type` (VARCHAR): "BUY" or "SELL"
- `option_type` (VARCHAR): "CALL" or "PUT"
- `quantity` (INTEGER): Number of contracts
- `price` (DECIMAL): Trade price
- `trade_timestamp` (TIMESTAMP): When trade executed
- `order_id` (VARCHAR): Broker order ID
- `status` (VARCHAR): "PENDING", "FILLED", "CANCELLED", "REJECTED"
- `commission` (DECIMAL): Brokerage commission

### 3. market_data
Stores historical option chain and market data

**Key Fields:**
- `symbol` (VARCHAR): Trading symbol
- `timestamp` (TIMESTAMP): Data timestamp
- `underlying_price` (DECIMAL): Current index/underlying price
- `call_price` (DECIMAL): Call option price
- `put_price` (DECIMAL): Put option price
- `call_iv` (DECIMAL): Call option implied volatility (%)
- `put_iv` (DECIMAL): Put option implied volatility (%)
- `call_delta` (DECIMAL): Call option delta
- `put_delta` (DECIMAL): Put option delta
- `call_volume` (INTEGER): Call option volume
- `put_volume` (INTEGER): Put option volume
- `call_oi` (INTEGER): Call option open interest
- `put_oi` (INTEGER): Put option open interest
- `strike_price` (DECIMAL): Strike price for this data point
- `expiry_date` (DATE): Option expiry date

### 4. risk_metrics
Stores portfolio risk measurements over time

**Key Fields:**
- `timestamp` (TIMESTAMP): Measurement timestamp
- `portfolio_value` (DECIMAL): Total portfolio value
- `total_pnl` (DECIMAL): Cumulative P&L
- `daily_pnl` (DECIMAL): Daily P&L change
- `max_drawdown` (DECIMAL): Maximum drawdown percentage
- `portfolio_delta` (DECIMAL): Portfolio delta exposure
- `portfolio_gamma` (DECIMAL): Portfolio gamma exposure
- `portfolio_theta` (DECIMAL): Portfolio theta decay
- `portfolio_vega` (DECIMAL): Portfolio vega exposure
- `positions_count` (INTEGER): Number of active positions
- `active_strategies` (TEXT[]): Array of active strategy names

### 5. strategy_performance
Stores aggregated strategy performance metrics

**Key Fields:**
- `strategy_name` (VARCHAR): Name of the strategy
- `period_start` (DATE): Performance period start date
- `period_end` (DATE): Performance period end date
- `total_trades` (INTEGER): Number of trades in period
- `winning_trades` (INTEGER): Number of winning trades
- `losing_trades` (INTEGER): Number of losing trades
- `win_rate` (DECIMAL): Win rate percentage
- `total_pnl` (DECIMAL): Total P&L for period
- `avg_win` (DECIMAL): Average winning trade amount
- `avg_loss` (DECIMAL): Average losing trade amount
- `profit_factor` (DECIMAL): Profit factor ratio
- `max_drawdown` (DECIMAL): Maximum drawdown percentage
- `sharpe_ratio` (DECIMAL): Sharpe ratio
- `total_return` (DECIMAL): Total return percentage

## Indexes
The database includes indexes for performance optimization:
- `idx_positions_status` - Filter positions by status
- `idx_positions_symbol` - Filter positions by symbol
- `idx_positions_expiry` - Filter positions by expiry
- `idx_trades_position_id` - Join trades to positions
- `idx_trades_timestamp` - Filter trades by time
- `idx_market_data_symbol` - Filter market data by symbol
- `idx_market_data_timestamp` - Filter market data by time
- `idx_risk_metrics_timestamp` - Filter risk metrics by time

## Data Relationships

```
positions (1) ←→ (many) trades
market_data ←→ (referenced by) positions/trades
risk_metrics ←→ (calculated from) positions/trades
strategy_performance ←→ (aggregated from) positions/trades
```

## Typical Data Flow

1. **Position Creation**: When a straddle is created, two entries are added to `positions` table (CALL and PUT legs)
2. **Trade Recording**: Each leg generates two trades in `trades` table (BUY entry and SELL exit)
3. **Market Data**: Historical option chain data stored in `market_data`
4. **Risk Monitoring**: Risk metrics calculated and stored in `risk_metrics`
5. **Performance Summary**: Strategy performance aggregated in `strategy_performance`

## Common Queries

### Get Active Positions
```sql
SELECT * FROM positions WHERE status = 'OPEN';
```

### Get Position History
```sql
SELECT * FROM positions WHERE entry_timestamp >= CURRENT_DATE - INTERVAL '30 days';
```

### Calculate Performance
```sql
SELECT 
    COUNT(*) as total_trades,
    SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) as winning_trades,
    SUM(pnl) as total_pnl
FROM positions 
WHERE status = 'CLOSED';
```

### Get Daily P&L
```sql
SELECT 
    DATE(exit_timestamp) as date,
    SUM(pnl) as daily_pnl
FROM positions 
WHERE status = 'CLOSED'
GROUP BY DATE(exit_timestamp);
```

This schema supports comprehensive backtesting, real-time monitoring, and performance analysis of the delta neutral straddle strategy.