"""
Analytics Engine for Trading Bot
Advanced analytics and reporting using PostgreSQL database
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import logging

from database_manager import DatabaseManager

logger = logging.getLogger(__name__)


class AnalyticsEngine:
    """Advanced analytics engine for trading performance analysis"""
    
    def __init__(self, db_manager=None):
        self.db = db_manager or DatabaseManager()
    
    def get_portfolio_overview(self, days=30):
        """Get comprehensive portfolio overview"""
        try:
            # Get basic metrics
            performance = self.db.get_performance_summary(days)
            
            # Get daily P&L
            daily_pnl = self.db.get_daily_pnl(days)
            
            # Get active positions
            active_positions = self.db.get_open_positions()
            
            # Calculate additional metrics
            if daily_pnl:
                df_pnl = pd.DataFrame([{
                    'date': row['trade_date'],
                    'pnl': float(row['daily_pnl'] or 0),
                    'trades': row['trades_count']
                } for row in daily_pnl])
                
                df_pnl['date'] = pd.to_datetime(df_pnl['date'])
                df_pnl = df_pnl.sort_values('date')
                
                # Calculate cumulative P&L
                df_pnl['cumulative_pnl'] = df_pnl['pnl'].cumsum()
                
                # Calculate running max and drawdown
                df_pnl['running_max'] = df_pnl['cumulative_pnl'].expanding().max()
                df_pnl['drawdown'] = (df_pnl['cumulative_pnl'] - df_pnl['running_max']) / df_pnl['running_max'] * 100
                max_drawdown = df_pnl['drawdown'].min()
                
                # Calculate volatility
                daily_returns = df_pnl['pnl'].pct_change().dropna()
                volatility = daily_returns.std() * np.sqrt(252) * 100 if len(daily_returns) > 1 else 0
                
                # Calculate Sharpe ratio
                risk_free_rate = 0.06  # 6% annual
                total_return = (df_pnl['cumulative_pnl'].iloc[-1] / 100000) * 100 if len(df_pnl) > 0 else 0
                sharpe_ratio = (total_return/100 - risk_free_rate) / (volatility/100) if volatility > 0 else 0
                
            else:
                max_drawdown = 0
                volatility = 0
                sharpe_ratio = 0
                df_pnl = pd.DataFrame()
            
            # Get risk metrics
            risk_metrics = self.db.get_risk_metrics_history(7)
            
            return {
                'period_days': days,
                'performance_summary': performance,
                'daily_pnl': df_pnl.to_dict('records') if not df_pnl.empty else [],
                'active_positions': len(active_positions),
                'max_drawdown': round(max_drawdown, 2),
                'volatility': round(volatility, 2),
                'sharpe_ratio': round(sharpe_ratio, 2),
                'risk_metrics': risk_metrics[:10] if risk_metrics else []
            }
            
        except Exception as e:
            logger.error(f"Error generating portfolio overview: {e}")
            return {}
    
    def get_strategy_performance(self, strategy_name='delta_neutral_straddle', days=30):
        """Get detailed strategy performance analysis"""
        try:
            # Get strategy-specific positions
            query = """
                SELECT 
                    position_id,
                    symbol,
                    strike_price,
                    expiry_date,
                    entry_timestamp,
                    exit_timestamp,
                    entry_price,
                    exit_price,
                    pnl,
                    exit_reason,
                    status,
                    (exit_timestamp - entry_timestamp) as duration
                FROM positions 
                WHERE strategy_name = %s
                AND entry_timestamp >= CURRENT_DATE - INTERVAL '%s days'
                ORDER BY entry_timestamp
            """ % ('%s', days)
            
            positions = self.db.execute_query(query, [strategy_name], fetch=True)
            
            if not positions:
                return {'message': 'No positions found for this strategy'}
            
            # Convert to DataFrame for analysis
            df = pd.DataFrame([{
                'position_id': row['position_id'],
                'symbol': row['symbol'],
                'strike': float(row['strike_price']),
                'entry_date': row['entry_timestamp'],
                'exit_date': row['exit_timestamp'],
                'entry_price': float(row['entry_price']),
                'exit_price': float(row['exit_price']) if row['exit_price'] else None,
                'pnl': float(row['pnl']) if row['pnl'] else None,
                'exit_reason': row['exit_reason'],
                'status': row['status'],
                'duration_hours': (row['duration'].total_seconds() / 3600) if row['duration'] else None
            } for row in positions])
            
            # Calculate metrics
            closed_positions = df[df['status'] == 'CLOSED']
            
            if closed_positions.empty:
                return {'message': 'No closed positions to analyze'}
            
            # Basic statistics
            total_trades = len(closed_positions)
            winning_trades = len(closed_positions[closed_positions['pnl'] > 0])
            losing_trades = len(closed_positions[closed_positions['pnl'] <= 0])
            win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
            
            avg_win = closed_positions[closed_positions['pnl'] > 0]['pnl'].mean() if winning_trades > 0 else 0
            avg_loss = closed_positions[closed_positions['pnl'] <= 0]['pnl'].mean() if losing_trades > 0 else 0
            
            profit_factor = abs(avg_win * winning_trades / (avg_loss * losing_trades)) if losing_trades > 0 and avg_loss != 0 else float('inf')
            
            total_pnl = closed_positions['pnl'].sum()
            avg_trade_pnl = closed_positions['pnl'].mean()
            
            # Duration analysis
            if 'duration_hours' in closed_positions.columns:
                avg_duration = closed_positions['duration_hours'].mean()
                min_duration = closed_positions['duration_hours'].min()
                max_duration = closed_positions['duration_hours'].max()
            else:
                avg_duration = min_duration = max_duration = 0
            
            # Strike analysis
            strike_analysis = closed_positions.groupby('strike')['pnl'].agg(['count', 'sum', 'mean']).round(2)
            
            # Exit reason analysis
            exit_reason_analysis = closed_positions.groupby('exit_reason')['pnl'].agg(['count', 'sum', 'mean']).round(2)
            
            # Monthly performance
            closed_positions['month'] = closed_positions['exit_date'].dt.to_period('M')
            monthly_performance = closed_positions.groupby('month')['pnl'].agg(['count', 'sum', 'mean']).round(2)
            
            return {
                'strategy_name': strategy_name,
                'period_days': days,
                'total_trades': total_trades,
                'winning_trades': winning_trades,
                'losing_trades': losing_trades,
                'win_rate': round(win_rate, 2),
                'total_pnl': round(total_pnl, 2),
                'avg_trade_pnl': round(avg_trade_pnl, 2),
                'avg_win': round(avg_win, 2),
                'avg_loss': round(avg_loss, 2),
                'profit_factor': round(profit_factor, 2),
                'avg_duration_hours': round(avg_duration, 1),
                'min_duration_hours': round(min_duration, 1),
                'max_duration_hours': round(max_duration, 1),
                'strike_analysis': strike_analysis.to_dict('index'),
                'exit_reason_analysis': exit_reason_analysis.to_dict('index'),
                'monthly_performance': monthly_performance.to_dict('index')
            }
            
        except Exception as e:
            logger.error(f"Error generating strategy performance: {e}")
            return {'error': str(e)}
    
    def get_risk_analysis(self, days=30):
        """Comprehensive risk analysis"""
        try:
            # Get daily P&L
            daily_pnl = self.db.get_daily_pnl(days)
            
            if not daily_pnl:
                return {'message': 'No data available for risk analysis'}
            
            df = pd.DataFrame([{
                'date': row['trade_date'],
                'pnl': float(row['daily_pnl'] or 0),
                'trades': row['trades_count']
            } for row in daily_pnl])
            
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
            
            # Calculate various risk metrics
            df['cumulative_pnl'] = df['pnl'].cumsum()
            df['running_max'] = df['cumulative_pnl'].expanding().max()
            df['drawdown'] = (df['cumulative_pnl'] - df['running_max']) / df['running_max'] * 100
            
            # Risk metrics
            max_drawdown = df['drawdown'].min()
            current_drawdown = df['drawdown'].iloc[-1]
            
            # Value at Risk (VaR) - 95% confidence
            daily_returns = df['pnl'].pct_change().dropna()
            var_95 = np.percentile(daily_returns, 5) if len(daily_returns) > 0 else 0
            var_99 = np.percentile(daily_returns, 1) if len(daily_returns) > 0 else 0
            
            # Conditional VaR (Expected Shortfall)
            cvar_95 = daily_returns[daily_returns <= var_95].mean() if len(daily_returns) > 0 and len(daily_returns[daily_returns <= var_95]) > 0 else 0
            
            # Volatility
            volatility = daily_returns.std() * np.sqrt(252) * 100 if len(daily_returns) > 1 else 0
            
            # Maximum adverse excursion and maximum favorable excursion
            if len(df) > 1:
                rolling_max = df['cumulative_pnl'].expanding().max()
                mae = ((df['cumulative_pnl'] - rolling_max) / rolling_max * 100).min()
                mfe = ((rolling_max - df['cumulative_pnl']) / rolling_max * 100).max()
            else:
                mae = mfe = 0
            
            # Consecutive losses
            consecutive_losses = self._calculate_consecutive_losses(df['pnl'])
            
            # Risk-adjusted returns
            total_return = (df['cumulative_pnl'].iloc[-1] / 100000) * 100 if len(df) > 0 else 0
            risk_free_rate = 0.06
            sharpe_ratio = (total_return/100 - risk_free_rate) / (volatility/100) if volatility > 0 else 0
            
            return {
                'period_days': days,
                'max_drawdown': round(max_drawdown, 2),
                'current_drawdown': round(current_drawdown, 2),
                'volatility': round(volatility, 2),
                'var_95': round(var_95 * 100, 2),  # Convert to percentage
                'var_99': round(var_99 * 100, 2),
                'cvar_95': round(cvar_95 * 100, 2),
                'maximum_adverse_excursion': round(mae, 2),
                'maximum_favorable_excursion': round(mfe, 2),
                'consecutive_losses_max': consecutive_losses['max'],
                'consecutive_losses_current': consecutive_losses['current'],
                'sharpe_ratio': round(sharpe_ratio, 2),
                'total_return': round(total_return, 2)
            }
            
        except Exception as e:
            logger.error(f"Error generating risk analysis: {e}")
            return {'error': str(e)}
    
    def _calculate_consecutive_losses(self, pnl_series):
        """Calculate consecutive losses statistics"""
        losses = (pnl_series < 0).astype(int)
        
        if losses.sum() == 0:
            return {'max': 0, 'current': 0}
        
        # Find consecutive loss sequences
        loss_sequences = []
        current_sequence = 0
        
        for loss in losses:
            if loss == 1:
                current_sequence += 1
            else:
                if current_sequence > 0:
                    loss_sequences.append(current_sequence)
                current_sequence = 0
        
        # Don't forget the last sequence
        if current_sequence > 0:
            loss_sequences.append(current_sequence)
        
        max_consecutive = max(loss_sequences) if loss_sequences else 0
        current_consecutive = current_sequence
        
        return {
            'max': max_consecutive,
            'current': current_consecutive
        }
    
    def get_market_analysis(self, days=7):
        """Analyze market conditions and their impact on strategy"""
        try:
            # Get market data
            query = """
                SELECT * FROM market_data 
                WHERE timestamp >= CURRENT_DATE - INTERVAL '%s days'
                ORDER BY timestamp
            """ % days
            
            market_data = self.db.execute_query(query, fetch=True)
            
            if not market_data:
                return {'message': 'No market data available'}
            
            # Convert to DataFrame
            df = pd.DataFrame([{
                'timestamp': row['timestamp'],
                'underlying_price': float(row['underlying_price'] or 0),
                'call_iv': float(row['call_iv'] or 0),
                'put_iv': float(row['put_iv'] or 0),
                'call_delta': float(row['call_delta'] or 0),
                'put_delta': float(row['put_delta'] or 0)
            } for row in market_data])
            
            # Calculate IV analysis
            df['iv_spread'] = abs(df['call_iv'] - df['put_iv'])
            df['net_delta'] = df['call_delta'] + df['put_delta']
            
            # Price movement analysis
            df['price_change'] = df['underlying_price'].pct_change()
            df['price_change_abs'] = abs(df['price_change'])
            
            # IV level analysis
            avg_call_iv = df['call_iv'].mean()
            avg_put_iv = df['put_iv'].mean()
            avg_iv_spread = df['iv_spread'].mean()
            
            # Volatility analysis
            iv_volatility = df['call_iv'].std()
            
            # Price movement statistics
            max_price_change = df['price_change_abs'].max()
            avg_price_change = df['price_change_abs'].mean()
            
            # Delta analysis
            avg_net_delta = df['net_delta'].mean()
            delta_volatility = df['net_delta'].std()
            
            return {
                'period_days': days,
                'avg_call_iv': round(avg_call_iv, 2),
                'avg_put_iv': round(avg_put_iv, 2),
                'avg_iv_spread': round(avg_iv_spread, 2),
                'iv_volatility': round(iv_volatility, 2),
                'max_price_change_pct': round(max_price_change * 100, 2),
                'avg_price_change_pct': round(avg_price_change * 100, 2),
                'avg_net_delta': round(avg_net_delta, 3),
                'delta_volatility': round(delta_volatility, 3),
                'data_points': len(df)
            }
            
        except Exception as e:
            logger.error(f"Error generating market analysis: {e}")
            return {'error': str(e)}
    
    def generate_performance_report(self, days=30):
        """Generate comprehensive performance report"""
        try:
            # Get all analytics
            portfolio_overview = self.get_portfolio_overview(days)
            strategy_performance = self.get_strategy_performance('delta_neutral_straddle', days)
            risk_analysis = self.get_risk_analysis(days)
            market_analysis = self.get_market_analysis(7)
            
            # Compile report
            report = {
                'report_date': datetime.now().isoformat(),
                'period_days': days,
                'portfolio_overview': portfolio_overview,
                'strategy_performance': strategy_performance,
                'risk_analysis': risk_analysis,
                'market_analysis': market_analysis
            }
            
            return report
            
        except Exception as e:
            logger.error(f"Error generating performance report: {e}")
            return {'error': str(e)}
    
    def export_trade_data(self, days=30, format='json'):
        """Export trade data for external analysis"""
        try:
            # Get trade data
            query = """
                SELECT 
                    p.position_id,
                    p.strategy_name,
                    p.symbol,
                    p.strike_price,
                    p.expiry_date,
                    p.option_type,
                    p.quantity,
                    p.entry_price,
                    p.entry_timestamp,
                    p.exit_price,
                    p.exit_timestamp,
                    p.exit_reason,
                    p.pnl,
                    p.status,
                    t.trade_id,
                    t.order_id,
                    t.transaction_type,
                    t.price as trade_price,
                    t.trade_timestamp,
                    t.commission
                FROM positions p
                LEFT JOIN trades t ON p.position_id = t.position_id
                WHERE p.entry_timestamp >= CURRENT_DATE - INTERVAL '%s days'
                ORDER BY p.entry_timestamp
            """ % days
            
            trades = self.db.execute_query(query, fetch=True)
            
            if not trades:
                return {'message': 'No trade data found'}
            
            # Convert to DataFrame
            df = pd.DataFrame([{
                'position_id': row['position_id'],
                'strategy': row['strategy_name'],
                'symbol': row['symbol'],
                'strike': float(row['strike_price']),
                'expiry': row['expiry_date'],
                'option_type': row['option_type'],
                'quantity': row['quantity'],
                'entry_price': float(row['entry_price']),
                'entry_time': row['entry_timestamp'],
                'exit_price': float(row['exit_price']) if row['exit_price'] else None,
                'exit_time': row['exit_timestamp'],
                'exit_reason': row['exit_reason'],
                'pnl': float(row['pnl']) if row['pnl'] else None,
                'status': row['status'],
                'trade_id': row['trade_id'],
                'order_id': row['order_id'],
                'transaction_type': row['transaction_type'],
                'trade_price': float(row['trade_price']) if row['trade_price'] else None,
                'trade_time': row['trade_timestamp'],
                'commission': float(row['commission']) if row['commission'] else 0
            } for row in trades])
            
            # Export in requested format
            if format.lower() == 'csv':
                return df.to_csv(index=False)
            elif format.lower() == 'excel':
                # For Excel, we'd need openpyxl, but let's return JSON for now
                return df.to_json(orient='records', date_format='iso')
            else:
                return df.to_json(orient='records', date_format='iso')
                
        except Exception as e:
            logger.error(f"Error exporting trade data: {e}")
            return {'error': str(e)}


# Example usage and testing
if __name__ == "__main__":
    # Initialize analytics engine
    analytics = AnalyticsEngine()
    
    try:
        # Generate portfolio overview
        overview = analytics.get_portfolio_overview(30)
        print("Portfolio Overview:", json.dumps(overview, indent=2, default=str))
        
        # Generate strategy performance
        strategy_perf = analytics.get_strategy_performance('delta_neutral_straddle', 30)
        print("\nStrategy Performance:", json.dumps(strategy_perf, indent=2, default=str))
        
        # Generate risk analysis
        risk = analytics.get_risk_analysis(30)
        print("\nRisk Analysis:", json.dumps(risk, indent=2, default=str))
        
        # Generate comprehensive report
        report = analytics.generate_performance_report(30)
        print("\nPerformance Report generated successfully")
        
    except Exception as e:
        print(f"Analytics error: {e}")