#!/usr/bin/env python3
"""
Fetch real-time NIFTY price using live exchange token
"""

import os
import sys

# Set environment to use live mode
os.environ['SANDBOX'] = 'FALSE'

# Add src directory to path
sys.path.append(os.path.dirname(__file__))

from market_data_manager import MarketDataManager

def main():
    try:
        # Initialize market data manager
        mdm = MarketDataManager()

        # Fetch current NIFTY price
        nifty_price = mdm.get_live_nifty_price()

        # Output only the price value
        print(f"{nifty_price:.2f}")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()