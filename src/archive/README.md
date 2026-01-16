# Archive Directory

This directory contains archived files that were moved to clean up the main `src/` directory. These files are no longer needed for daily operations but are kept for reference.

## Directory Structure

### `/old_versions/`
Contains previous versions of core files that have been superseded:
- `database_manager.py` - Old database manager (replaced by `database_manager_fixed_v2.py`)
- `database_manager_fixed.py` - Intermediate database manager version
- `enhanced_trading_bot_fixed.py` - Old enhanced bot (replaced by `enhanced_trading_bot_fixed_v2.py`)
- `enhanced_trading_bot_with_db.py` - Another old enhanced bot version

### `/test_files/`
Contains files used for testing and validation:
- Various backtest result files
- Connection test scripts
- Order placement tests
- PostgreSQL tests
- Other testing utilities

### `/setup_scripts/`
Contains one-time setup and installation scripts:
- Database setup scripts
- PostgreSQL installation scripts
- Configuration management scripts

### `/demo_files/`
Contains demonstration and example files:
- Trading bot demos
- Simple bot demonstrations

### `/one_time_use_scripts/`
Contains utility scripts that are rarely needed:
- Configuration backup/restore helpers
- Environment setup utilities
- Example usage scripts

## Why These Files Were Archived

1. **File Clutter Reduction**: The main directory had too many files making it difficult to identify essential vs. one-time use files.

2. **Version Control**: Old versions were moved to prevent confusion about which is the current version.

3. **Clear Purpose**: Only essential, actively used files remain in the main `src/` directory.

4. **Future Reference**: Archived files are preserved for reference if needed later.

## Current Essential Files (in main src/ directory)

- `config.py` - Core configuration
- `backtest_engine.py` - Main backtest engine
- `delta_neutral_straddle_bot.py` - Core trading bot
- `market_data_manager.py` - Market data management
- `database_manager_fixed_v2.py` - Latest database manager
- `enhanced_trading_bot_fixed_v2.py` - Latest enhanced bot
- `analytics_engine.py` - Analytics engine
- `upstox_client_wrapper.py` - API wrapper
- `generic_backtest_runner.py` - **NEW** Generic backtest runner
- Environment files (`.env`, `.env.sample`, `.env.template`)

## Accessing Archived Files

If you need to access any archived file for reference or recovery:

1. Navigate to the appropriate subdirectory in `src/archive/`
2. Find the file you need
3. Copy it back to the main `src/` directory if required

**Note**: Always use the latest versions when possible, as indicated in the main directory.