"""
Delta Neutral Straddle Trading Bot
Advanced options trading bot with delta monitoring, IV analysis, and backtesting
"""

import sys
import os
import json
import time
import math
import threading
from datetime import datetime, timedelta
from collections import defaultdict
import pandas as pd

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from upstox_client_wrapper import UpstoxClient


class DeltaNeutralStraddleBot:
    """Main trading bot class for delta neutral straddles"""
    
    def __init__(self):
        self.client = UpstoxClient()
        self.positions = {}
        self.active_straddles = []
        self.market_data = {}
        self.risk_params = {
            'max_delta_deviation': 0.15,
            'price_move_threshold': 0.01,  # 1%
            'min_liquidity_threshold': 1000,  # minimum OI
            'iv_spread_threshold': 0.05,  # 5% IV spread
            'monitoring_interval': 180,  # 3 minutes
        }
        self.backtest_results = []
        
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
            print(f"Error fetching Nifty price: {e}")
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
                
                # Simulate liquidity (OI)
                call_oi = max(500, int(50000 * math.exp(-abs(strike_diff) / 300)))
                put_oi = max(500, int(45000 * math.exp(-abs(strike_diff) / 300)))
                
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
                    'expiry': expiry_date
                })
            
            return option_chain
        except Exception as e:
            print(f"Error fetching option chain: {e}")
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
    
    def check_liquidity_alternative(self, target_expiry):
        """Check if target expiry has sufficient liquidity, if not, suggest alternatives"""
        alternatives = []
        
        # Check weekly expiries
        expiry_obj = datetime.strptime(target_expiry, "%Y-%m-%d")
        
        # Generate weekly expiry dates
        for week in range(1, 5):
            week_expiry = expiry_obj.replace(day=min(28, expiry_obj.day + (week-1)*7))
            week_str = week_expiry.strftime("%Y-%m-%d")
            
            straddle = self.find_delta_neutral_straddle(week_str)
            if straddle:
                alternatives.append({
                    'expiry': week_str,
                    'straddle': straddle,
                    'type': 'weekly'
                })
        
        # Sort by proximity to target
        alternatives.sort(key=lambda x: abs((datetime.strptime(x['expiry'], "%Y-%m-%d") - expiry_obj).days))
        
        return alternatives[:3]  # Return top 3 alternatives
    
    def create_straddle_position(self, straddle_data, lots=1):
        """Create a new straddle position"""
        position_id = f"STRADDLE_{int(time.time())}"
        
        position = {
            'position_id': position_id,
            'strike': straddle_data['strike'],
            'expiry': straddle_data['expiry'],
            'call_option': straddle_data['call_option'],
            'put_option': straddle_data['put_option'],
            'lots': lots,
            'entry_price': straddle_data['straddle_cost'],
            'entry_delta': straddle_data['net_delta'],
            'entry_time': datetime.now(),
            'entry_nifty': straddle_data['current_price'],
            'status': 'ACTIVE',
            'total_pnl': 0,
            'monitored_delta': straddle_data['net_delta']
        }
        
        self.positions[position_id] = position
        self.active_straddles.append(position_id)
        
        print(f"Created straddle position: {position_id}")
        print(f"Strike: {straddle_data['strike']}")
        print(f"Expiry: {straddle_data['expiry']}")
        print(f"Entry Price: {straddle_data['straddle_cost']:.2f}")
        print(f"Entry Delta: {straddle_data['net_delta']:.3f}")
        
        return position_id
    
    def monitor_positions(self):
        """Monitor all active positions for risk management"""
        positions_to_close = []
        
        for position_id in self.active_straddles[:]:  # Copy to avoid modification during iteration
            position = self.positions[position_id]
            
            try:
                # Get current market data
                current_nifty = self.get_current_nifty_price()
                option_chain = self.get_option_chain(position['expiry'])
                
                # Find current options at our strike
                current_call = next((opt for opt in option_chain if opt['strike'] == position['strike']), None)
                current_put = next((opt for opt in option_chain if opt['strike'] == position['strike']), None)
                
                if not current_call or not current_put:
                    continue
                
                # Calculate current delta
                current_delta = current_call['call_delta'] + current_put['put_delta']
                
                # Check delta deviation
                delta_change = abs(current_delta - position['entry_delta'])
                
                # Check price movement
                price_change_pct = abs((current_nifty - position['entry_nifty']) / position['entry_nifty'])
                
                # Update position monitoring
                position['monitored_delta'] = current_delta
                position['current_nifty'] = current_nifty
                position['current_call_price'] = current_call['call_price']
                position['current_put_price'] = current_put['put_price']
                
                # Calculate P&L
                call_pnl = (current_call['call_price'] - position['call_option']['call_price']) * position['lots'] * 75
                put_pnl = (current_put['put_price'] - position['put_option']['put_price']) * position['lots'] * 75
                position['total_pnl'] = call_pnl + put_pnl
                
                # Check exit conditions
                if delta_change > self.risk_params['max_delta_deviation']:
                    print(f"Position {position_id}: Delta deviation {delta_change:.3f} exceeds threshold")
                    positions_to_close.append((position_id, 'DELTA_EXIT'))
                
                elif price_change_pct > self.risk_params['price_move_threshold']:
                    print(f"Position {position_id}: Price movement {price_change_pct:.2%} exceeds threshold")
                    positions_to_close.append((position_id, 'PRICE_EXIT'))
                
                # Check expiry proximity (close 2 days before expiry)
                expiry_obj = datetime.strptime(position['expiry'], "%Y-%m-%d")
                days_to_expiry = (expiry_obj - datetime.now()).days
                if days_to_expiry <= 2:
                    print(f"Position {position_id}: Approaching expiry ({days_to_expiry} days)")
                    positions_to_close.append((position_id, 'EXPIRY_EXIT'))
                
            except Exception as e:
                print(f"Error monitoring position {position_id}: {e}")
        
        # Close positions that meet exit criteria
        for position_id, reason in positions_to_close:
            self.close_position(position_id, reason)
        
        return positions_to_close
    
    def close_position(self, position_id, reason):
        """Close an existing position"""
        if position_id not in self.positions:
            return
        
        position = self.positions[position_id]
        
        try:
            # In real implementation, this would place closing orders
            # For now, calculate final P&L
            
            exit_time = datetime.now()
            duration = (exit_time - position['entry_time']).total_seconds() / 3600  # Hours
            
            print(f"\nClosing position: {position_id}")
            print(f"Reason: {reason}")
            print(f"Duration: {duration:.1f} hours")
            print(f"Entry Delta: {position['entry_delta']:.3f}")
            print(f"Exit Delta: {position['monitored_delta']:.3f}")
            print(f"Total P&L: Rs {position['total_pnl']:.2f}")
            
            # Update position status
            position['status'] = 'CLOSED'
            position['exit_time'] = exit_time
            position['exit_reason'] = reason
            position['exit_pnl'] = position['total_pnl']
            
            # Remove from active straddles
            if position_id in self.active_straddles:
                self.active_straddles.remove(position_id)
            
            # Store for backtesting
            self.backtest_results.append(position.copy())
            
        except Exception as e:
            print(f"Error closing position {position_id}: {e}")
    
    def start_monitoring(self):
        """Start continuous monitoring of positions"""
        print("Starting position monitoring...")
        
        def monitoring_loop():
            while True:
                try:
                    self.monitor_positions()
                    time.sleep(self.risk_params['monitoring_interval'])
                except KeyboardInterrupt:
                    print("Monitoring stopped by user")
                    break
                except Exception as e:
                    print(f"Monitoring error: {e}")
                    time.sleep(60)  # Wait 1 minute before retry
        
        monitoring_thread = threading.Thread(target=monitoring_loop, daemon=True)
        monitoring_thread.start()
        return monitoring_thread
    
    def run_backtest(self, start_date, end_date):
        """Run backtest simulation for specified period"""
        print(f"Running backtest from {start_date} to {end_date}")
        
        # Simulate daily monitoring
        current_date = datetime.strptime(start_date, "%Y-%m-%d")
        end_date_obj = datetime.strptime(end_date, "%Y-%m-%d")
        
        backtest_positions = []
        
        while current_date <= end_date_obj:
            # Simulate market conditions for this date
            self.simulate_market_day(current_date)
            
            # Check if we should create new positions (every Monday)
            if current_date.weekday() == 0:  # Monday
                straddle = self.find_delta_neutral_straddle(current_date.strftime("%Y-%m-%d"))
                if straddle:
                    position_id = self.create_straddle_position(straddle, lots=1)
                    backtest_positions.append(position_id)
            
            # Move to next day
            current_date += timedelta(days=1)
        
        # Calculate backtest results
        self.calculate_backtest_results()
        
        return self.backtest_results
    
    def simulate_market_day(self, date):
        """Simulate market conditions for a specific date"""
        # This would contain logic to simulate option prices, delta changes, etc.
        # For now, just simulate some basic market movement
        pass
    
    def calculate_backtest_results(self):
        """Calculate comprehensive backtest statistics"""
        if not self.backtest_results:
            return
        
        closed_positions = [p for p in self.backtest_results if p['status'] == 'CLOSED']
        
        if not closed_positions:
            print("No closed positions for analysis")
            return
        
        total_pnl = sum(p['exit_pnl'] for p in closed_positions)
        winning_trades = len([p for p in closed_positions if p['exit_pnl'] > 0])
        losing_trades = len([p for p in closed_positions if p['exit_pnl'] <= 0])
        
        win_rate = winning_trades / len(closed_positions) * 100
        
        print(f"\n=== BACKTEST RESULTS ===")
        print(f"Total Trades: {len(closed_positions)}")
        print(f"Winning Trades: {winning_trades}")
        print(f"Losing Trades: {losing_trades}")
        print(f"Win Rate: {win_rate:.1f}%")
        print(f"Total P&L: Rs {total_pnl:.2f}")
        print(f"Average P&L per Trade: Rs {total_pnl/len(closed_positions):.2f}")


def main():
    """Main function to run the trading bot"""
    bot = DeltaNeutralStraddleBot()
    
    print("DELTA NEUTRAL STRADDLE TRADING BOT")
    print("="*50)
    
    # Step 1: Create new straddle
    print("\nStep 1: Finding delta neutral straddle...")
    
    # Get next month expiry
    next_month = datetime.now().replace(day=28) + timedelta(days=4)
    next_month = next_month.replace(day=1) + timedelta(days=31)
    next_month_expiry = next_month.strftime("%Y-%m-%d")
    
    print(f"Target expiry: {next_month_expiry}")
    
    # Find straddle
    straddle = bot.find_delta_neutral_straddle(next_month_expiry)
    
    if not straddle:
        print("No suitable straddle found, checking alternatives...")
        alternatives = bot.check_liquidity_alternative(next_month_expiry)
        
        if alternatives:
            print("\nAlternative options:")
            for i, alt in enumerate(alternatives, 1):
                s = alt['straddle']
                print(f"{i}. {alt['expiry']} - Strike: {s['strike']}, Cost: {s['straddle_cost']:.2f}")
            
            choice = input("\nSelect option (1-3): ")
            try:
                choice_idx = int(choice) - 1
                if 0 <= choice_idx < len(alternatives):
                    selected = alternatives[choice_idx]['straddle']
                    lots = int(input("Number of lots: "))
                    bot.create_straddle_position(selected, lots)
                else:
                    print("Invalid choice")
                    return
            except ValueError:
                print("Invalid input")
                return
        else:
            print("No alternatives available")
            return
    else:
        lots = int(input("Number of lots: "))
        bot.create_straddle_position(straddle, lots)
    
    # Step 2: Start monitoring
    print("\nStep 2: Starting position monitoring...")
    monitor_thread = bot.start_monitoring()
    
    # Step 3: Run backtest (optional)
    print("\nStep 3: Running backtest...")
    backtest_start = (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")
    backtest_end = datetime.now().strftime("%Y-%m-%d")
    bot.run_backtest(backtest_start, backtest_end)
    
    print("\nBot is now running. Press Ctrl+C to stop.")
    try:
        monitor_thread.join()
    except KeyboardInterrupt:
        print("\nBot stopped by user")


if __name__ == "__main__":
    main()