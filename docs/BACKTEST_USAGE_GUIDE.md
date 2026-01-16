# Delta Neutral Straddle Backtest Usage Guide

This guide explains how to run backtests for the Delta Neutral Straddle trading strategy using the new generic backtest runner.

## Quick Start

### Basic Usage

Run a backtest for a specific date range using month and year:

```bash
# Run backtest from February 2025 to November 2025
python generic_backtest_runner.py --from-month 2 --from-year 2025 --to-month 11 --to-year 2025

# Run backtest for the last 6 months
python generic_backtest_runner.py --months-back 6

# Run backtest for full year 2024
python generic_backtest_runner.py --from-month 1 --from-year 2024 --to-month 12 --to-year 2024
```

### Command Line Options

#### Date Range Options
- `--from-month`: Start month (1-12)
- `--from-year`: Start year (2020-2030)
- `--to-month`: End month (1-12)
- `--to-year`: End year (2020-2030)

#### Alternative Date Specification
- `--months-back`: Number of months back from current date

#### Other Options
- `--initial-capital`: Initial capital amount (default: 100000)

## Examples

### 1. Recent 3-Month Backtest
```bash
python generic_backtest_runner.py --months-back 3
```
This runs a backtest for the last 3 months from the current date.

### 2. Specific Quarter
```bash
python generic_backtest_runner.py --from-month 1 --from-year 2025 --to-month 3 --to-year 2025
```
This runs a backtest for Q1 2025 (January to March).

### 3. Full Year Analysis
```bash
python generic_backtest_runner.py --from-month 1 --from-year 2024 --to-month 12 --to-year 2024
```
This runs a backtest for the entire year 2024.

### 4. Custom Capital Amount
```bash
python generic_backtest_runner.py --from-month 6 --from-year 2024 --to-month 12 --to-year 2024 --initial-capital 500000
```
This runs a 6-month backtest in 2024 with Rs 5,00,000 initial capital.

## Backtest Features

### Strategy: Delta Neutral Straddle
- **Entry**: Creates ATM straddle positions (Call + Put at same strike)
- **Risk Management**: Monitors delta deviation, price movement, and expiry proximity
- **Exit Conditions**: 
  - Delta deviation > 15%
  - Price movement > 1%
  - 2 days before expiry

### Database Integration
- Full PostgreSQL integration
- Comprehensive analytics and reporting
- Position tracking and trade history
- Risk metrics monitoring
- Daily P&L analysis

### Performance Metrics
- Total return percentage
- Maximum drawdown
- Win rate and profit factor
- Average win/loss amounts
- Sharpe ratio and volatility
- Trade statistics

## Output Format

The backtest runner provides comprehensive output:

### 1. Portfolio Overview
- Total trades executed
- Win rate percentage
- Total P&L and breakdown
- Winning vs losing trades
- Average win/loss amounts

### 2. Position Analysis
- Total positions created
- Open vs closed positions
- Recent position details with P&L

### 3. Daily P&L Analysis
- Trading days covered
- Daily performance breakdown
- Best and worst days
- Win rate by day

### 4. Summary & Recommendations
- Overall performance assessment
- Strategy optimization suggestions
- Risk management insights

## File Structure

After cleanup, the essential files are:

### Core Files (Active Use)
```
src/
├── config.py                          # Configuration settings
├── backtest_engine.py                 # Core backtest engine
├── delta_neutral_straddle_bot.py      # Main trading bot
├── market_data_manager.py             # Market data management
├── database_manager_fixed_v2.py       # Database operations
├── enhanced_trading_bot_fixed_v2.py   # Enhanced bot with DB
├── analytics_engine.py                # Performance analytics
├── upstox_client_wrapper.py           # API wrapper
├── generic_backtest_runner.py         # NEW generic backtest runner
└── environment files (.env, .env.sample, .env.template)
```

### Archived Files (Reference Only)
```
src/archive/
├── old_versions/          # Previous file versions
├── test_files/           # Testing and validation files
├── setup_scripts/        # One-time setup scripts
├── demo_files/           # Demonstration files
└── one_time_use_scripts/ # Rarely needed utilities
```

## Database Schema

The backtest uses PostgreSQL with the following key tables:

- **positions**: Trading positions with entry/exit details
- **trades**: Individual trade records
- **market_data**: Historical option chain data
- **risk_metrics**: Portfolio risk measurements
- **strategy_performance**: Strategy-level analytics

## Error Handling

The generic backtest runner includes robust error handling:

- **Date Validation**: Ensures valid month/year combinations
- **Range Validation**: Prevents impossible date ranges
- **Database Connection**: Handles connection failures gracefully
- **Results Validation**: Checks for valid backtest results

## Troubleshooting

### Common Issues

1. **Invalid Date Range**
   ```
   Error: Start date must be before end date
   ```
   **Solution**: Ensure --from-month/year is before --to-month/year

2. **Short Duration**
   ```
   Error: Backtest period must be at least 30 days
   ```
   **Solution**: Use a longer date range

3. **Database Connection**
   ```
   Error: Could not connect to database
   ```
   **Solution**: Check PostgreSQL connection and .env configuration

4. **No Data Available**
   ```
   No portfolio overview data available
   ```
   **Solution**: Ensure database has data for the specified period

### Database Setup

If you need to set up the database:

1. Ensure PostgreSQL is installed and running
2. Configure `.env` file with database credentials
3. Run database setup if needed (see archived setup scripts)

## Performance Considerations

### Memory Usage
- Backtests generate simulated market data
- Large date ranges may require more memory
- Consider using shorter periods for initial testing

### Execution Time
- More trading days = longer execution time
- Database operations add overhead
- Typical execution: 1-5 minutes per month of data

### Recommended Periods
- **Short-term**: 1-3 months (quick testing)
- **Medium-term**: 6-12 months (strategy validation)
- **Long-term**: 1-3 years (comprehensive analysis)

## Advanced Usage

### Custom Analysis
The generic backtest runner can be extended for custom analysis:

1. Modify the `display_results()` method
2. Add custom metrics calculation
3. Implement additional reporting features

### Integration
The backtest engine can be integrated into larger systems:

1. Import `GenericBacktestRunner` class
2. Use `run_backtest()` method programmatically
3. Access results through bot database queries

## Support

For issues or questions:

1. Check the archive directory for reference files
2. Review the database schema for data structure
3. Examine the core engine files for implementation details
4. Use the existing test files for usage examples

---

**Note**: This guide covers the generic backtest runner. For detailed strategy logic, refer to the individual component files in the main directory.