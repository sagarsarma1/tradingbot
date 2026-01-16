"""
Backtest Engine for Options Trading Strategies
Historical simulation and performance analysis
"""

import sys
import os
import json
import math
import pandas as pd
from datetime import datetime, timedelta
from collections import defaultdict
import matplotlib.pyplot as plt
import numpy as np

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from market_data_manager import MarketDataManager


class BacktestEngine:
    """Backtest engine for options trading strategies"""
    
    def __init__(self):
        self.mdm = MarketDataManager()
        self.results = []
        self.trades = []
        self.portfolio_value = []
        self.daily_returns = []
        
    def simulate_market_data(self, start_date, end_date):
        """Generate simulated market data for backtesting period"""
        print(f"Simulating market data from {start_date} to {end_date}")
        
        current_date = datetime.strptime(start_date, "%Y-%m-%d")
        end_date_obj = datetime.strptime(end_date, "%Y-%m-%d")
        market_data = {}
        
        # Starting Nifty price
        nifty_price = 25818
        volatility = 0.20  # 20% annual volatility
        
        while current_date <= end_date_obj:
            # Simulate daily price movement
            import random
            daily_return = random.normalvariate(0, volatility / math.sqrt(252))
            nifty_price *= (1 + daily_return)
            
            # Generate option chains for all expiries in the period
            expiry_dates = self.get_expiry_dates_in_period(current_date, end_date_obj)
            
            daily_data = {
                'date': current_date.strftime("%Y-%m-%d"),
                'nifty_price': nifty_price,
                'option_chains': {}
            }
            
            for expiry in expiry_dates:
                option_chain = self.generate_historical_option_chain(
                    nifty_price, expiry, current_date
                )
                daily_data['option_chains'][expiry] = option_chain
            
            market_data[current_date.strftime("%Y-%m-%d")] = daily_data
            current_date += timedelta(days=1)
        
        return market_data
    
    def get_expiry_dates_in_period(self, start_date, end_date):
        """Get all expiry dates within the backtesting period"""
        expiry_dates = []
        current_date = start_date
        
        while current_date <= end_date:
            # Find next Friday
            days_ahead = 4 - current_date.weekday()
            if days_ahead <= 0:
                days_ahead += 7
            
            expiry_date = current_date + timedelta(days=days_ahead)
            if expiry_date <= end_date:
                expiry_dates.append(expiry_date.strftime("%Y-%m-%d"))
            
            current_date += timedelta(days=7)
        
        return expiry_dates
    
    def generate_historical_option_chain(self, underlying_price, expiry, current_date):
        """Generate historical option chain for given date"""
        expiry_date = datetime.strptime(expiry, "%Y-%m-%d")
        days_to_expiry = max((expiry_date - current_date).days, 1)
        time_to_expiry = days_to_expiry / 365.0
        
        # Determine strike range
        atm_strike = round(underlying_price / 100) * 100
        strikes = []
        
        # Generate strikes
        for i in range(-15, 16):  # 31 strikes
            strike = atm_strike + (i * 100)
            if 0.85 * underlying_price <= strike <= 1.15 * underlying_price:
                strikes.append(strike)
        
        option_chain = []
        
        for strike in strikes:
            # Calculate IV with historical patterns
            moneyness = strike / underlying_price
            base_iv = 0.20  # Base IV
            
            # Add historical IV smile and term structure
            if moneyness < 0.95:
                iv = base_iv * 1.2  # Higher IV for OTM puts
            elif moneyness > 1.05:
                iv = base_iv * 1.15  # Higher IV for OTM calls
            else:
                iv = base_iv  # ATM volatility
            
            # Add time decay to IV
            if days_to_expiry < 7:
                iv *= 1.3  # Higher IV for near-term options
            elif days_to_expiry < 30:
                iv *= 1.1  # Moderate IV increase
            
            # Add some random variation
            import random
            iv *= (1 + random.uniform(-0.15, 0.15))
            
            # Calculate option prices
            call_price = self.black_scholes_call(underlying_price, strike, time_to_expiry, iv)
            put_price = self.black_scholes_put(underlying_price, strike, time_to_expiry, iv)
            
            # Calculate Greeks
            call_delta = self.calculate_delta(underlying_price, strike, time_to_expiry, iv, True)
            put_delta = self.calculate_delta(underlying_price, strike, time_to_expiry, iv, False)
            
            # Simulate volume and OI
            base_volume = max(50, int(5000 * math.exp(-abs(strike - atm_strike) / 600)))
            base_oi = max(200, int(25000 * math.exp(-abs(strike - atm_strike) / 500)))
            
            option_chain.append({
                'strike': strike,
                'call_price': round(call_price, 2),
                'put_price': round(put_price, 2),
                'call_iv': round(iv * 100, 2),
                'put_iv': round(iv * 100, 2),
                'call_delta': round(call_delta, 4),
                'put_delta': round(put_delta, 4),
                'call_volume': max(0, base_volume + random.randint(-50, 150)),
                'put_volume': max(0, base_volume + random.randint(-50, 150)),
                'call_oi': max(100, base_oi + random.randint(-500, 1000)),
                'put_oi': max(100, base_oi + random.randint(-500, 1000)),
                'expiry': expiry,
                'days_to_expiry': days_to_expiry
            })
        
        return option_chain
    
    def run_delta_neutral_backtest(self, start_date, end_date, initial_capital=100000):
        """Run backtest for delta neutral straddle strategy"""
        print(f"Running delta neutral straddle backtest from {start_date} to {end_date}")
        print(f"Initial capital: Rs {initial_capital:,}")
        
        # Generate market data
        market_data = self.simulate_market_data(start_date, end_date)
        
        # Initialize portfolio
        portfolio = {
            'cash': initial_capital,
            'positions': [],
            'total_value': initial_capital,
            'daily_pnl': []
        }
        
        current_date = datetime.strptime(start_date, "%Y-%m-%d")
        end_date_obj = datetime.strptime(end_date, "%Y-%m-%d")
        
        while current_date <= end_date_obj:
            date_str = current_date.strftime("%Y-%m-%d")
            
            if date_str not in market_data:
                current_date += timedelta(days=1)
                continue
            
            daily_data = market_data[date_str]
            nifty_price = daily_data['nifty_price']
            
            # Check if we should create new position (every Monday)
            if current_date.weekday() == 0:  # Monday
                self.create_new_straddle_position(portfolio, daily_data, current_date)
            
            # Update existing positions
            self.update_positions(portfolio, daily_data, current_date)
            
            # Check exit conditions
            self.check_exit_conditions(portfolio, daily_data, current_date)
            
            # Calculate daily portfolio value
            portfolio_value = self.calculate_portfolio_value(portfolio, daily_data)
            portfolio['total_value'] = portfolio_value
            
            # Record daily return
            if len(portfolio['daily_pnl']) > 0:
                prev_value = portfolio['daily_pnl'][-1]['total_value']
                daily_return = (portfolio_value - prev_value) / prev_value
                self.daily_returns.append(daily_return)
            
            portfolio['daily_pnl'].append({
                'date': date_str,
                'nifty_price': nifty_price,
                'total_value': portfolio_value,
                'cash': portfolio['cash'],
                'active_positions': len([p for p in portfolio['positions'] if p['status'] == 'ACTIVE'])
            })
            
            current_date += timedelta(days=1)
        
        self.results = portfolio['daily_pnl']
        self.trades = [p for p in portfolio['positions'] if p['status'] == 'CLOSED']
        
        return self.calculate_performance_metrics()
    
    def create_new_straddle_position(self, portfolio, daily_data, current_date):
        """Create new delta neutral straddle position"""
        # Find suitable expiry (next Friday)
        expiry_dates = list(daily_data['option_chains'].keys())
        if not expiry_dates:
            return
        
        # Use nearest expiry
        target_expiry = min(expiry_dates)
        option_chain = daily_data['option_chains'][target_expiry]
        
        # Find ATM straddle
        nifty_price = daily_data['nifty_price']
        atm_strike = round(nifty_price / 100) * 100
        
        # Find ATM options
        atm_call = next((opt for opt in option_chain if opt['strike'] == atm_strike), None)
        atm_put = next((opt for opt in option_chain if opt['strike'] == atm_strike), None)
        
        if not atm_call or not atm_put:
            return
        
        # Check liquidity
        if atm_call['call_oi'] < 500 or atm_put['put_oi'] < 500:
            return
        
        # Check IV spread
        iv_spread = abs(atm_call['call_iv'] - atm_put['put_iv'])
        if iv_spread > 5:  # 5% IV spread threshold
            return
        
        # Calculate position size based on available cash
        straddle_cost = atm_call['call_price'] + atm_put['put_price']
        lot_size = 75  # Nifty lot size
        
        if straddle_cost * lot_size > portfolio['cash'] * 0.1:  # Max 10% of capital per trade
            return
        
        # Create position
        position = {
            'position_id': f"STR_{int(current_date.timestamp())}",
            'entry_date': current_date.strftime("%Y-%m-%d"),
            'strike': atm_strike,
            'expiry': target_expiry,
            'call_price': atm_call['call_price'],
            'put_price': atm_put['put_price'],
            'call_iv': atm_call['call_iv'],
            'put_iv': atm_put['put_iv'],
            'entry_delta': atm_call['call_delta'] + atm_put['put_delta'],
            'lots': 1,
            'status': 'ACTIVE',
            'entry_nifty': nifty_price
        }
        
        portfolio['positions'].append(position)
        portfolio['cash'] -= straddle_cost * lot_size
        
        print(f"New position created: {position['position_id']} at strike {atm_strike}")
    
    def update_positions(self, portfolio, daily_data, current_date):
        """Update existing positions with current market data"""
        nifty_price = daily_data['nifty_price']
        
        for position in portfolio['positions']:
            if position['status'] != 'ACTIVE':
                continue
            
            # Find current options
            option_chain = daily_data['option_chains'].get(position['expiry'], [])
            current_call = next((opt for opt in option_chain if opt['strike'] == position['strike']), None)
            current_put = next((opt for opt in option_chain if opt['strike'] == position['strike']), None)
            
            if current_call and current_put:
                position['current_call_price'] = current_call['call_price']
                position['current_put_price'] = current_put['put_price']
                position['current_call_iv'] = current_call['call_iv']
                position['current_put_iv'] = current_put['put_iv']
                position['current_delta'] = current_call['call_delta'] + current_put['put_delta']
                position['current_nifty'] = nifty_price
    
    def check_exit_conditions(self, portfolio, daily_data, current_date):
        """Check if positions meet exit conditions"""
        exit_positions = []
        
        for i, position in enumerate(portfolio['positions']):
            if position['status'] != 'ACTIVE':
                continue
            
            # Check delta deviation
            delta_change = abs(position['current_delta'] - position['entry_delta'])
            if delta_change > 0.15:  # 15% delta deviation
                exit_positions.append((i, 'DELTA_EXIT'))
                continue
            
            # Check price movement
            price_change_pct = abs((position['current_nifty'] - position['entry_nifty']) / position['entry_nifty'])
            if price_change_pct > 0.01:  # 1% price movement
                exit_positions.append((i, 'PRICE_EXIT'))
                continue
            
            # Check expiry proximity (exit 2 days before expiry)
            expiry_date = datetime.strptime(position['expiry'], "%Y-%m-%d")
            days_to_expiry = (expiry_date - current_date).days
            if days_to_expiry <= 2:
                exit_positions.append((i, 'EXPIRY_EXIT'))
                continue
        
        # Exit positions
        for position_idx, reason in reversed(exit_positions):  # Reverse to avoid index issues
            position = portfolio['positions'][position_idx]
            self.exit_position(portfolio, position, reason, current_date)
    
    def exit_position(self, portfolio, position, reason, current_date):
        """Exit a position and calculate P&L"""
        # Calculate P&L
        lot_size = 75
        call_pnl = (position['current_call_price'] - position['call_price']) * lot_size
        put_pnl = (position['current_put_price'] - position['put_price']) * lot_size
        total_pnl = (call_pnl + put_pnl) * position['lots']
        
        # Update portfolio
        portfolio['cash'] += (position['current_call_price'] + position['current_put_price']) * lot_size * position['lots']
        
        # Update position
        position['status'] = 'CLOSED'
        position['exit_date'] = current_date.strftime("%Y-%m-%d")
        position['exit_reason'] = reason
        position['exit_pnl'] = total_pnl
        position['exit_nifty'] = position['current_nifty']
        
        # Calculate duration
        entry_date = datetime.strptime(position['entry_date'], "%Y-%m-%d")
        duration_days = (current_date - entry_date).days
        
        print(f"Position {position['position_id']} exited: {reason}, P&L: Rs {total_pnl:.2f}, Duration: {duration_days} days")
    
    def calculate_portfolio_value(self, portfolio, daily_data):
        """Calculate total portfolio value"""
        total_value = portfolio['cash']
        
        for position in portfolio['positions']:
            if position['status'] == 'ACTIVE':
                lot_size = 75
                position_value = (position['current_call_price'] + position['current_put_price']) * lot_size * position['lots']
                total_value += position_value
        
        return total_value
    
    def calculate_performance_metrics(self):
        """Calculate comprehensive performance metrics"""
        if not self.results:
            return {}
        
        df = pd.DataFrame(self.results)
        df['daily_return'] = df['total_value'].pct_change()
        
        # Basic metrics
        total_return = (df['total_value'].iloc[-1] / df['total_value'].iloc[0] - 1) * 100
        max_drawdown = self.calculate_max_drawdown(df['total_value']) * 100
        volatility = df['daily_return'].std() * math.sqrt(252) * 100
        
        # Sharpe ratio (assuming 6% risk-free rate)
        risk_free_rate = 0.06
        sharpe_ratio = (total_return/100 - risk_free_rate) / (volatility/100)
        
        # Trade analysis
        if self.trades:
            winning_trades = len([t for t in self.trades if t['exit_pnl'] > 0])
            losing_trades = len([t for t in self.trades if t['exit_pnl'] <= 0])
            win_rate = (winning_trades / len(self.trades)) * 100
            
            avg_win = np.mean([t['exit_pnl'] for t in self.trades if t['exit_pnl'] > 0]) if winning_trades > 0 else 0
            avg_loss = np.mean([t['exit_pnl'] for t in self.trades if t['exit_pnl'] <= 0]) if losing_trades > 0 else 0
            profit_factor = abs(avg_win * winning_trades / (avg_loss * losing_trades)) if losing_trades > 0 and avg_loss != 0 else float('inf')
        else:
            win_rate = 0
            avg_win = 0
            avg_loss = 0
            profit_factor = 0
        
        metrics = {
            'total_return_pct': round(total_return, 2),
            'max_drawdown_pct': round(max_drawdown, 2),
            'volatility_pct': round(volatility, 2),
            'sharpe_ratio': round(sharpe_ratio, 2),
            'total_trades': len(self.trades),
            'winning_trades': winning_trades if self.trades else 0,
            'losing_trades': losing_trades if self.trades else 0,
            'win_rate_pct': round(win_rate, 1),
            'avg_win': round(avg_win, 2),
            'avg_loss': round(avg_loss, 2),
            'profit_factor': round(profit_factor, 2),
            'final_portfolio_value': df['total_value'].iloc[-1] if not df.empty else 0
        }
        
        return metrics
    
    def calculate_max_drawdown(self, equity_curve):
        """Calculate maximum drawdown"""
       .expanding().max peak = equity_curve()
        drawdown = (equity_curve - peak) / peak
        return drawdown.min()
    
    def print_performance_report(self):
        """Print detailed performance report"""
        metrics = self.calculate_performance_metrics()
        
        print("\n" + "="*60)
        print("DELTA NEUTRAL STRADDLE BACKTEST RESULTS")
        print("="*60)
        
        print(f"Total Return: {metrics['total_return_pct']:.2f}%")
        print(f"Maximum Drawdown: {metrics['max_drawdown_pct']:.2f}%")
        print(f"Volatility: {metrics['volatility_pct']:.2f}%")
        print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
        
        print(f"\nTRADE STATISTICS:")
        print(f"Total Trades: {metrics['total_trades']}")
        print(f"Winning Trades: {metrics['winning_trades']}")
        print(f"Losing Trades: {metrics['losing_trades']}")
        print(f"Win Rate: {metrics['win_rate_pct']:.1f}%")
        print(f"Average Win: Rs {metrics['avg_win']:.2f}")
        print(f"Average Loss: Rs {metrics['avg_loss']:.2f}")
        print(f"Profit Factor: {metrics['profit_factor']:.2f}")
        
        print(f"\nFINAL PORTFOLIO VALUE: Rs {metrics['final_portfolio_value']:,.2f}")
        
        # Monthly returns
        if len(self.results) > 30:
            df = pd.DataFrame(self.results)
            df['month'] = pd.to_datetime(df['date']).dt.to_period('M')
            monthly_returns = df.groupby('month')['total_value'].last().pct_change().dropna()
            
            print(f"\nMONTHLY RETURNS:")
            for month, ret in monthly_returns.items():
                print(f"{month}: {ret*100:.2f}%")
    
    # Black-Scholes and Greeks calculations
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


# Example usage and testing
if __name__ == "__main__":
    engine = BacktestEngine()
    
    print("Delta Neutral Straddle Backtest Engine")
    print("="*40)
    
    # Run backtest for last 2 months
    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")
    
    metrics = engine.run_delta_neutral_backtest(start_date, end_date, initial_capital=100000)
    engine.print_performance_report()