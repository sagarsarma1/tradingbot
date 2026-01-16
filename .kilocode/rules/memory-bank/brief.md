# Kilo Code Internal Memory Bank
## Trading Bot Project Brief

**Project**: TradingBots - Delta Neutral Straddle Options Trading System  
**Date**: 2025-12-19
**Status**: Active Development - Phase 2 (System Integration & Testing)

---

## PROJECT SUMMARY

## CURRENT PRIORITY (Complete Sandbox/Live Separation)
- **Focus**: Complete isolation between sandbox and live environments - when `SANDBOX=TRUE`, all operations use simulation/mock services; when `SANDBOX=FALSE`, all operations use real Upstox APIs.
- **Constraint**: No mixing of live and sandbox data within the same execution context.
- **Guardrails**: Environment-specific logic clearly separated, with sandbox using Black-Scholes simulation and live using real market data and execution.

### Objective
Develop an automated options trading bot that implements a delta neutral straddle strategy on NIFTY options using the Upstox trading platform with comprehensive database logging and risk management, now orchestrated by the GPT-5.1 Codex model for autonomous diagnostics and recovery.

### Current Phase
**Phase 2: System Integration & Testing**
- ✅ Database schema design and implementation
- ✅ Core trading logic development
- ✅ Market data integration
- ✅ Position monitoring framework
- 🔄 Exit logic debugging and optimization
- 📋 Performance testing and validation

---

## TECH STACK

### Core Technologies
| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| **Programming Language** | Python | 3.8+ | Primary development language |
| **Trading API** | Upstox API | v2 | Market data and order execution |
| **Database** | PostgreSQL | 14+ | Transaction and position logging |
| **Operating System** | Windows | 11 | Deployment environment |
| **Decision Engine** | GPT-5.1 Codex | 2025 release | Autonomous coordination & diagnostics |

### Key Libraries & Dependencies
- **psycopg2**: PostgreSQL database connectivity
- **requests**: HTTP client for API communication
- **pandas**: Data analysis and manipulation
- **numpy**: Numerical computations
- **python-dotenv**: Environment variable management
- **threading**: Multi-threaded monitoring
- **logging**: Comprehensive logging system

### Data Flow Architecture
```
Upstox API ↔ Trading Bot Engine ↔ PostgreSQL Database
     ↓              ↓                    ↓
Market Data → Strategy Logic → Position Tracking
     ↓              ↓                    ↓
Orders     → Risk Management → Analytics Engine
```

---

## CURRENT PROGRESS STATUS

### ✅ COMPLETED COMPONENTS

#### 1. Database Layer (100% Complete)
**File**: `src/database_manager_fixed_v2.py`
- ✅ PostgreSQL schema implementation
- ✅ Position tracking tables
- ✅ Transaction logging
- ✅ Market data storage
- ✅ Risk metrics recording
- ✅ Analytics engine integration

**Tables Implemented**:
- `positions`: Individual option positions
- `trades`: Transaction records
- `market_data`: Historical market data
- `risk_metrics`: Portfolio risk snapshots
- `strategy_performance`: Strategy analytics

#### 2. Trading Strategy Engine (90% Complete)
**File**: `src/enhanced_trading_bot_fixed_v2.py`
- ✅ Delta neutral straddle identification
- ✅ Position creation logic
- ✅ Market data fetching
- ✅ Risk parameter management
- ✅ Database integration
- ✅ Backtesting framework

**Strategy Logic**:
- Monday-only position entry (weekly strategy)
- ATM straddle selection
- Liquidity validation (OI > 1000)
- IV spread analysis (< 5%)
- Delta neutrality maintenance

#### 3. Market Data Management (85% Complete)
**File**: `src/market_data_manager.py`
- ✅ Real-time Nifty price fetching
- ✅ Option chain retrieval
- ✅ Greeks calculation (Delta, IV)
- ✅ Historical data simulation
- 🔄 Live data feed integration

#### 4. API Integration (80% Complete)
**File**: `src/upstox_client_wrapper.py`
- ✅ OAuth2 authentication
- ✅ Sandbox environment support
- ✅ Order placement framework
- ✅ Position tracking
- 🔄 Live trading validation

#### 5. Configuration Management (100% Complete)
**File**: `src/config.py`
- ✅ Environment variable loading
- ✅ Multi-environment support
- ✅ Credential management
- ✅ API client initialization

### 🔄 IN PROGRESS / ISSUES IDENTIFIED

#### 1. Position Exit Logic (Critical Issue)
**Status**: BROKEN - All 94 positions remain OPEN
**Problem**: Exit conditions never trigger in backtest mode
**Root Cause**: 
- Monitoring thread not started in backtest
- Exit thresholds too conservative (15% delta, 1% price)
- No time-based exits for testing
- Legacy heuristics tuned for the retired MinMax model have not been recalibrated for GPT-5.1 Codex diagnostics

**Files Affected**:
- `src/enhanced_trading_bot_fixed_v2.py` (line 495-575)
- `src/delta_neutral_straddle_bot.py` (line 255-318)

**Required Fix**:
```python
# Add monitoring loop in run_backtest_with_db()
while current_date <= end_date_obj:
    create_positions()  # existing
    self.monitor_positions()  # MISSING!
    current_date += timedelta(days=1)
```

#### 2. Risk Management Parameters (Needs Tuning)
**Current Thresholds**:
- Delta deviation: 15% (too conservative)
- Price movement: 1% (too tight)
- Monitoring interval: 180 seconds

**Recommended Adjustments**:
- Delta deviation: 5% (more aggressive)
- Price movement: 0.5% (tighter control)
- Add time-based exits (3-day limit)

#### 3. Database Connection Issues (Recently Resolved)
**Status**: FIXED
**Problem**: Database manager not loading .env file
**Solution**: Added `from dotenv import load_dotenv` and `load_dotenv()`

#### 4. Model Governance Update (Complete)
**Status**: ✅ COMPLETE
**Change**: Switched operational oversight from MinMax to GPT-5.1 Codex to improve autonomous recovery after repeated monitoring failures.
**Follow-up**: Ensure monitoring hooks, alerting thresholds, and recovery scripts surface the metadata GPT-5.1 Codex expects for root-cause analysis.

---

## AUTHENTICATION IMPLEMENTATION STATUS (Updated 2025-12-19)
✅ **Complete Environment Separation**: `SANDBOX=TRUE` uses simulation only, `SANDBOX=FALSE` uses live APIs
✅ **Sandbox Authentication**: Static token validation (no OAuth2 required)
✅ **Live Authentication Framework**: OAuth2 methods implemented with TOTP support
✅ **Token Management**: Support for stored live access tokens
✅ **Mock Order Execution**: Sandbox mode returns mock confirmations without API calls
✅ **Market Data Simulation**: Sandbox generates Black-Scholes based option chains
✅ **Database Integration**: Full logging works in both modes with environment tagging

### OAuth2 Implementation Details
- **Authorization URL Generation**: `get_authorization_url()` method
- **Token Exchange**: `exchange_code_for_token()` method
- **Token Refresh**: `refresh_access_token()` method
- **TOTP Generation**: Built-in TOTP generator for 2FA
- **Live Token Storage**: Support for `UPSTOX_LIVE_ACCESS_TOKEN` in .env

### Remaining Considerations
1. **OAuth2 Automation**: Interactive authorization flow for initial token acquisition
2. **Token Persistence**: Secure storage of refresh tokens
3. **Historical Data**: Add Upstox historical API integration for live mode backtesting
4. **Performance Validation**: Test concurrent position handling in both modes
5. **Error Recovery**: Enhance fallback mechanisms for API failures

---

## CURRENT DATABASE STATE

### Live Data Summary
**Connection**: ✅ Working (PostgreSQL 14, trading_bot database)  
**User**: trading_bot_user  
**Total Positions**: 94 (all OPEN)  
**Market Data Records**: 46  
**Trade Records**: 0 (no completed trades)  

### Position Analysis
- **All positions status**: OPEN
- **Strike prices**: 25800, 25900
- **Symbol**: NIFTY
- **Strategy**: delta_neutral_straddle
- **Recent activity**: 2025-12-17 19:28-19:49
- **P&L**: Rs 0.00 (no closed positions)

### Critical Issue
**94 positions created but 0 closed** indicates exit logic failure

---

## FILE ARCHITECTURE

```mermaid
graph TD
    root[TradingBots]
    root --> req[requirements.txt]
    root --> src_dir[src]
    root --> docs_dir[docs]
    root --> test_dir[test]
    src_dir --> core_bot[src/enhanced_trading_bot_fixed_v2.py]
    src_dir --> db_mgr[src/database_manager_fixed_v2.py]
    src_dir --> archive[src/archive]
    archive --> demos[src/archive/demo_files]
    archive --> oldv[src/archive/old_versions]
    archive --> setups[src/archive/setup_scripts]
    archive --> tests[src/archive/test_files]
    archive --> one_time[src/archive/one_time_use_scripts]
    test_dir --> analysis[test/analysis]
    test_dir --> db_review[test/database_review]
    test_dir --> harnesses[test/test_files]
```

### Core Application Files (src/)
```
src/
├── .env                               # Environment variables
├── enhanced_trading_bot_fixed_v2.py    # Main bot with DB integration
├── delta_neutral_straddle_bot.py       # Core strategy logic
├── database_manager_fixed_v2.py        # Database operations
├── market_data_manager.py              # Market data handling
├── upstox_client_wrapper.py            # API integration
├── config.py                          # Configuration management
├── analytics_engine.py                # Performance analytics
├── backtest_engine.py                 # Historical simulation
├── generic_backtest_runner.py         # Flexible backtesting
└── config_backups/                    # Configuration backups
    ├── .env.sample
    └── .env.template
```

### Documentation Files
```
docs/
├── SRS.md                            # Software Requirements Specification
├── DESIGN_DOCUMENTATION.md           # Technical design details
├── DATABASE_REVIEW_COMMANDS.md       # Database query reference
├── DATABASE_SCHEMA_SUMMARY.md        # Schema documentation
├── DATABASE_TROUBLESHOOTING.md       # Connection troubleshooting
├── BACKTEST_USAGE_GUIDE.md           # Backtest execution guide
├── CONFIG_RESTORE_GUIDE.md           # Environment restoration steps
├── upstox_api_analysis.md            # API change tracking
├── database_connection_fix_summary.md # Database connection fixes
├── POSTGRESQL_INSTALLATION_GUIDE.md  # PostgreSQL setup guide
└── README_DATABASE.md                # Database README
```

### Testing & Analysis Assets (test/)
```
test/
├── analysis/                         # Strategy research docs
│   └── position_algorithm_analysis.md
├── database_review/                  # Postgres integrity scripts
│   ├── database_review_script.py
│   ├── database_review_script_robust.py
│   └── final_database_review.py
└── test_files/                       # Functional requirement test cases
    ├── FR-AUTH-001_upstox_api_authentication_test.py  # Authentication testing
    ├── FR-MARKET-001_market_data_test.py              # Market data fetching
    ├── fixed_backtest_with_monitoring.py              # Backtesting harness
    └── simple_database_test.py                        # Database connectivity

#### Test Case Naming Convention
- **Format**: `FR-{REQ_NUMBER}_{description}_test.py`
- **Location**: `test/test_files/` directory
- **Purpose**: Each functional requirement (FR) has dedicated test validation
- **Examples**:
  - `FR-AUTH-001_upstox_api_authentication_test.py`
  - `FR-MARKET-001_market_data_test.py`
  - `FR-ORDER-001_market_order_test.py`
```

### Archive Files (src/archive/)
```
src/archive/
├── README.md                         # Archive documentation
├── demo_files/                       # Presentation-friendly demos
│   ├── simple_bot_demo.py
│   └── trading_bot_demo.py
├── old_versions/                     # Deprecated implementations
│   ├── database_manager_fixed.py
│   ├── database_manager.py
│   ├── enhanced_trading_bot_fixed.py
│   └── enhanced_trading_bot_with_db.py
├── setup_scripts/                    # Database provisioning
│   ├── complete_db_setup.py
│   ├── database_setup.py
│   ├── install_postgresql.py
│   ├── manual_db_setup.py
│   ├── safe_database_setup.py
│   └── updated_database_setup.py
├── test_files/                       # Legacy experiments
│   ├── ten_month_backtest_simulation.py
│   └── get_nifty_option_chain.py
└── one_time_use_scripts/             # Utility helpers
    ├── config_backup_manager.py
    ├── env_restore_helper.py
    └── example_usage.py
```

---

## NEXT IMMEDIATE ACTIONS

### Priority 1: Fix Exit Logic
1. **Update monitoring loop** in backtest function
2. **Adjust risk parameters** for more aggressive exits
3. **Add time-based exits** for testing
4. **Validate position closure** with new logic

### Priority 2: Complete Testing
1. **Run fixed backtest** to verify position closure
2. **Test all exit conditions** individually
3. **Validate P&L calculation** accuracy
4. **Performance testing** with multiple positions

### Priority 3: Documentation Updates
1. **Update API documentation** with latest changes
2. **Create deployment guide** for production
3. **Update troubleshooting** documentation
4. **Complete user manuals**

---

## SUCCESS METRICS

### Technical Metrics
- [ ] Position exit logic working (0 → 90% closure rate)
- [ ] Database connection stable (99.9% uptime)
- [ ] API integration reliable (< 1 second response)
- [ ] Risk management effective (delta neutrality maintained)

### Business Metrics
- [ ] Win rate > 60%
- [ ] Maximum drawdown < 10%
- [ ] Sharpe ratio > 1.5
- [ ] Monthly returns > 5%

### Operational Metrics
- [ ] System availability > 99.5%
- [ ] Error rate < 1%
- [ ] Response time < 1 second
- [ ] Data integrity 100%

---

## RISK ASSESSMENT

### High Risk
1. **Exit Logic Failure**: Positions not closing properly
2. **Market Data Quality**: Reliance on simulated data
3. **API Dependencies**: Upstox service availability

### Medium Risk
1. **Performance Under Load**: Multiple concurrent positions
2. **Database Performance**: Query optimization needs
3. **Risk Management**: Threshold calibration

### Low Risk
1. **Documentation**: Adequate coverage
2. **Testing**: Framework in place
3. **Deployment**: Clear procedures

---

## LESSONS LEARNED

### What Worked Well
1. **Database-first approach**: Excellent data integrity
2. **Modular architecture**: Easy to debug and maintain
3. **Comprehensive logging**: Great audit trail
4. **Flexible backtesting**: Parameter adjustment capability

### What Needs Improvement
1. **Exit logic complexity**: Too many dependencies
2. **Testing coverage**: Insufficient integration testing
3. **Risk parameter tuning**: Conservative thresholds
4. **Documentation synchronization**: Code changes outpace docs
5. **Model coordination clarity**: Every operational runbook must reflect GPT-5.1 Codex workflows and required telemetry

### Process Improvements
1. **Test-driven development**: Write tests before fixes
2. **Smaller iteration cycles**: Faster feedback loops
3. **Better error handling**: More graceful degradation
4. **Performance monitoring**: Real-time metrics collection

---

## TEAM MEMORY

### Key Decisions Made
1. **PostgreSQL over SQLite**: Better concurrency and reliability
2. **Monday-only strategy**: Weekly rebalancing approach
3. **Delta neutral focus**: Risk management priority
4. **Database-first logging**: Audit trail importance

### Historical Context
- **Project Started**: 2024-12-17
- **Major Versions**: v1 (basic), v2 (database integration)
- **Database Schema**: Evolved from simple to comprehensive
- **Strategy Refinement**: From basic to delta neutral

### Institutional Knowledge
- **Upstox API**: Sandbox testing environment critical
- **PostgreSQL**: ACID compliance essential for trading
- **Delta calculations**: Black-Scholes model implementation
- **Risk management**: Multiple exit conditions necessary

---

**Last Updated**: 2025-12-18 06:35:40 UTC  
**Next Review**: 2025-12-25 (Weekly)  
**Memory Bank Version**: 1.0
