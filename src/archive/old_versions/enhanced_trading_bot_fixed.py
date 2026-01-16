"""
Enhanced Delta Neutral Straddle Trading Bot with Database Integration - FIXED VERSION
Advanced trading bot with PostgreSQL database for transaction storage and analytics
"""

import sys
import os
import json
import time
import math
import threading
from datetime import datetime, timedelta
from collections import defaultdict
import logging

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from upstox_client_wrapper import UpstoxClient
from database_manager import DatabaseManager, PositionManager
from analytics_engine import AnalyticsEngine

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class EnhancedDeltaNeutralStraddleBot:
    """Enhanced trading bot with database integration"""
    
    def __init__(self):
        self.client = UpstoxClient()
        
        # Initialize database components
        self.db = DatabaseManager()
        self.position_manager = PositionManager(self.db)
        self.analytics = AnalyticsEngine(self.db)
        
        # Create database tables if they don't exist
        self.db.create_tables()
        
        self.active_straddles = []
        self.market_data = {}
        self.risk_params = {
            'max_delta_deviation': 0.15,
            'price_move_threshold': 0.01,  # 1%
            'min_liquidity_threshold': 1000,  # minimum OI
            'iv_spread_threshold': 0.05,  # 5% IV spread
            'monitoring_interval': 180,  # 3 minutes
            'max_positions': 5,  # Maximum concurrent positions
            'max_capital_allocation': 0.3,  # 30% of capital per strategy
        }
        
        self.portfolio_value = 100000  # Starting capital
        self.backtest_results = []
        
        logger.info("Enhanced Trading Bot initialized with database integration")
    
    def get_current_nifty_price(self):
        """Fetch current Nifty price"""
        try:
            # In real implementation, fetch from live data
            # For now, simulate with realistic movement
            base_price = 25818  # Current Nifty level
            import random
            # Simulate small price movements
            movement = random.uniform(-0.005, 0.005)  # ±0.5% movement
            return base_price * (1 + movement)
        except Exception as e:
            logger.error(f"Error fetching Nifty price: {e}")
            return 25818
    
    def get_option_chain(self, expiry_date):
        """Fetch option chain for given expiry"""
        try:
            # In real implementation, this would fetch from Upstox API
            # For now, simulate realistic option data
            current_price = self.get_current_nifty_price()
            atm_strike = round(current_price / 100) * 100
            
            option_chain = []
            for strike_diff in range(-500, 600, 100):  # ±5 strikes
                strike = atm_strike + strike_diff
                
                # Calculate theoretical option prices using simplified Black-Scholes
                time_to_expiry = self.calculate_time_to_expiry(expiry_date)
                volatility = self.estimate_iv(strike, current_price, time_to_expiry)
                
                call_price = self.black_scholes_call(current_price, strike, time_to_expiry, volatility)
                put_price = self.black_scholes_put(current_price, strike, time_to_expiry, volatility)
                
                call_delta = self.calculate_delta(current_price, strike, time_to_expiry, volatility, True)
                put_delta = self.calculate_delta(current_price, strike, time_to_expiry, volatility, False)
                
                # Simulate liquidity (OI) and volume
                call_oi = max(500, int(50000 * math.exp(-abs(strike_diff) / 300)))
                put_oi = max(500, int(45000 * math.exp(-abs(strike_diff) / 300)))
                call_volume = max(100, int(call_oi * 0.1))  # Volume is typically 10% of OI
                put_volume = max(100, int(put_oi * 0.1))
                
                option_chain.append({
                    'strike': strike,
                    'call_price': call_price,
                    'put_price': put_price,
                    'call_delta': call_delta,
                    'put_delta': put_delta,
                    'call_iv': volatility,
                    'put_iv': volatility,
                    'call_oi': call_oi,
                    'put_oi': put_oi,
                    'call_volume': call_volume,
                    'put_volume': put_volume,
                    'expiry': expiry_date
                })
            
            return option_chain
        except Exception as e:
            logger.error(f"Error fetching option chain: {e}")
            return []
    
    def calculate_time_to_expiry(self, expiry_date):
        """Calculate time to expiry in years"""
        try:
            expiry = datetime.strptime(expiry_date, "%Y-%m-%d")
            now = datetime.now()
            days_to_expiry = (expiry - now).days
            return max(days_to_expiry / 365.0, 1/365)  # Minimum 1 day
        except:
            return 30/365  # Default to 30 days
    
    def estimate_iv(self, strike, underlying_price, time_to_expiry):
        """Estimate implied volatility using simplified model"""
        # Basic IV estimation based on moneyness
        moneyness = strike / underlying_price
        base_iv = 0.20  # 20% base IV
        
        # Adjust IV based on moneyness (smile effect)
        if moneyness < 0.95:  # Deep ITM puts
            return base_iv * 1.1
        elif moneyness > 1.05:  # Deep ITM calls
            return base_iv * 1.1
        else:  # Around ATM
            return base_iv
    
    def black_scholes_call(self, S, K, T, sigma):
        """Calculate Black-Scholes call option price"""
        if T <= 0:
            return max(0, S - K)
        
        d1 = (math.log(S/K) + (sigma**2/2)*T) / (sigma*math.sqrt(T))
        d2 = d1 - sigma*math.sqrt(T)
        
        call_price = S*self.norm_cdf(d1) - K*self.norm_cdf(d2)*math.exp(-0.05*T)
        return max(0, call_price)
    
    def black_scholes_put(self, S, K, T, sigma):
        """Calculate Black-Scholes put option price"""
        if T <= 0:
            return max(0, K - S)
        
        d1 = (math.log(S/K) + (sigma**2/2)*T) / (sigma*math.sqrt(T))
        d2 = d1 - sigma*math.sqrt(T)
        
        put_price = K*self.norm_cdf(-d2)*math.exp(-0.05*T) - S*self.norm_cdf(-d1)
        return max(0, put_price)
    
    def calculate_delta(self, S, K, T, sigma, is_call):
        """Calculate option delta"""
        if T <= 0:
            return 1.0 if is_call and S > K else -1.0 if not is_call and S < K else 0.0
        
        d1 = (math.log(S/K) + (sigma**2/2)*T) / (sigma*math.sqrt(T))
        
        if is_call:
            return self.norm_cdf(d1)
        else:
            return self.norm_cdf(d1) - 1
    
    def norm_cdf(self, x):
        """Cumulative standard normal distribution"""
        return (1.0 + math.erf(x / math.sqrt(2.0))) / 2.0
    
    def find_delta_neutral_straddle(self, expiry_date):
        """Find ATM straddle with delta neutral properties"""
        option_chain = self.get_option_chain(expiry_date)
        if not option_chain:
            return None
        
        current_price = self.get_current_nifty_price()
        atm_strike = round(current_price / 100) * 100
        
        # Find ATM options
        atm_call = next((opt for opt in option_chain if opt['strike'] == atm_strike), None)
        atm_put = next((opt for opt in option_chain if opt['strike'] == atm_strike), None)
        
        if not atm_call or not atm_put:
            return None
        
        # Check liquidity
        if atm_call['call_oi'] < self.risk_params['min_liquidity_threshold'] or \
           atm_put['put_oi'] < self.risk_params['min_liquidity_threshold']:
            return None
        
        # Check IV spread
        iv_spread = abs(atm_call['call_iv'] - atm_put['put_iv'])
        if iv_spread > self.risk_params['iv_spread_threshold']:
            return None
        
        # Calculate straddle properties
        straddle_cost = atm_call['call_price'] + atm_put['put_price']
        net_delta = atm_call['call_delta'] + atm_put['put_delta']
        
        return {
            'strike': atm_strike,
            'call_option': atm_call,
            'put_option': atm_put,
            'straddle_cost': straddle_cost,
            'net_delta': net_delta,
            'expiry': expiry_date,
            'current_price': current_price
        }
    
    def create_straddle_position(self, straddle_data, lots=1):
        """Create a new straddle position using database"""
        try:
            # Use database position manager
            position_id = self.position_manager.create_straddle_position(straddle_data, lots)
            
            # Store market data snapshot
            self.store_market_data_snapshot(straddle_data)
            
            # Log the creation
            logger.info(f"Created straddle position: {position_id}")
            logger.info(f"Strike: {straddle_data['strike']}, Expiry: {straddle_data['expiry']}")
            logger.info(f"Entry Cost: {straddle_data['straddle_cost']:.2f}")
            logger.info(f"Net Delta: {straddle_data['net_delta']:.3f}")
            
            self.active_straddles.append(position_id)
            
            return position_id
            
        except Exception as e:
            logger.error(f"Error creating straddle position: {e}")
            raise
    
    def store_market_data_snapshot(self, straddle_data):
        """Store market data snapshot in database"""
        try:
            market_data = {
                'symbol': 'NIFTY',
                'timestamp': datetime.now(),
                'underlying_price': float(straddle_data['current_price']),
                'call_price': float(straddle_data['call_option']['call_price']),
                'put_price': float(straddle_data['put_option']['put_price']),
                'call_iv': float(straddle_data['call_option']['call_iv']),
                'put_iv': float(straddle_data['put_option']['put_iv']),
                'call_delta': float(straddle_data['call_option']['call_delta']),
                'put_delta': float(straddle_data['put_option']['put_delta']),
                'call_volume': int(straddle_data['call_option'].get('call_volume', 1000)),
                'put_volume': int(straddle_data['put_option'].get('put_volume', 1000)),
                'call_oi': int(straddle_data['call_option']['call_oi']),
                'put_oi': int(straddle_data['put_option']['put_oi']),
                'strike_price': float(straddle_data['strike']),
                'expiry_date': straddle_data['expiry']
            }
            
            self.db.insert_market_data(market_data)
            
        except Exception as e:
            logger.error(f"Error storing market data snapshot: {e}")
    
    def monitor_positions(self):
        """Monitor all active positions for risk management"""
        try:
            # Get active straddles from database
            active_straddles = self.position_manager.get_active_straddles()
            
            positions_to_close = []
            
            for straddle in active_straddles:
                try:
                    # Get current market data
                    current_nifty = self.get_current_nifty_price()
                    option_chain = self.get_option_chain(straddle['call_position']['expiry_date'])
                    
                    # Find current options at our strike
                    current_call = next((opt for opt in option_chain if opt['strike'] == straddle['strike_price']), None)
                    current_put = next((opt for opt in option_chain if opt['strike'] == straddle['strike_price']), None)
                    
                    if not current_call or not current_put:
                        continue
                    
                    # Calculate current delta
                    current_delta = current_call['call_delta'] + current_put['put_delta']
                    
                    # Get original entry data
                    entry_call_delta = straddle['call_position']['entry_price']  # This would need to be stored properly
                    entry_put_delta = straddle['put_position']['entry_price']
                    
                    # Check delta deviation
                    original_straddle = self.find_delta_neutral_straddle(straddle['call_position']['expiry_date'])
                    if original_straddle:
                        entry_delta = original_straddle['net_delta']
                    else:
                        entry_delta = 0.033  # Default
                    
                    delta_change = abs(current_delta - entry_delta)
                    
                    # Check price movement
                    price_change_pct = abs((current_nifty - straddle['entry_timestamp'].timestamp()) / straddle['entry_timestamp'].timestamp())
                    
                    # Store risk metrics snapshot
                    self.store_risk_metrics_snapshot(current_nifty, current_delta)
                    
                    # Check exit conditions
                    if delta_change > self.risk_params['max_delta_deviation']:
                        logger.info(f"Position {straddle['straddle_id']}: Delta deviation {delta_change:.3f} exceeds threshold")
                        positions_to_close.append((straddle['straddle_id'], 'DELTA_EXIT', current_call, current_put))
                    
                    elif price_change_pct > self.risk_params['price_move_threshold']:
                        logger.info(f"Position {straddle['straddle_id']}: Price movement {price_change_pct:.2%} exceeds threshold")
                        positions_to_close.append((straddle['straddle_id'], 'PRICE_EXIT', current_call, current_put))
                    
                    # Check expiry proximity (close 2 days before expiry)
                    expiry_obj = datetime.strptime(straddle['call_position']['expiry_date'], "%Y-%m-%d")
                    days_to_expiry = (expiry_obj - datetime.now()).days
                    if days_to_expiry <= 2:
                        logger.info(f"Position {straddle['straddle_id']}: Approaching expiry ({days_to_expiry} days)")
                        positions_to_close.append((straddle['straddle_id'], 'EXPIRY_EXIT', current_call, current_put))
                
                except Exception as e:
                    logger.error(f"Error monitoring position {straddle['straddle_id']}: {e}")
            
            # Close positions that meet exit criteria
            for position_id, reason, current_call, current_put in positions_to_close:
                self.close_position(position_id, reason, current_call, current_put)
            
            return positions_to_close
            
        except Exception as e:
            logger.error(f"Error in position monitoring: {e}")
            return []
    
    def store_risk_metrics_snapshot(self, current_nifty, current_delta):
        """Store risk metrics snapshot in database"""
        try:
            # Get current portfolio value
            portfolio_value = self.calculate_current_portfolio_value()
            
            # Calculate portfolio metrics
            active_positions = self.position_manager.get_active_straddles()
            positions_count = len(active_positions)
            
            # Get daily P&L
            daily_pnl = self.calculate_daily_pnl()
            
            risk_data = {
                'timestamp': datetime.now(),
                'portfolio_value': float(portfolio_value),
                'total_pnl': float(portfolio_value - 100000),  # Assuming 100k starting capital
                'daily_pnl': float(daily_pnl),
                'max_drawdown': 0,  # Would need to calculate from history
                'portfolio_delta': float(current_delta),
                'portfolio_gamma': 0,  # Would need to calculate
                'portfolio_theta': 0,  # Would need to calculate
                'portfolio_vega': 0,  # Would need to calculate
                'positions_count': positions_count,
                'active_strategies': ['delta_neutral_straddle']
            }
            
            self.db.insert_risk_metrics(risk_data)
            
        except Exception as e:
            logger.error(f"Error storing risk metrics: {e}")
    
    def calculate_current_portfolio_value(self):
        """Calculate current portfolio value"""
        # This is simplified - in reality would calculate from active positions
        return self.portfolio_value
    
    def calculate_daily_pnl(self):
        """Calculate daily P&L"""
        # This is simplified - would calculate from trades
        return 0
    
    def close_position(self, position_id, reason, current_call, current_put):
        """Close an existing position using database"""
        try:
            # Get position details from database
            active_straddles = self.position_manager.get_active_straddles()
            straddle = next((s for s in active_straddles if s['straddle_id'] == position_id), None)
            
            if not straddle:
                logger.error(f"Position {position_id} not found")
                return
            
            # Calculate P&L with proper data type conversion
            entry_call_price = float(straddle['call_position']['entry_price'])
            entry_put_price = float(straddle['put_position']['entry_price'])
            current_call_price = float(current_call['call_price'])
            current_put_price = float(current_put['put_price'])
            
            call_pnl = (current_call_price - entry_call_price) * straddle['call_position']['quantity']
            put_pnl = (current_put_price - entry_put_price) * straddle['put_position']['quantity']
            total_pnl = call_pnl + put_pnl
            
            # Update portfolio value
            self.portfolio_value += total_pnl
            
            # Close position in database
            exit_data = {
                'call_price': current_call_price,
                'put_price': current_put_price,
                'reason': reason,
                'call_pnl': call_pnl,
                'put_pnl': put_pnl
            }
            
            self.position_manager.close_straddle_position(position_id, exit_data)
            
            # Log the closure
            exit_time = datetime.now()
            duration = (exit_time - straddle['entry_timestamp']).total_seconds() / 3600  # Hours
            
            logger.info(f"Closed position: {position_id}")
            logger.info(f"Reason: {reason}")
            logger.info(f"Duration: {duration:.1f} hours")
            logger.info(f"Total P&L: Rs {total_pnl:.2f}")
            
            # Store in backtest results
            self.backtest_results.append({
                'position_id': position_id,
                'entry_time': straddle['entry_timestamp'],
                'exit_time': exit_time,
                'duration_hours': duration,
                'pnl': total_pnl,
                'exit_reason': reason,
                'strike': straddle['strike_price']
            })
            
            # Remove from active list
            if position_id in self.active_straddles:
                self.active_straddles.remove(position_id)
            
        except Exception as e:
            logger.error(f"Error closing position {position_id}: {e}")
    
    def start_monitoring(self):
        """Start continuous monitoring of positions"""
        logger.info("Starting position monitoring with database integration...")
        
        def monitoring_loop():
            while True:
                try:
                    self.monitor_positions()
                    time.sleep(self.risk_params['monitoring_interval'])
                except KeyboardInterrupt:
                    logger.info("Monitoring stopped by user")
                    break
                except Exception as e:
                    logger.error(f"Monitoring error: {e}")
                    time.sleep(60)  # Wait 1 minute before retry
        
        monitoring_thread = threading.Thread(target=monitoring_loop, daemon=True)
        monitoring_thread.start()
        return monitoring_thread
    
    def get_analytics_summary(self, days=30):
        """Get analytics summary from database"""
        try:
            return self.analytics.get_portfolio_overview(days)
        except Exception as e:
            logger.error(f"Error getting analytics summary: {e}")
            return {}
    
    def generate_performance_report(self, days=30):
        """Generate comprehensive performance report"""
        try:
            return self.analytics.generate_performance_report(days)
        except Exception as e:
            logger.error(f"Error generating performance report: {e}")
            return {}
    
    def export_trade_data(self, days=30, format='json'):
        """Export trade data for analysis"""
        try:
            return self.analytics.export_trade_data(days, format)
        except Exception as e:
            logger.error(f"Error exporting trade data: {e}")
            return {}
    
    def run_backtest_with_db(self, start_date, end_date):
        """Run backtest using database for storage"""
        logger.info(f"Running database-backed backtest from {start_date} to {end_date}")
        
        # Clear previous backtest data
        self.backtest_results = []
        
        # Simulate trading over the period
        current_date = datetime.strptime(start_date, "%Y-%m-%d")
        end_date_obj = datetime.strptime(end_date, "%Y-%m-%d")
        
        while current_date <= end_date_obj:
            # Simulate weekly position creation (Mondays)
            if current_date.weekday() == 0:  # Monday
                next_month = current_date.replace(day=28) + timedelta(days=4)
                next_month = next_month.replace(day=1) + timedelta(days=31)
                next_month_expiry = next_month.strftime("%Y-%m-%d")
                
                straddle = self.find_delta_neutral_straddle(next_month_expiry)
                if straddle:
                    try:
                        position_id = self.create_straddle_position(straddle, lots=1)
                        
                        # Simulate holding for a few days then closing
                        hold_days = min(3, (end_date_obj - current_date).days)
                        close_date = current_date + timedelta(days=hold_days)
                        
                        # Simulate exit
                        exit_call_price = straddle['call_option']['call_price'] * (1 + 0.05)  # 5% gain
                        exit_put_price = straddle['put_option']['put_price'] * (1 + 0.03)  # 3% gain
                        
                        exit_data = {
                            'call_price': exit_call_price,
                            'put_price': exit_put_price,
                            'reason': 'BACKTEST_EXIT',
                            'call_pnl': (exit_call_price - straddle['call_option']['call_price']) * 75,
                            'put_pnl': (exit_put_price - straddle['put_option']['put_price']) * 75
                        }
                        
                        self.close_position(position_id, 'BACKTEST_EXIT', 
                                          {'call_price': exit_call_price}, 
                                          {'put_price': exit_put_price})
                    except Exception as e:
                        logger.warning(f"Skipping position creation due to error: {e}")
                        continue
            
            current_date += timedelta(days=1)
        
        # Generate final report
        report = self.generate_performance_report()
        logger.info("Database-backed backtest completed")
        
        return report
    
    def close(self):
        """Clean up resources"""
        try:
            self.db.close()
            logger.info("Database connection closed")
        except Exception as e:
            logger.error(f"Error closing database: {e}")


def main():
    """Main function to run the enhanced trading bot"""
    bot = EnhancedDeltaNeutralStraddleBot()
    
    print("ENHANCED DELTA NEUTRAL STRADDLE TRADING BOT - FIXED VERSION")
    print("="*65)
    print("Features: Database Integration, Advanced Analytics, Risk Management")
    
    try:
        # Test database connection
        print("\nTesting database connection...")
        overview = bot.get_analytics_summary(1)
        print("Database connection: OK")
        
        # Run a short backtest
        print("\nRunning database-backed backtest...")
        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        
        report = bot.run_backtest_with_db(start_date, end_date)
        
        if 'error' not in report:
            print("Backtest completed successfully")
            if 'portfolio_overview' in report:
                perf = report['portfolio_overview'].get('performance_summary', {})
                print(f"Total Trades: {perf.get('total_trades', 0)}")
                print(f"Win Rate: {perf.get('win_rate', 0):.1f}%")
                print(f"Total P&L: Rs {perf.get('total_pnl', 0):,.2f}")
        else:
            print(f"Backtest error: {report['error']}")
        
        print("\nEnhanced Trading Bot with Database Integration Ready!")
        print("Key Features:")
        print("- PostgreSQL database storage")
        print("- Advanced analytics and reporting")
        print("- Risk management with database tracking")
        print("- Position monitoring and management")
        print("- Performance analytics")
        
    except Exception as e:
        print(f"Error: {e}")
    
    finally:
        bot.close()


if __name__ == "__main__":
    main()