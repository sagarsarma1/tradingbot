#!/usr/bin/env python3
"""
Fixed Backtest with Proper Monitoring and Position Closing
This version includes the missing monitoring logic that closes positions
"""

import sys
import os
from datetime import datetime, timedelta
import time

# Add src directory to path (updated path for test directory)
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from enhanced_trading_bot_fixed_v2 import EnhancedDeltaNeutralStraddleBot

def run_fixed_backtest(start_date, end_date):
    """Run backtest with proper monitoring and position closing"""
    
    print("FIXED BACKTEST WITH MONITORING")
    print("=" * 60)
    print(f"Period: {start_date} to {end_date}")
    print("Features: Position creation + monitoring + proper exits")
    print()
    
    # Initialize bot
    bot = EnhancedDeltaNeutralStraddleBot()
    
    # Adjust risk parameters for more aggressive exits (for testing)
    bot.risk_params.update({
        'max_delta_deviation': 0.05,    # 5% instead of 15%
        'price_move_threshold': 0.005,  # 0.5% instead of 1%
        'monitoring_interval': 1,       # 1 second for testing
    })
    
    positions_created = 0
    positions_closed = 0
    monitoring_cycles = 0
    
    try:
        current_date = datetime.strptime(start_date, "%Y-%m-%d")
        end_date_obj = datetime.strptime(end_date, "%Y-%m-%d")
        
        print("Starting backtest simulation...")
        print()
        
        while current_date <= end_date_obj:
            print(f"Date: {current_date.strftime('%Y-%m-%d')} ({current_date.strftime('%A')})")
            
            # Create new positions on Mondays
            if current_date.weekday() == 0:  # Monday
                try:
                    # Get next month expiry
                    next_month = current_date.replace(day=28) + timedelta(days=4)
                    next_month = next_month.replace(day=1) + timedelta(days=31)
                    next_month_expiry = next_month.strftime("%Y-%m-%d")
                    
                    print(f"  Creating position for expiry: {next_month_expiry}")
                    
                    straddle = bot.find_delta_neutral_straddle(next_month_expiry)
                    if straddle:
                        position_id = bot.create_straddle_position(straddle, lots=1)
                        positions_created += 1
                        print(f"  ✓ Created position: {position_id}")
                        print(f"    Strike: {straddle['strike']}, Cost: {straddle['straddle_cost']:.2f}")
                        print(f"    Entry Delta: {straddle['net_delta']:.3f}")
                    else:
                        print(f"  ✗ No suitable straddle found")
                        
                except Exception as e:
                    print(f"  ✗ Error creating position: {e}")
            
            # CRITICAL FIX: Monitor existing positions
            try:
                print(f"  Monitoring positions... (Cycle {monitoring_cycles + 1})")
                closed_positions = bot.monitor_positions()
                
                if closed_positions:
                    for pos_id, reason, call_data, put_data in closed_positions:
                        positions_closed += 1
                        print(f"  ✓ Closed position: {pos_id}")
                        print(f"    Reason: {reason}")
                        print(f"    Call P&L: Rs {call_data.get('pnl', 0):.2f}")
                        print(f"    Put P&L: Rs {put_data.get('pnl', 0):.2f}")
                else:
                    print(f"  - No positions to close")
                    
                monitoring_cycles += 1
                
            except Exception as e:
                print(f"  ✗ Error monitoring positions: {e}")
            
            # Add time-based exit for testing (close positions after 3 days)
            try:
                active_straddles = bot.position_manager.get_active_straddles()
                for straddle in active_straddles:
                    entry_time = straddle['entry_timestamp']
                    days_held = (current_date - entry_time.replace(tzinfo=None)).days
                    
                    if days_held >= 3:  # Force close after 3 days
                        print(f"  Force closing position after {days_held} days: {straddle['straddle_id']}")
                        
                        # Get current market data for exit
                        option_chain = bot.get_option_chain(straddle['call_position']['expiry_date'])
                        current_call = next((opt for opt in option_chain if opt['strike'] == straddle['strike_price']), None)
                        current_put = next((opt for opt in option_chain if opt['strike'] == straddle['strike_price']), None)
                        
                        if current_call and current_put:
                            bot.close_position(straddle['straddle_id'], 'TIME_EXIT', current_call, current_put)
                            positions_closed += 1
                            print(f"  ✓ Force closed: {straddle['straddle_id']}")
                            
            except Exception as e:
                print(f"  ✗ Error in time-based exits: {e}")
            
            print(f"  Summary: {positions_created} created, {positions_closed} closed")
            print()
            
            # Move to next day
            current_date += timedelta(days=1)
            
            # Small delay for testing
            time.sleep(0.1)
        
        print("=" * 60)
        print("BACKTEST COMPLETED")
        print("=" * 60)
        print(f"Total Positions Created: {positions_created}")
        print(f"Total Positions Closed: {positions_closed}")
        print(f"Monitoring Cycles: {monitoring_cycles}")
        print(f"Success Rate: {(positions_closed/positions_created*100):.1f}%" if positions_created > 0 else "N/A")
        
        # Get final statistics
        try:
            overview = bot.get_analytics_summary(30)
            if overview and 'portfolio_overview' in overview:
                perf = overview['portfolio_overview'].get('performance_summary', {})
                print(f"\nFinal Performance:")
                print(f"  Total Trades: {perf.get('total_trades', 0)}")
                print(f"  Win Rate: {perf.get('win_rate', 0):.1f}%")
                print(f"  Total P&L: Rs {perf.get('total_pnl', 0):,.2f}")
        except Exception as e:
            print(f"Error getting final stats: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Backtest failed: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        bot.close()

def main():
    """Main function"""
    print("FIXED BACKTEST DEMONSTRATION")
    print("=" * 60)
    print("This version includes proper monitoring and position closing")
    print()
    
    # Run a short backtest (last 7 days)
    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    
    success = run_fixed_backtest(start_date, end_date)
    
    if success:
        print("\n✅ Fixed backtest completed successfully!")
        print("✅ Positions should now show CLOSED status with P&L")
    else:
        print("\n❌ Fixed backtest failed")

if __name__ == "__main__":
    main()