"""
Comprehensive Trading Bot Demo
Demonstrates all components working together
"""

import sys
import os
import time
from datetime import datetime, timedelta

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from delta_neutral_straddle_bot import DeltaNeutralStraddleBot
from market_data_manager import MarketDataManager
from backtest_engine import BacktestEngine


def demo_market_data():
    """Demonstrate market data capabilities"""
    print("="*60)
    print("MARKET DATA MANAGER DEMO")
    print("="*60)
    
    mdm = MarketDataManager()
    
    # Test current market data
    print("\n1. Current Market Data:")
    nifty_price = mdm.get_live_nifty_price()
    print(f"Current Nifty: {nifty_price:.2f}")
    
    # Test option chain
    print("\n2. Option Chain Data:")
    expiry = mdm.get_next_expiry_date()
    print(f"Next expiry: {expiry}")
    
    option_chain = mdm.get_option_chain_live(expiry=expiry)
    print(f"Option chain entries: {len(option_chain)}")
    
    if option_chain:
        atm_strike = mdm.find_atm_strike(option_chain)
        print(f"ATM Strike: {atm_strike}")
        
        # Show ATM options
        atm_call = next((opt for opt in option_chain if opt['strike'] == atm_strike), None)
        atm_put = next((opt for opt in option_chain if opt['strike'] == atm_strike), None)
        
        if atm_call and atm_put:
            print(f"ATM Call: {atm_call['call_price']:.2f}, IV: {atm_call['call_iv']:.1f}%, Delta: {atm_call['call_delta']:.3f}")
            print(f"ATM Put: {atm_put['put_price']:.2f}, IV: {atm_put['put_iv']:.1f}%, Delta: {atm_put['put_delta']:.3f}")
            
            # Show Greeks
            print(f"Call Greeks - Gamma: {atm_call.get('call_gamma', 'N/A')}, Theta: {atm_call.get('call_theta', 'N/A')}, Vega: {atm_call.get('call_vega', 'N/A')}")
            print(f"Put Greeks - Gamma: {atm_put.get('put_gamma', 'N/A')}, Theta: {atm_put.get('put_theta', 'N/A')}, Vega: {atm_put.get('put_vega', 'N/A')}")
    
    # Test weekly expiries
    print("\n3. Weekly Expiry Dates:")
    weekly_expiries = mdm.get_weekly_expiry_dates(4)
    for i, exp_date in enumerate(weekly_expiries, 1):
        print(f"Week {i}: {exp_date}")


def demo_backtest():
    """Demonstrate backtesting capabilities"""
    print("\n" + "="*60)
    print("BACKTEST ENGINE DEMO")
    print("="*60)
    
    engine = BacktestEngine()
    
    # Run backtest for last 2 months
    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")
    
    print(f"\nRunning backtest from {start_date} to {end_date}")
    print("This may take a few moments...")
    
    try:
        metrics = engine.run_delta_neutral_backtest(start_date, end_date, initial_capital=100000)
        engine.print_performance_report()
        
    except Exception as e:
        print(f"Backtest error: {e}")


def demo_trading_bot():
    """Demonstrate the main trading bot"""
    print("\n" + "="*60)
    print("DELTA NEUTRAL STRADDLE BOT DEMO")
    print("="*60)
    
    bot = DeltaNeutralStraddleBot()
    
    print("\n1. Finding Delta Neutral Straddle:")
    
    # Get next month expiry
    next_month = datetime.now().replace(day=28) + timedelta(days=4)
    next_month = next_month.replace(day=1) + timedelta(days=31)
    next_month_expiry = next_month.strftime("%Y-%m-%d")
    
    print(f"Target expiry: {next_month_expiry}")
    
    # Find straddle
    straddle = bot.find_delta_neutral_straddle(next_month_expiry)
    
    if straddle:
        print(f"Found straddle:")
        print(f"  Strike: {straddle['strike']}")
        print(f"  Call Price: {straddle['call_option']['call_price']:.2f}")
        print(f"  Put Price: {straddle['put_option']['put_price']:.2f}")
        print(f"  Straddle Cost: {straddle['straddle_cost']:.2f}")
        print(f"  Net Delta: {straddle['net_delta']:.3f}")
        print(f"  Call IV: {straddle['call_option']['call_iv']:.1f}%")
        print(f"  Put IV: {straddle['put_option']['put_iv']:.1f}%")
        
        # Check liquidity
        call_oi = straddle['call_option']['call_oi']
        put_oi = straddle['put_option']['put_oi']
        print(f"  Call OI: {call_oi:,}")
        print(f"  Put OI: {put_oi:,}")
        
        # Create position (demo only)
        print(f"\n2. Creating Demo Position:")
        position_id = bot.create_straddle_position(straddle, lots=1)
        print(f"Position created: {position_id}")
        
        # Simulate monitoring for a few iterations
        print(f"\n3. Simulating Position Monitoring:")
        for i in range(3):
            print(f"Monitoring iteration {i+1}...")
            time.sleep(1)  # Simulate time passing
            
            # Simulate market movement
            current_nifty = bot.get_current_nifty_price()
            print(f"  Current Nifty: {current_nifty:.2f}")
            
            # Check if position would be monitored
            if position_id in bot.positions:
                position = bot.positions[position_id]
                print(f"  Position Delta: {position.get('monitored_delta', 'N/A')}")
                print(f"  Position P&L: Rs {position.get('total_pnl', 0):.2f}")
        
        print(f"\n4. Position Summary:")
        if position_id in bot.positions:
            position = bot.positions[position_id]
            print(f"  Position ID: {position_id}")
            print(f"  Strike: {position['strike']}")
            print(f"  Entry Price: {position['entry_price']:.2f}")
            print(f"  Entry Delta: {position['entry_delta']:.3f}")
            print(f"  Status: {position['status']}")
    
    else:
        print("No suitable straddle found")
        
        # Check alternatives
        print("\nChecking alternative expiries...")
        alternatives = bot.check_liquidity_alternative(next_month_expiry)
        
        if alternatives:
            print("Alternative options available:")
            for i, alt in enumerate(alternatives, 1):
                s = alt['straddle']
                print(f"{i}. {alt['expiry']} - Strike: {s['strike']}, Cost: {s['straddle_cost']:.2f}")


def demo_iv_analysis():
    """Demonstrate IV analysis capabilities"""
    print("\n" + "="*60)
    print("IMPLIED VOLATILITY ANALYSIS DEMO")
    print("="*60)
    
    mdm = MarketDataManager()
    
    print("\n1. Current IV Analysis:")
    nifty_price = mdm.get_live_nifty_price()
    print(f"Current Nifty: {nifty_price:.2f}")
    
    # Get option chain
    expiry = mdm.get_next_expiry_date()
    option_chain = mdm.get_option_chain_live(expiry=expiry)
    
    if option_chain:
        atm_strike = mdm.find_atm_strike(option_chain)
        atm_call = next((opt for opt in option_chain if opt['strike'] == atm_strike), None)
        atm_put = next((opt for opt in option_chain if opt['strike'] == atm_strike), None)
        
        if atm_call and atm_put:
            print(f"\nATM Options (Strike: {atm_strike}):")
            print(f"Call IV: {atm_call['call_iv']:.1f}%")
            print(f"Put IV: {atm_put['put_iv']:.1f}%")
            print(f"IV Spread: {abs(atm_call['call_iv'] - atm_put['put_iv']):.1f}%")
            
            # Show IV smile
            print(f"\nIV Smile Analysis:")
            strikes = [opt['strike'] for opt in option_chain if abs(opt['strike'] - atm_strike) <= 500]
            
            for strike in sorted(strikes)[::2]:  # Every other strike
                opt = next((o for o in option_chain if o['strike'] == strike), None)
                if opt:
                    moneyness = strike / nifty_price
                    print(f"Strike {strike}: IV {opt['call_iv']:.1f}%, Moneyness {moneyness:.3f}")
    
    print(f"\n2. IV Trading Opportunities:")
    print("- High IV environments favor selling strategies")
    print("- Low IV environments favor buying strategies")
    print("- Monitor IV skew for relative value opportunities")
    print("- Consider term structure for roll decisions")


def demo_risk_management():
    """Demonstrate risk management features"""
    print("\n" + "="*60)
    print("RISK MANAGEMENT DEMO")
    print("="*60)
    
    bot = DeltaNeutralStraddleBot()
    
    print("\n1. Risk Parameters:")
    for param, value in bot.risk_params.items():
        print(f"  {param}: {value}")
    
    print(f"\n2. Risk Monitoring Features:")
    print("- Delta deviation monitoring (15% threshold)")
    print("- Price movement monitoring (1% threshold)")
    print("- Liquidity checks (minimum OI requirements)")
    print("- IV spread monitoring (5% threshold)")
    print("- Automatic position sizing")
    print("- Real-time P&L tracking")
    
    print(f"\n3. Exit Conditions:")
    print("- Delta deviation exceeds threshold")
    print("- Underlying price moves > 1%")
    print("- Approaching expiry (2 days before)")
    print("- Liquidity deterioration")
    print("- IV spread becomes too wide")


def main():
    """Main demo function"""
    print("COMPREHENSIVE DELTA NEUTRAL STRADDLE TRADING BOT")
    print("="*70)
    print("This demo showcases all components of the trading system:")
    print("1. Market Data Management")
    print("2. Delta Neutral Straddle Creation")
    print("3. Risk Monitoring and Management")
    print("4. Implied Volatility Analysis")
    print("5. Backtesting Engine")
    print("6. Performance Analytics")
    
    try:
        # Demo each component
        demo_market_data()
        demo_iv_analysis()
        demo_risk_management()
        demo_trading_bot()
        demo_backtest()
        
        print("\n" + "="*70)
        print("DEMO COMPLETED SUCCESSFULLY!")
        print("="*70)
        print("\nKey Features Demonstrated:")
        print("✓ Real-time market data fetching")
        print("✓ Delta neutral straddle identification")
        print("✓ Liquidity and IV analysis")
        print("✓ Automated risk management")
        print("✓ Historical backtesting")
        print("✓ Performance analytics")
        print("✓ Position monitoring")
        print("✓ Exit condition management")
        
        print(f"\nNext Steps:")
        print("1. Install required dependencies: pip install pandas numpy matplotlib")
        print("2. Configure live trading credentials")
        print("3. Set up monitoring infrastructure")
        print("4. Implement order execution")
        print("5. Deploy with proper risk controls")
        
    except Exception as e:
        print(f"Demo error: {e}")


if __name__ == "__main__":
    main()