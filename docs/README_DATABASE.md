# Enhanced Trading Bot with PostgreSQL Database

This enhanced version of the Delta Neutral Straddle Trading Bot includes comprehensive PostgreSQL database integration for transaction storage, analytics, and performance tracking.

## 🗄️ Database Features

### Transaction Storage
- **Positions**: All trading positions with entry/exit details
- **Trades**: Individual trade records with timestamps
- **Market Data**: Historical option chain snapshots
- **Risk Metrics**: Portfolio risk monitoring data
- **Strategy Performance**: Performance analytics by strategy

### Analytics Capabilities
- **Performance Reports**: Comprehensive trading performance analysis
- **Risk Analysis**: VaR, drawdown, volatility metrics
- **Strategy Analytics**: Per-strategy performance breakdown
- **Market Analysis**: IV analysis and market condition tracking
- **Export Functions**: Data export for external analysis

## 📁 Database Files

### Core Database Components
- [`database_manager.py`](src/database_manager.py) - Database operations and ORM
- [`analytics_engine.py`](src/analytics_engine.py) - Advanced analytics engine
- [`enhanced_trading_bot_with_db.py`](src/enhanced_trading_bot_with_db.py) - Main bot with DB integration
- [`database_setup.py`](src/database_setup.py) - Database initialization script

### Database Schema

#### Tables Created:
1. **positions** - Trading positions (calls and puts)
2. **trades** - Individual trade transactions
3. **market_data** - Historical market data snapshots
4. **risk_metrics** - Portfolio risk monitoring
5. **strategy_performance** - Strategy performance summaries

## 🚀 Quick Start

### 1. Database Setup

```bash
# Install PostgreSQL (if not already installed)
# Ubuntu/Debian: sudo apt-get install postgresql postgresql-contrib
# macOS: brew install postgresql
# Windows: Download from postgresql.org

# Run database setup
cd src
python database_setup.py
```

### 2. Configure Environment

Update your `.env` file with database credentials:

```env
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=trading_bot
DB_USER=trading_bot_user
DB_PASSWORD=secure_password

# Trading Bot Configuration
USE_SANDBOX=TRUE
UPSTOX_SANDBOX_TOKEN=your_sandbox_token_here
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Enhanced Trading Bot

```bash
python enhanced_trading_bot_with_db.py
```

## 📊 Analytics Features

### Portfolio Overview
```python
from analytics_engine import AnalyticsEngine

analytics = AnalyticsEngine()
overview = analytics.get_portfolio_overview(30)

print(f"Total Trades: {overview['performance_summary']['total_trades']}")
print(f"Win Rate: {overview['performance_summary']['win_rate']}%")
print(f"Total P&L: Rs {overview['performance_summary']['total_pnl']}")
```

### Strategy Performance
```python
strategy_perf = analytics.get_strategy_performance('delta_neutral_straddle', 30)

print(f"Strategy: {strategy_perf['strategy_name']}")
print(f"Total Trades: {strategy_perf['total_trades']}")
print(f"Profit Factor: {strategy_perf['profit_factor']}")
```

### Risk Analysis
```python
risk_analysis = analytics.get_risk_analysis(30)

print(f"Max Drawdown: {risk_analysis['max_drawdown']}%")
print(f"Sharpe Ratio: {risk_analysis['sharpe_ratio']}")
print(f"VaR (95%): {risk_analysis['var_95']}%")
```

### Performance Report
```python
report = analytics.generate_performance_report(30)

# Save report to file
import json
with open('performance_report.json', 'w') as f:
    json.dump(report, f, indent=2, default=str)
```

## 🔍 Database Queries

### Get Open Positions
```python
from database_manager import DatabaseManager

db = DatabaseManager()
open_positions = db.get_open_positions()

for position in open_positions:
    print(f"Position: {position['position_id']}")
    print(f"Symbol: {position['symbol']}")
    print(f"Strike: {position['strike_price']}")
    print(f"Status: {position['status']}")
```

### Get Trade History
```python
trade_history = db.get_trade_history(30)

for trade in trade_history:
    print(f"Trade: {trade['trade_id']}")
    print(f"Symbol: {trade['symbol']}")
    print(f"Price: {trade['price']}")
    print(f"Timestamp: {trade['trade_timestamp']}")
```

### Performance Summary
```python
performance = db.get_performance_summary(30)

print(f"Total Trades: {performance['total_trades']}")
print(f"Winning Trades: {performance['winning_trades']}")
print(f"Win Rate: {performance['win_rate']}%")
print(f"Total P&L: Rs {performance['total_pnl']}")
```

## 📈 Advanced Analytics

### Daily P&L Analysis
```python
daily_pnl = db.get_daily_pnl(30)

for day in daily_pnl:
    print(f"Date: {day['trade_date']}")
    print(f"Daily P&L: Rs {day['daily_pnl']}")
    print(f"Trades: {day['trades_count']}")
```

### Risk Metrics History
```python
risk_history = db.get_risk_metrics_history(7)

for metric in risk_history:
    print(f"Timestamp: {metric['timestamp']}")
    print(f"Portfolio Value: Rs {metric['portfolio_value']}")
    print(f"Portfolio Delta: {metric['portfolio_delta']}")
```

### Export Trade Data
```python
# Export as JSON
trade_data = analytics.export_trade_data(30, 'json')

# Export as CSV (returns CSV string)
csv_data = analytics.export_trade_data(30, 'csv')

# Save to file
with open('trade_data.json', 'w') as f:
    f.write(trade_data)
```

## 🏗️ Database Schema Details

### Positions Table
```sql
CREATE TABLE positions (
    id SERIAL PRIMARY KEY,
    position_id VARCHAR(50) UNIQUE NOT NULL,
    strategy_name VARCHAR(100) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    strike_price DECIMAL(10,2) NOT NULL,
    expiry_date DATE NOT NULL,
    position_type VARCHAR(20) NOT NULL,
    option_type VARCHAR(10) NOT NULL,
    quantity INTEGER NOT NULL,
    entry_price DECIMAL(10,4) NOT NULL,
    entry_timestamp TIMESTAMP NOT NULL,
    exit_price DECIMAL(10,4),
    exit_timestamp TIMESTAMP,
    exit_reason VARCHAR(50),
    pnl DECIMAL(12,2),
    status VARCHAR(20) NOT NULL DEFAULT 'OPEN',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Trades Table
```sql
CREATE TABLE trades (
    id SERIAL PRIMARY KEY,
    position_id VARCHAR(50) REFERENCES positions(position_id),
    trade_id VARCHAR(50) UNIQUE NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    strike_price DECIMAL(10,2) NOT NULL,
    expiry_date DATE NOT NULL,
    transaction_type VARCHAR(10) NOT NULL,
    option_type VARCHAR(10) NOT NULL,
    quantity INTEGER NOT NULL,
    price DECIMAL(10,4) NOT NULL,
    trade_timestamp TIMESTAMP NOT NULL,
    order_id VARCHAR(50),
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    commission DECIMAL(8,2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Market Data Table
```sql
CREATE TABLE market_data (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    underlying_price DECIMAL(10,2),
    call_price DECIMAL(10,4),
    put_price DECIMAL(10,4),
    call_iv DECIMAL(5,2),
    put_iv DECIMAL(5,2),
    call_delta DECIMAL(6,4),
    put_delta DECIMAL(6,4),
    call_volume INTEGER,
    put_volume INTEGER,
    call_oi INTEGER,
    put_oi INTEGER,
    strike_price DECIMAL(10,2),
    expiry_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🔧 Configuration

### Environment Variables
```env
# Database Configuration
DB_HOST=localhost              # Database host
DB_PORT=5432                   # Database port
DB_NAME=trading_bot           # Database name
DB_USER=trading_bot_user      # Database user
DB_PASSWORD=secure_password   # Database password

# Admin credentials (for setup only)
DB_ADMIN_USER=postgres        # Admin user
DB_ADMIN_PASSWORD=password    # Admin password
```

### Risk Parameters
```python
risk_params = {
    'max_delta_deviation': 0.15,        # 15% delta deviation threshold
    'price_move_threshold': 0.01,       # 1% price movement threshold
    'min_liquidity_threshold': 1000,    # Minimum OI requirement
    'iv_spread_threshold': 0.05,        # 5% IV spread threshold
    'monitoring_interval': 180,         # 3 minutes monitoring interval
    'max_positions': 5,                 # Maximum concurrent positions
    'max_capital_allocation': 0.3,      # 30% capital allocation per strategy
}
```

## 📊 Performance Metrics

### Calculated Metrics
- **Total Return**: Overall portfolio return percentage
- **Sharpe Ratio**: Risk-adjusted return measure
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Win Rate**: Percentage of profitable trades
- **Profit Factor**: Gross profit / Gross loss ratio
- **Value at Risk (VaR)**: Potential loss at given confidence level
- **Volatility**: Standard deviation of returns

### Strategy Analytics
- **Per-strategy performance breakdown**
- **Strike price analysis**
- **Exit reason analysis**
- **Duration analysis**
- **Monthly performance trends**

## 🚨 Monitoring and Alerts

### Risk Monitoring
- Real-time delta monitoring
- Price movement tracking
- Liquidity checks
- IV spread monitoring
- Position size limits

### Database Monitoring
- Connection health checks
- Query performance monitoring
- Storage usage tracking
- Backup verification

## 🔒 Security Considerations

### Database Security
- Use strong passwords
- Limit database user privileges
- Enable SSL connections
- Regular security updates
- Access logging

### Application Security
- Environment variable protection
- API key encryption
- Secure credential storage
- Audit trail maintenance

## 📝 Logging

### Database Operations
- All position changes logged
- Trade execution records
- Risk metric snapshots
- Performance calculations

### Application Logs
- Trading decisions
- Risk threshold breaches
- Database errors
- Performance metrics

## 🛠️ Troubleshooting

### Common Issues

#### Database Connection Failed
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Check port availability
netstat -an | grep 5432

# Test connection
psql -h localhost -p 5432 -U trading_bot_user -d trading_bot
```

#### Permission Errors
```sql
-- Grant necessary permissions
GRANT ALL PRIVILEGES ON DATABASE trading_bot TO trading_bot_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO trading_bot_user;
```

#### Missing Dependencies
```bash
pip install psycopg2-binary pandas numpy matplotlib
```

### Performance Optimization

#### Database Indexes
```sql
-- Already created in setup script
CREATE INDEX idx_positions_status ON positions(status);
CREATE INDEX idx_positions_symbol ON positions(symbol);
CREATE INDEX idx_trades_timestamp ON trades(trade_timestamp);
```

#### Query Optimization
- Use prepared statements
- Implement connection pooling
- Monitor slow queries
- Regular VACUUM and ANALYZE

## 📚 Additional Resources

### PostgreSQL Documentation
- [PostgreSQL Official Docs](https://www.postgresql.org/docs/)
- [psycopg2 Documentation](https://www.psycopg2.org/docs/)

### Trading Bot Components
- [Original Trading Bot](src/delta_neutral_straddle_bot.py)
- [Market Data Manager](src/market_data_manager.py)
- [Analytics Engine](src/analytics_engine.py)

### Performance Analysis
- [Backtest Engine](src/backtest_engine.py)
- [Simple Demo](src/simple_bot_demo.py)

## 🎯 Next Steps

1. **Set up PostgreSQL database**
2. **Configure environment variables**
3. **Run database setup script**
4. **Test database connection**
5. **Deploy enhanced trading bot**
6. **Monitor performance analytics**
7. **Optimize based on data insights**

The database integration provides a solid foundation for professional-grade trading analytics and performance tracking!