"""
Database Manager for Trading Bot - FIXED VERSION V2
PostgreSQL integration for transaction storage and analytics
FIXED: Position ID generation and position closing logic
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta
import json
import logging
import uuid
import time
import random
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages PostgreSQL database operations for the trading bot"""
    
    def __init__(self):
        self.connection_params = {
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': os.getenv('DB_PORT', '5432'),
            'database': os.getenv('DB_NAME', 'trading_bot'),
            'user': os.getenv('DB_USER', 'postgres'),
            'password': os.getenv('DB_PASSWORD', 'password')
        }
        self.connection = None
        self.connect()
    
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = psycopg2.connect(**self.connection_params)
            self.connection.autocommit = False
            logger.info("Database connected successfully")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            raise
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    def execute_query(self, query, params=None, fetch=False):
        """Execute SQL query with error handling"""
        try:
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                if fetch:
                    return cursor.fetchall()
                self.connection.commit()
                return cursor.rowcount
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Query execution failed: {e}")
            raise
    
    def create_tables(self):
        """Create all required database tables"""
        try:
            # Create positions table
            self.execute_query("""
                CREATE TABLE IF NOT EXISTS positions (
                    id SERIAL PRIMARY KEY,
                    position_id VARCHAR(50) UNIQUE NOT NULL,
                    strategy_name VARCHAR(100) NOT NULL DEFAULT 'delta_neutral_straddle',
                    symbol VARCHAR(20) NOT NULL,
                    strike_price DECIMAL(10,2) NOT NULL,
                    expiry_date DATE NOT NULL,
                    position_type VARCHAR(20) NOT NULL, -- 'LONG', 'SHORT'
                    option_type VARCHAR(10) NOT NULL, -- 'CALL', 'PUT'
                    instrument_token VARCHAR(80),
                    quantity INTEGER NOT NULL,
                    entry_price DECIMAL(10,4) NOT NULL,
                    entry_timestamp TIMESTAMP NOT NULL,
                    exit_price DECIMAL(10,4),
                    exit_timestamp TIMESTAMP,
                    exit_reason VARCHAR(50),
                    pnl DECIMAL(12,2),
                    status VARCHAR(20) NOT NULL DEFAULT 'OPEN', -- 'OPEN', 'CLOSED', 'CANCELLED'
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            self.execute_query("ALTER TABLE positions ADD COLUMN IF NOT EXISTS instrument_token VARCHAR(80)")
            
            # Create trades table (individual transactions)
            self.execute_query("""
                CREATE TABLE IF NOT EXISTS trades (
                    id SERIAL PRIMARY KEY,
                    position_id VARCHAR(50) REFERENCES positions(position_id),
                    trade_id VARCHAR(50) UNIQUE NOT NULL,
                    symbol VARCHAR(20) NOT NULL,
                    strike_price DECIMAL(10,2) NOT NULL,
                    expiry_date DATE NOT NULL,
                    transaction_type VARCHAR(10) NOT NULL, -- 'BUY', 'SELL'
                    option_type VARCHAR(10) NOT NULL, -- 'CALL', 'PUT'
                    instrument_token VARCHAR(80),
                    quantity INTEGER NOT NULL,
                    price DECIMAL(10,4) NOT NULL,
                    trade_timestamp TIMESTAMP NOT NULL,
                    order_id VARCHAR(50),
                    status VARCHAR(20) NOT NULL DEFAULT 'PENDING', -- 'PENDING', 'FILLED', 'CANCELLED', 'REJECTED'
                    commission DECIMAL(8,2) DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            self.execute_query("ALTER TABLE trades ADD COLUMN IF NOT EXISTS instrument_token VARCHAR(80)")
            
            # Create market_data table
            self.execute_query("""
                CREATE TABLE IF NOT EXISTS market_data (
                    id SERIAL PRIMARY KEY,
                    symbol VARCHAR(20) NOT NULL,
                    timestamp TIMESTAMP NOT NULL,
                    underlying_price DECIMAL(10,2),
                    call_price DECIMAL(10,4),
                    put_price DECIMAL(10,4),
                    call_ltp DECIMAL(10,4),
                    put_ltp DECIMAL(10,4),
                    call_iv DECIMAL(5,2),
                    put_iv DECIMAL(5,2),
                    call_delta DECIMAL(6,4),
                    put_delta DECIMAL(6,4),
                    call_bid_price DECIMAL(10,4),
                    call_ask_price DECIMAL(10,4),
                    put_bid_price DECIMAL(10,4),
                    put_ask_price DECIMAL(10,4),
                    call_volume INTEGER,
                    put_volume INTEGER,
                    call_oi INTEGER,
                    put_oi INTEGER,
                    call_instrument_token VARCHAR(80),
                    put_instrument_token VARCHAR(80),
                    strike_price DECIMAL(10,2),
                    expiry_date DATE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            self.execute_query("ALTER TABLE market_data ADD COLUMN IF NOT EXISTS call_ltp DECIMAL(10,4)")
            self.execute_query("ALTER TABLE market_data ADD COLUMN IF NOT EXISTS put_ltp DECIMAL(10,4)")
            self.execute_query("ALTER TABLE market_data ADD COLUMN IF NOT EXISTS call_bid_price DECIMAL(10,4)")
            self.execute_query("ALTER TABLE market_data ADD COLUMN IF NOT EXISTS call_ask_price DECIMAL(10,4)")
            self.execute_query("ALTER TABLE market_data ADD COLUMN IF NOT EXISTS put_bid_price DECIMAL(10,4)")
            self.execute_query("ALTER TABLE market_data ADD COLUMN IF NOT EXISTS put_ask_price DECIMAL(10,4)")
            self.execute_query("ALTER TABLE market_data ADD COLUMN IF NOT EXISTS call_instrument_token VARCHAR(80)")
            self.execute_query("ALTER TABLE market_data ADD COLUMN IF NOT EXISTS put_instrument_token VARCHAR(80)")
            
            # Create risk_metrics table
            self.execute_query("""
                CREATE TABLE IF NOT EXISTS risk_metrics (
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
                )
            """)
            
            # Create strategy_performance table
            self.execute_query("""
                CREATE TABLE IF NOT EXISTS strategy_performance (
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
                )
            """)
            
            # Create indexes for better performance
            self.execute_query("CREATE INDEX IF NOT EXISTS idx_positions_status ON positions(status)")
            self.execute_query("CREATE INDEX IF NOT EXISTS idx_positions_symbol ON positions(symbol)")
            self.execute_query("CREATE INDEX IF NOT EXISTS idx_positions_expiry ON positions(expiry_date)")
            self.execute_query("CREATE INDEX IF NOT EXISTS idx_trades_position_id ON trades(position_id)")
            self.execute_query("CREATE INDEX IF NOT EXISTS idx_trades_timestamp ON trades(trade_timestamp)")
            self.execute_query("CREATE INDEX IF NOT EXISTS idx_market_data_symbol ON market_data(symbol)")
            self.execute_query("CREATE INDEX IF NOT EXISTS idx_market_data_timestamp ON market_data(timestamp)")
            self.execute_query("CREATE INDEX IF NOT EXISTS idx_risk_metrics_timestamp ON risk_metrics(timestamp)")
            
            logger.info("Database tables created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            raise
    
    def insert_position(self, position_data):
        """Insert a new position into the database"""
        query = """
            INSERT INTO positions (
                position_id, strategy_name, symbol, strike_price, expiry_date,
                position_type, option_type, instrument_token, quantity, entry_price, entry_timestamp,
                status
            ) VALUES (
                %(position_id)s, %(strategy_name)s, %(symbol)s, %(strike_price)s,
                %(expiry_date)s, %(position_type)s, %(option_type)s, %(instrument_token)s,
                %(quantity)s,
                %(entry_price)s, %(entry_timestamp)s, %(status)s
            )
        """
        return self.execute_query(query, position_data)
    
    def update_position(self, position_id, update_data):
        """Update position with exit information"""
        query = """
            UPDATE positions SET
                exit_price = %(exit_price)s,
                exit_timestamp = %(exit_timestamp)s,
                exit_reason = %(exit_reason)s,
                pnl = %(pnl)s,
                status = %(status)s,
                updated_at = CURRENT_TIMESTAMP
            WHERE position_id = %(position_id)s
        """
        update_data['position_id'] = position_id
        return self.execute_query(query, update_data)
    
    def insert_trade(self, trade_data):
        """Insert a new trade into the database"""
        query = """
            INSERT INTO trades (
                position_id, trade_id, symbol, strike_price, expiry_date,
                transaction_type, option_type, instrument_token, quantity, price, trade_timestamp,
                order_id, status, commission
            ) VALUES (
                %(position_id)s, %(trade_id)s, %(symbol)s, %(strike_price)s,
                %(expiry_date)s, %(transaction_type)s, %(option_type)s, %(instrument_token)s,
                %(quantity)s,
                %(price)s, %(trade_timestamp)s, %(order_id)s, %(status)s, %(commission)s
            )
        """
        return self.execute_query(query, trade_data)
    
    def insert_market_data(self, market_data):
        """Insert market data snapshot"""
        query = """
            INSERT INTO market_data (
                symbol, timestamp, underlying_price, call_price, put_price,
                call_ltp, put_ltp, call_iv, put_iv, call_delta, put_delta,
                call_bid_price, call_ask_price, put_bid_price, put_ask_price,
                call_volume, put_volume,
                call_oi, put_oi, call_instrument_token, put_instrument_token,
                strike_price, expiry_date
            ) VALUES (
                %(symbol)s, %(timestamp)s, %(underlying_price)s, %(call_price)s,
                %(put_price)s, %(call_ltp)s, %(put_ltp)s, %(call_iv)s, %(put_iv)s, %(call_delta)s, %(put_delta)s,
                %(call_bid_price)s, %(call_ask_price)s, %(put_bid_price)s, %(put_ask_price)s,
                %(call_volume)s, %(put_volume)s, %(call_oi)s, %(put_oi)s,
                %(call_instrument_token)s, %(put_instrument_token)s,
                %(strike_price)s, %(expiry_date)s
            )
        """
        return self.execute_query(query, market_data)
    
    def insert_risk_metrics(self, risk_data):
        """Insert risk metrics snapshot"""
        query = """
            INSERT INTO risk_metrics (
                timestamp, portfolio_value, total_pnl, daily_pnl, max_drawdown,
                portfolio_delta, portfolio_gamma, portfolio_theta, portfolio_vega,
                positions_count, active_strategies
            ) VALUES (
                %(timestamp)s, %(portfolio_value)s, %(total_pnl)s, %(daily_pnl)s,
                %(max_drawdown)s, %(portfolio_delta)s, %(portfolio_gamma)s,
                %(portfolio_theta)s, %(portfolio_vega)s, %(positions_count)s,
                %(active_strategies)s
            )
        """
        return self.execute_query(query, risk_data)
    
    def get_open_positions(self):
        """Get all open positions"""
        query = """
            SELECT * FROM positions WHERE status = 'OPEN' ORDER BY entry_timestamp
        """
        return self.execute_query(query, fetch=True)
    
    def get_position_history(self, days=30):
        """Get position history for specified days"""
        query = """
            SELECT * FROM positions 
            WHERE entry_timestamp >= CURRENT_DATE - INTERVAL '%s days'
            ORDER BY entry_timestamp DESC
        """ % days
        return self.execute_query(query, fetch=True)
    
    def get_trade_history(self, days=30):
        """Get trade history for specified days"""
        query = """
            SELECT * FROM trades 
            WHERE trade_timestamp >= CURRENT_DATE - INTERVAL '%s days'
            ORDER BY trade_timestamp DESC
        """ % days
        return self.execute_query(query, fetch=True)
    
    def get_performance_summary(self, days=30):
        """Get performance summary for specified period"""
        query = """
            SELECT 
                COUNT(*) as total_trades,
                SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) as winning_trades,
                SUM(CASE WHEN pnl <= 0 THEN 1 ELSE 0 END) as losing_trades,
                AVG(CASE WHEN pnl > 0 THEN pnl END) as avg_win,
                AVG(CASE WHEN pnl <= 0 THEN pnl END) as avg_loss,
                SUM(pnl) as total_pnl,
                MAX(pnl) as max_win,
                MIN(pnl) as max_loss
            FROM positions 
            WHERE status = 'CLOSED' 
            AND exit_timestamp >= CURRENT_DATE - INTERVAL '%s days'
        """ % days
        
        result = self.execute_query(query, fetch=True)
        if result:
            row = result[0]
            total_trades = row['total_trades'] or 0
            winning_trades = row['winning_trades'] or 0
            
            win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
            
            return {
                'total_trades': total_trades,
                'winning_trades': winning_trades,
                'losing_trades': row['losing_trades'] or 0,
                'win_rate': round(win_rate, 2),
                'avg_win': round(row['avg_win'] or 0, 2),
                'avg_loss': round(row['avg_loss'] or 0, 2),
                'total_pnl': round(row['total_pnl'] or 0, 2),
                'max_win': round(row['max_win'] or 0, 2),
                'max_loss': round(row['max_loss'] or 0, 2)
            }
        return {}
    
    def get_daily_pnl(self, days=30):
        """Get daily P&L for the specified period"""
        query = """
            SELECT 
                DATE(exit_timestamp) as trade_date,
                SUM(pnl) as daily_pnl,
                COUNT(*) as trades_count
            FROM positions 
            WHERE status = 'CLOSED' 
            AND exit_timestamp >= CURRENT_DATE - INTERVAL '%s days'
            GROUP BY DATE(exit_timestamp)
            ORDER BY trade_date DESC
        """ % days
        return self.execute_query(query, fetch=True)
    
    def get_risk_metrics_history(self, days=7):
        """Get risk metrics history"""
        query = """
            SELECT * FROM risk_metrics 
            WHERE timestamp >= CURRENT_DATE - INTERVAL '%s days'
            ORDER BY timestamp DESC
        """ % days
        return self.execute_query(query, fetch=True)
    
    def calculate_max_drawdown(self, days=30):
        """Calculate maximum drawdown from database"""
        query = """
            WITH daily_pnl AS (
                SELECT 
                    DATE(exit_timestamp) as trade_date,
                    SUM(pnl) as daily_pnl
                FROM positions 
                WHERE status = 'CLOSED' 
                AND exit_timestamp >= CURRENT_DATE - INTERVAL '%s days'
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
                MIN((cumulative_pnl - peak) / peak * 100) as max_drawdown_percent
            FROM peak_values
        """ % days
        
        result = self.execute_query(query, fetch=True)
        return round(result[0]['max_drawdown_percent'] or 0, 2) if result else 0


class PositionManager:
    """Manages position operations with database integration"""
    
    def __init__(self, db_manager):
        self.db = db_manager
    
    def generate_unique_position_id(self):
        """Generate a truly unique position ID using UUID and timestamp"""
        # Use UUID4 for uniqueness + timestamp for ordering
        uuid_part = str(uuid.uuid4()).replace('-', '')[:8]  # First 8 chars of UUID
        timestamp_part = int(time.time() * 1000000)  # Microseconds for extra uniqueness
        random_part = random.randint(100, 999)  # Additional random component
        return f"STR_{timestamp_part}_{uuid_part}_{random_part}"
    
    def create_straddle_position(self, straddle_data, lots=1):
        """Create a new straddle position in database with improved unique ID generation"""
        max_retries = 5
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                # Generate unique position ID
                position_id = self.generate_unique_position_id()
                
                # Create call position
                call_data = {
                    'position_id': f"{position_id}_CALL",
                    'strategy_name': 'delta_neutral_straddle',
                    'symbol': 'NIFTY',
                    'strike_price': float(straddle_data['strike']),
                    'expiry_date': straddle_data['expiry'],
                    'position_type': 'LONG',
                    'option_type': 'CALL',
                    'instrument_token': straddle_data['call_option'].get('call_instrument_token'),
                    'quantity': lots * 75,  # Nifty lot size
                    'entry_price': float(straddle_data['call_option']['call_price']),
                    'entry_timestamp': datetime.now(),
                    'status': 'OPEN'
                }
                
                # Create put position
                put_data = {
                    'position_id': f"{position_id}_PUT",
                    'strategy_name': 'delta_neutral_straddle',
                    'symbol': 'NIFTY',
                    'strike_price': float(straddle_data['strike']),
                    'expiry_date': straddle_data['expiry'],
                    'position_type': 'LONG',
                    'option_type': 'PUT',
                    'instrument_token': straddle_data['put_option'].get('put_instrument_token'),
                    'quantity': lots * 75,
                    'entry_price': float(straddle_data['put_option']['put_price']),
                    'entry_timestamp': datetime.now(),
                    'status': 'OPEN'
                }
                
                # Insert into database
                self.db.insert_position(call_data)
                self.db.insert_position(put_data)
                
                logger.info(f"Created straddle position: {position_id}")
                return position_id
                
            except psycopg2.IntegrityError as e:
                if "duplicate key value violates unique constraint" in str(e):
                    retry_count += 1
                    logger.warning(f"Position ID collision (attempt {retry_count}/{max_retries}), retrying...")
                    time.sleep(0.001)  # Small delay before retry
                    continue
                else:
                    logger.error(f"Database integrity error: {e}")
                    raise
            except Exception as e:
                logger.error(f"Failed to create straddle position: {e}")
                raise
        
        # If we get here, all retries failed
        raise Exception(f"Failed to create straddle position after {max_retries} attempts")
    
    def close_straddle_position(self, position_id, exit_data):
        """Close a straddle position with improved error handling"""
        try:
            # Close call position
            call_exit_data = {
                'exit_price': float(exit_data['call_price']),
                'exit_timestamp': datetime.now(),
                'exit_reason': exit_data['reason'],
                'pnl': float(exit_data['call_pnl']),
                'status': 'CLOSED'
            }
            
            # Close put position
            put_exit_data = {
                'exit_price': float(exit_data['put_price']),
                'exit_timestamp': datetime.now(),
                'exit_reason': exit_data['reason'],
                'pnl': float(exit_data['put_pnl']),
                'status': 'CLOSED'
            }
            
            # Update database with error handling
            try:
                self.db.update_position(f"{position_id}_CALL", call_exit_data)
                self.db.update_position(f"{position_id}_PUT", put_exit_data)
                logger.info(f"Closed straddle position: {position_id}")
            except Exception as e:
                logger.error(f"Failed to update position {position_id}: {e}")
                # Try to get more details about the position
                try:
                    open_positions = self.db.get_open_positions()
                    position_exists = any(p['position_id'] in [f"{position_id}_CALL", f"{position_id}_PUT"] for p in open_positions)
                    if not position_exists:
                        logger.warning(f"Position {position_id} may have already been closed or doesn't exist")
                    else:
                        logger.error(f"Position {position_id} exists but update failed")
                except Exception as detail_error:
                    logger.error(f"Error checking position status: {detail_error}")
                raise
            
        except Exception as e:
            logger.error(f"Failed to close straddle position: {e}")
            raise
    
    def get_active_straddles(self):
        """Get all active straddle positions"""
        try:
            query = """
                SELECT 
                    LEFT(position_id, LENGTH(position_id) - 5) as straddle_id,
                    position_id,
                    option_type,
                    strike_price,
                    entry_price,
                    entry_timestamp,
                    quantity
                FROM positions 
                WHERE status = 'OPEN' 
                AND strategy_name = 'delta_neutral_straddle'
                ORDER BY entry_timestamp
            """
            
            results = self.db.execute_query(query, fetch=True)
            
            # Group by straddle ID
            straddles = {}
            for row in results:
                straddle_id = row['straddle_id']
                if straddle_id not in straddles:
                    straddles[straddle_id] = {
                        'straddle_id': straddle_id,
                        'strike_price': float(row['strike_price']),
                        'entry_timestamp': row['entry_timestamp'],
                        'call_position': None,
                        'put_position': None
                    }
                
                if row['option_type'] == 'CALL':
                    straddles[straddle_id]['call_position'] = row
                else:
                    straddles[straddle_id]['put_position'] = row
            
            return list(straddles.values())
            
        except Exception as e:
            logger.error(f"Failed to get active straddles: {e}")
            return []


# Example usage and testing
if __name__ == "__main__":
    # Initialize database manager
    db = DatabaseManager()
    
    try:
        # Create tables
        db.create_tables()
        
        # Test position manager
        position_manager = PositionManager(db)
        
        # Test creating a straddle position
        straddle_data = {
            'strike': 25800,
            'expiry': '2026-01-29',
            'call_option': {'call_price': 651.54},
            'put_option': {'put_price': 527.73}
        }
        
        position_id = position_manager.create_straddle_position(straddle_data)
        print(f"Created position: {position_id}")
        
        # Get active positions
        active_straddles = position_manager.get_active_straddles()
        print(f"Active straddles: {len(active_straddles)}")
        
        # Test closing position
        exit_data = {
            'call_price': 680.00,
            'put_price': 550.00,
            'reason': 'TEST_EXIT',
            'call_pnl': 28.46 * 75,
            'put_pnl': 22.27 * 75
        }
        
        position_manager.close_straddle_position(position_id, exit_data)
        print(f"Closed position: {position_id}")
        
        # Get performance summary
        performance = db.get_performance_summary(30)
        print(f"Performance summary: {performance}")
        
    finally:
        db.close()
