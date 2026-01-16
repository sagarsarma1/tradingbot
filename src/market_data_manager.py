"""
Market Data Manager for Options Trading
Real-time data fetching, processing, and caching
"""

import sys
import os
import json
import time
import math
from datetime import datetime, timedelta
from collections import defaultdict, deque
import threading
import logging

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from upstox_client_wrapper import UpstoxClient


class MarketDataManager:
    """Manages real-time market data for options trading"""
    
    def __init__(self):
        self.client = UpstoxClient()
        self.cache = {}
        self.data_history = defaultdict(lambda: deque(maxlen=1000))
        self.subscriptions = set()
        self.update_thread = None
        self.is_running = False
        self.logger = logging.getLogger(__name__)
        self.instrument_key = os.getenv('NIFTY_INSTRUMENT_KEY', 'NSE_INDEX:NIFTY 50')
        self.force_simulation = os.getenv('FORCE_SIMULATION', 'FALSE').upper() == 'TRUE'

    def _extract_quote_price(self, quote_payload):
        """Extract a usable price from a Upstox quote payload"""
        if not quote_payload:
            return None
        for key in ("last_price", "ltp", "close", "open"):
            value = quote_payload.get(key)
            if value is not None:
                try:
                    return float(value)
                except (TypeError, ValueError):
                    continue
        return None

    def _should_use_live_data(self):
        return not self.client.config.get('sandbox', True) and not self.force_simulation

    def _extract_leg(self, entry, candidates):
        for candidate in candidates:
            leg = entry.get(candidate)
            if leg:
                return leg
        return {}

    def _extract_option_metric(self, leg, keys, default=0.0):
        for key in keys:
            if key in leg and leg[key] is not None:
                try:
                    return float(leg[key])
                except (TypeError, ValueError):
                    continue
        return default

    def _format_option_chain_from_upstox(self, payload, expiry):
        if not payload or 'data' not in payload:
            return []
        formatted = []
        option_entries = payload.get('data') or []
        for entry in option_entries:
            strike = entry.get('strike_price') or entry.get('strikePrice') or entry.get('strike')
            if strike is None:
                continue
            call_leg = self._extract_leg(entry, ['call', 'call_option', 'CE']) or {}
            put_leg = self._extract_leg(entry, ['put', 'put_option', 'PE']) or {}
            formatted.append({
                'strike': float(strike),
                'call_price': self._extract_option_metric(call_leg, ['ltp', 'last_price', 'close']),
                'put_price': self._extract_option_metric(put_leg, ['ltp', 'last_price', 'close']),
                'call_bid_price': self._extract_option_metric(call_leg, ['bid_price', 'bid']),
                'call_ask_price': self._extract_option_metric(call_leg, ['ask_price', 'ask']),
                'put_bid_price': self._extract_option_metric(put_leg, ['bid_price', 'bid']),
                'put_ask_price': self._extract_option_metric(put_leg, ['ask_price', 'ask']),
                'call_delta': self._extract_option_metric(call_leg, ['delta'], 0.0),
                'put_delta': self._extract_option_metric(put_leg, ['delta'], 0.0),
                'call_iv': self._extract_option_metric(call_leg, ['implied_volatility', 'iv'], 0.0),
                'put_iv': self._extract_option_metric(put_leg, ['implied_volatility', 'iv'], 0.0),
                'call_oi': self._extract_option_metric(call_leg, ['open_interest', 'oi'], 0.0),
                'put_oi': self._extract_option_metric(put_leg, ['open_interest', 'oi'], 0.0),
                'call_volume': self._extract_option_metric(call_leg, ['volume', 'trade_volume'], 0.0),
                'put_volume': self._extract_option_metric(put_leg, ['volume', 'trade_volume'], 0.0),
                'call_instrument_token': call_leg.get('instrument_token') or call_leg.get('instrumentKey'),
                'put_instrument_token': put_leg.get('instrument_token') or put_leg.get('instrumentKey'),
                'expiry': expiry,
                'source': 'sandbox'
            })
        return formatted
        
    def _extract_quote_price_from_response(self, response):
        if not response:
            return None
        data = response.get('json', {}).get('data', {})
        payload = data.get(self.instrument_key)
        return self._extract_quote_price(payload) if payload else None

    def get_live_nifty_price(self):
        """Fetch current Nifty price with caching"""
        mode = "live" if self._should_use_live_data() else "sandbox"
        cache_key = f"nifty_price_{mode}"
        cache_time = self.cache.get(f"{cache_key}_time", 0)
        cache_ttl = 1 if self._should_use_live_data() else 5

        # Return cached data if still fresh
        if time.time() - cache_time < cache_ttl:
            return self.cache.get(cache_key, 25818)

        # Attempt live quote first
        if self._should_use_live_data():
            try:
                quote_response = self.client.get_market_quote(self.instrument_key)
                price = self._extract_quote_price_from_response(quote_response)
                if price:
                    self.cache[cache_key] = price
                    self.cache[f"{cache_key}_time"] = time.time()
                    return price
            except Exception as api_error:
                self.logger.error(f"Live quote fetch failed: {api_error}")

        # Fallback to simulation when live data is unavailable
        try:
            base_price = self.cache.get(cache_key, 25818)
            import random
            movement = random.uniform(-0.002, 0.002)  # ±0.2%
            current_price = base_price * (1 + movement)

            self.cache[cache_key] = current_price
            self.cache[f"{cache_key}_time"] = time.time()

            return current_price

        except Exception as e:
            self.logger.error(f"Error generating simulated Nifty price: {e}")
            return self.cache.get(cache_key, 25818)
    
    def get_option_chain_live(self, symbol="NIFTY", expiry=None):
        """Fetch live option chain data"""
        try:
            if not expiry:
                # Get next Friday expiry
                expiry = self.get_next_expiry_date()
            
            # Check cache first
            mode = "live" if self._should_use_live_data() else "sandbox"
            cache_key = f"option_chain_{expiry}_{mode}"
            cache_time = self.cache.get(f"{cache_key}_time", 0)
            
            if time.time() - cache_time < 30:  # 30 second cache
                return self.cache.get(cache_key, [])
            
            option_chain = []

            if self._should_use_live_data():
                api_payload = self.client.get_option_chain(self.instrument_key, expiry)
                option_chain = self._format_option_chain_from_upstox(api_payload, expiry)
                if option_chain:
                    self.logger.info("Loaded option chain from Upstox live endpoint")

            if not option_chain:
                current_price = self.get_live_nifty_price()
                option_chain = self.generate_realistic_option_chain(current_price, expiry)
            
            # Cache the result
            self.cache[cache_key] = option_chain
            self.cache[f"{cache_key}_time"] = time.time()
            
            return option_chain
            
        except Exception as e:
            print(f"Error fetching option chain: {e}")
            return []
    
    def generate_realistic_option_chain(self, underlying_price, expiry):
        """Generate realistic option chain data"""
        try:
            expiry_date = datetime.strptime(expiry, "%Y-%m-%d")
            days_to_expiry = max((expiry_date - datetime.now()).days, 1)
        except Exception:
            days_to_expiry = 7
        time_to_expiry = days_to_expiry / 365.0
        
        # Determine strike range
        atm_strike = round(underlying_price / 100) * 100
        strikes = []
        
        # Generate strikes from 10% below to 10% above
        for i in range(-20, 21):  # 41 strikes
            strike = atm_strike + (i * 100)
            if 0.9 * underlying_price <= strike <= 1.1 * underlying_price:
                strikes.append(strike)
        
        option_chain = []
        
        for strike in strikes:
            # Calculate IV with volatility smile
            moneyness = strike / underlying_price
            base_iv = 0.20  # 20% base IV
            
            # Volatility smile effect
            if moneyness < 0.95:
                iv = base_iv * 1.15  # Higher IV for OTM puts
            elif moneyness > 1.05:
                iv = base_iv * 1.15  # Higher IV for OTM calls
            else:
                iv = base_iv  # ATM volatility
            
            # Add some random IV variation
            import random
            iv *= (1 + random.uniform(-0.1, 0.1))
            
            # Calculate option prices using Black-Scholes
            call_price = self.black_scholes_call(underlying_price, strike, time_to_expiry, iv)
            put_price = self.black_scholes_put(underlying_price, strike, time_to_expiry, iv)
            
            # Calculate Greeks
            call_delta = self.calculate_delta(underlying_price, strike, time_to_expiry, iv, True)
            put_delta = self.calculate_delta(underlying_price, strike, time_to_expiry, iv, False)
            call_gamma = self.calculate_gamma(underlying_price, strike, time_to_expiry, iv)
            put_gamma = self.calculate_gamma(underlying_price, strike, time_to_expiry, iv)
            call_theta = self.calculate_theta(underlying_price, strike, time_to_expiry, iv, True)
            put_theta = self.calculate_theta(underlying_price, strike, time_to_expiry, iv, False)
            call_vega = self.calculate_vega(underlying_price, strike, time_to_expiry, iv)
            put_vega = self.calculate_vega(underlying_price, strike, time_to_expiry, iv)
            
            # Simulate volume and OI
            base_volume = max(100, int(10000 * math.exp(-abs(strike - atm_strike) / 500)))
            base_oi = max(500, int(50000 * math.exp(-abs(strike - atm_strike) / 400)))
            
            option_chain.append({
                'strike': strike,
                'call_price': round(call_price, 2),
                'put_price': round(put_price, 2),
                'call_iv': round(iv * 100, 2),  # Convert to percentage
                'put_iv': round(iv * 100, 2),
                'call_delta': round(call_delta, 4),
                'put_delta': round(put_delta, 4),
                'call_gamma': round(call_gamma, 6),
                'put_gamma': round(put_gamma, 6),
                'call_theta': round(call_theta, 2),
                'put_theta': round(put_theta, 2),
                'call_vega': round(call_vega, 2),
                'put_vega': round(put_vega, 2),
                'call_volume': base_volume + random.randint(-100, 300),
                'put_volume': base_volume + random.randint(-100, 300),
                'call_oi': base_oi + random.randint(-1000, 2000),
                'put_oi': base_oi + random.randint(-1000, 2000),
                'call_bid_price': round(call_price * 0.995, 2),
                'call_ask_price': round(call_price * 1.005, 2),
                'put_bid_price': round(put_price * 0.995, 2),
                'put_ask_price': round(put_price * 1.005, 2),
                'expiry': expiry,
                'moneyness': moneyness,
                'time_to_expiry': time_to_expiry,
                'call_instrument_token': f"SIM-CALL-{strike}",
                'put_instrument_token': f"SIM-PUT-{strike}",
                'source': 'simulation'
            })
        
        return option_chain
    
    def get_next_expiry_date(self):
        """Get next Friday expiry date"""
        today = datetime.now()
        days_ahead = 4 - today.weekday()  # Friday is 4
        
        if days_ahead <= 0:  # Target day already happened this week
            days_ahead += 7
        
        next_expiry = today + timedelta(days=days_ahead)
        return next_expiry.strftime("%Y-%m-%d")
    
    def get_weekly_expiry_dates(self, weeks=4):
        """Get weekly expiry dates for next N weeks"""
        expiry_dates = []
        today = datetime.now()
        
        for week in range(weeks):
            # Calculate expiry for each week
            days_ahead = (4 - today.weekday()) + (week * 7)
            if days_ahead <= 0:
                days_ahead += 7
            
            expiry_date = today + timedelta(days=days_ahead)
            expiry_dates.append(expiry_date.strftime("%Y-%m-%d"))
        
        return expiry_dates
    
    def find_atm_strike(self, option_chain):
        """Find At-The-Money strike from option chain"""
        if not option_chain:
            return None
        
        current_price = self.get_live_nifty_price()
        return round(current_price / 100) * 100
    
    def calculate_spread_metrics(self, option_chain, strike):
        """Calculate bid-ask spread and liquidity metrics"""
        try:
            option = next((opt for opt in option_chain if opt['strike'] == strike), None)
            if not option:
                return None
            
            # Simulate bid-ask spread (1-2% of option price)
            import random
            spread_pct = random.uniform(0.01, 0.02)
            
            call_spread = option['call_price'] * spread_pct
            put_spread = option['put_price'] * spread_pct
            
            # Calculate liquidity score based on volume and OI
            call_liquidity = min(option['call_volume'] + option['call_oi'] / 100, 100)
            put_liquidity = min(option['put_volume'] + option['put_oi'] / 100, 100)
            
            return {
                'call_bid': option['call_price'] - call_spread / 2,
                'call_ask': option['call_price'] + call_spread / 2,
                'put_bid': option['put_price'] - put_spread / 2,
                'put_ask': option['put_price'] + put_spread / 2,
                'call_liquidity_score': call_liquidity,
                'put_liquidity_score': put_liquidity,
                'total_spread': call_spread + put_spread
            }
            
        except Exception as e:
            print(f"Error calculating spread metrics: {e}")
            return None
    
    def monitor_market_changes(self, callback, interval=60):
        """Monitor market changes and trigger callbacks"""
        def monitoring_loop():
            last_prices = {}
            
            while self.is_running:
                try:
                    current_price = self.get_live_nifty_price()
                    option_chain = self.get_option_chain_live()
                    
                    # Check for significant price changes
                    if 'nifty' in last_prices:
                        price_change = abs(current_price - last_prices['nifty']) / last_prices['nifty']
                        if price_change > 0.005:  # 0.5% change
                            callback('price_change', {
                                'old_price': last_prices['nifty'],
                                'new_price': current_price,
                                'change_pct': price_change * 100
                            })
                    
                    # Check for IV changes
                    if option_chain:
                        atm_strike = self.find_atm_strike(option_chain)
                        atm_option = next((opt for opt in option_chain if opt['strike'] == atm_strike), None)
                        
                        if atm_option and 'atm_iv' in last_prices:
                            iv_change = abs(atm_option['call_iv'] - last_prices['atm_iv'])
                            if iv_change > 1.0:  # 1% IV change
                                callback('iv_change', {
                                    'old_iv': last_prices['atm_iv'],
                                    'new_iv': atm_option['call_iv'],
                                    'strike': atm_strike
                                })
                    
                    # Update last prices
                    last_prices['nifty'] = current_price
                    if option_chain:
                        atm_strike = self.find_atm_strike(option_chain)
                        atm_option = next((opt for opt in option_chain if opt['strike'] == atm_strike), None)
                        if atm_option:
                            last_prices['atm_iv'] = atm_option['call_iv']
                    
                    time.sleep(interval)
                    
                except Exception as e:
                    print(f"Market monitoring error: {e}")
                    time.sleep(interval)
        
        self.is_running = True
        self.update_thread = threading.Thread(target=monitoring_loop, daemon=True)
        self.update_thread.start()
    
    def stop_monitoring(self):
        """Stop market monitoring"""
        self.is_running = False
        if self.update_thread:
            self.update_thread.join(timeout=5)
    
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
    
    def calculate_gamma(self, S, K, T, sigma):
        """Calculate option gamma"""
        if T <= 0 or sigma <= 0:
            return 0
        
        d1 = (math.log(S/K) + (sigma**2/2)*T) / (sigma*math.sqrt(T))
        return self.norm_pdf(d1) / (S * sigma * math.sqrt(T))
    
    def calculate_theta(self, S, K, T, sigma, is_call):
        """Calculate option theta"""
        if T <= 0:
            return 0
        
        d1 = (math.log(S/K) + (sigma**2/2)*T) / (sigma*math.sqrt(T))
        d2 = d1 - sigma*math.sqrt(T)
        
        term1 = -S * self.norm_pdf(d1) * sigma / (2 * math.sqrt(T))
        
        if is_call:
            theta = term1 - 0.05 * K * self.norm_cdf(d2) * math.exp(-0.05 * T)
        else:
            theta = term1 + 0.05 * K * self.norm_cdf(-d2) * math.exp(-0.05 * T)
        
        return theta / 365  # Convert to daily theta
    
    def calculate_vega(self, S, K, T, sigma):
        """Calculate option vega"""
        if T <= 0 or sigma <= 0:
            return 0
        
        d1 = (math.log(S/K) + (sigma**2/2)*T) / (sigma*math.sqrt(T))
        return S * self.norm_pdf(d1) * math.sqrt(T) / 100  # Per 1% vol change
    
    def norm_cdf(self, x):
        """Cumulative standard normal distribution"""
        return (1.0 + math.erf(x / math.sqrt(2.0))) / 2.0
    
    def norm_pdf(self, x):
        """Standard normal probability density function"""
        return math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


# Example usage and testing
if __name__ == "__main__":
    mdm = MarketDataManager()
    
    print("Market Data Manager Test")
    print("="*30)
    
    # Test current Nifty price
    nifty_price = mdm.get_live_nifty_price()
    print(f"Current Nifty: {nifty_price:.2f}")
    
    # Test option chain
    expiry = mdm.get_next_expiry_date()
    print(f"Next expiry: {expiry}")
    
    option_chain = mdm.get_option_chain_live(expiry=expiry)
    print(f"Option chain entries: {len(option_chain)}")
    
    if option_chain:
        atm_strike = mdm.find_atm_strike(option_chain)
        print(f"ATM Strike: {atm_strike}")
        
        # Show ATM options
        atm_call = next((opt for opt in option_chain if opt['strike'] == atm_strike), None)
        if atm_call:
            print(f"ATM Call: {atm_call['call_price']:.2f}, IV: {atm_call['call_iv']:.1f}%, Delta: {atm_call['call_delta']:.3f}")
        
        atm_put = next((opt for opt in option_chain if opt['strike'] == atm_strike), None)
        if atm_put:
            print(f"ATM Put: {atm_put['put_price']:.2f}, IV: {atm_put['put_iv']:.1f}%, Delta: {atm_put['put_delta']:.3f}")
    
    # Test spread metrics
    if option_chain and atm_strike:
        spread_metrics = mdm.calculate_spread_metrics(option_chain, atm_strike)
        if spread_metrics:
            print(f"Call Spread: {spread_metrics['call_bid']:.2f} - {spread_metrics['call_ask']:.2f}")
            print(f"Put Spread: {spread_metrics['put_bid']:.2f} - {spread_metrics['put_ask']:.2f}")
