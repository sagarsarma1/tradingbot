# Database Connection Troubleshooting

## Issue Identified
```
ERROR: connection to server at "localhost" (::1), port 5432 failed: 
FATAL: password authentication failed for user "postgres"
```

## Root Cause
The script is trying to connect as user "postgres" but your `.env` file specifies:
- `DB_USER=trading_bot_user`
- `DB_PASSWORD=trading123`

## Step-by-Step Resolution

### 1. Check if PostgreSQL is Running
```bash
# Check if PostgreSQL service is running
sc query postgresql-x64-14

# Or check using tasklist
tasklist | findstr postgres
```

### 2. Start PostgreSQL Service
```bash
# Start PostgreSQL service (run as Administrator)
net start postgresql-x64-14

# Or if using a different version
net start postgresql-x64-15
```

### 3. Verify Database Connection with Correct Credentials
```bash
# Test connection with your actual credentials from .env
psql -h localhost -p 5432 -U trading_bot_user -d trading_bot

# When prompted, enter password: trading123
```

### 4. Alternative: Connect as Admin User
```bash
# If the above fails, try with admin credentials
psql -h localhost -p 5432 -U postgres

# When prompted, enter password: 12qwAS12$
```

### 5. Check Database Existence
```sql
-- Once connected, check if database exists
\l

-- If trading_bot database doesn't exist, create it
CREATE DATABASE trading_bot;

-- Create user if doesn't exist
CREATE USER trading_bot_user WITH PASSWORD 'trading123';

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE trading_bot TO trading_bot_user;
```

### 6. Test Connection from Python
```python
import psycopg2

# Test connection with correct credentials
try:
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        database="trading_bot",
        user="trading_bot_user",
        password="trading123"
    )
    print("✅ Database connection successful!")
    conn.close()
except Exception as e:
    print(f"❌ Connection failed: {e}")
```

## Database Setup (If Never Done)

If the database was never set up, run one of the archived setup scripts:

```bash
# Use the archived setup script
python src/archive/setup_scripts/complete_db_setup.py

# Or manual setup
python src/archive/setup_scripts/manual_db_setup.py
```

## Alternative: Schema Review Without Database Connection

Since the database connection is failing, you can still review the schema structure from the source code:

### Option 1: Review Database Manager Source
```bash
# The database schema is defined in database_manager_fixed_v2.py
# Lines 66-192 contain the CREATE TABLE statements
```

### Option 2: Run Schema Analysis Script
```bash
# Create a script to extract schema from source code
python -c "
import re
with open('database_manager_fixed_v2.py', 'r') as f:
    content = f.read()

# Extract CREATE TABLE statements
tables = re.findall(r'CREATE TABLE.*?;', content, re.DOTALL)
for i, table in enumerate(tables, 1):
    print(f'=== TABLE {i} ===')
    print(table)
    print()
"
```

## Quick Schema Summary (From Source Code)

Based on the database manager source code, your database should have these tables:

### 1. positions
```sql
CREATE TABLE positions (
    id SERIAL PRIMARY KEY,
    position_id VARCHAR(50) UNIQUE NOT NULL,
    strategy_name VARCHAR(100) NOT NULL DEFAULT 'delta_neutral_straddle',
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

### 2. trades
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

### 3. market_data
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

### 4. risk_metrics
```sql
CREATE TABLE risk_metrics (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP NOT NULL,
    portfolio_value DECIMAL(15,2),
    total_pnl DECIMAL(12,2),
    daily_pnl DECIMAL(12,2),
    max_drawdown DECIMAL(5,2),
    portfolio_delta DECIMAL(8,4),
    portfolio_gamma DECIMAL(8,4),
    portfolio_theta DECIMAL(8,4),
    portfolio_vega DECIMAL(8,4),
    positions_count INTEGER,
    active_strategies TEXT[],
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 5. strategy_performance
```sql
CREATE TABLE strategy_performance (
    id SERIAL PRIMARY KEY,
    strategy_name VARCHAR(100) NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    total_trades INTEGER,
    winning_trades INTEGER,
    losing_trades INTEGER,
    win_rate DECIMAL(5,2),
    total_pnl DECIMAL(12,2),
    avg_win DECIMAL(8,2),
    avg_loss DECIMAL(8,2),
    profit_factor DECIMAL(5,2),
    max_drawdown DECIMAL(5,2),
    sharpe_ratio DECIMAL(5,2),
    total_return DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Next Steps

1. **Start PostgreSQL Service**: Use the `net start` command above
2. **Test Connection**: Use the `psql` command with your actual credentials
3. **Set Up Database**: If database doesn't exist,
4. ** run the setup scriptsCreate Tables**: The application will create tables automatically on first run
5. **Retry Review**: Once database is accessible, run the review script again

## If Database Setup Fails

If you're still having issues, you can:
1. Check the archived setup scripts in `src/archive/setup_scripts/`
2. Review the PostgreSQL installation guide in the archived files
3. Manually create the database using pgAdmin or psql commands

The schema structure above shows exactly what your database should contain once it's properly set up.