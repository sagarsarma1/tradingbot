# Software Requirements Specification (SRS)
## Delta Neutral Straddle Trading Bot

**Version**: 1.0  
**Date**: 2025-12-18  
**Project**: TradingBots - Options Trading Automation System

---

## 1. PROJECT OVERVIEW

### 1.1 Purpose
This document defines the functional requirements for an automated options trading bot that implements a delta neutral straddle strategy on NIFTY options using the Upstox trading platform.

### 1.2 Scope
The system provides automated trading capabilities including market data fetching, position management, risk monitoring, and performance analytics for delta neutral straddle strategies.

### 1.3 Definitions, Acronyms, and Abbreviations
- **ATM**: At-The-Money (option strike closest to current underlying price)
- **Delta**: Measure of option price sensitivity to underlying price changes
- **Straddle**: Simultaneous purchase of call and put options at same strike/expiry
- **IV**: Implied Volatility
- **OI**: Open Interest
- **P&L**: Profit and Loss

---

## 2. FUNCTIONAL REQUIREMENTS

### 2.1 Authentication & Authorization

#### FR-AUTH-001: Upstox API Authentication
**Description**: System must authenticate with Upstox API using OAuth2 flow with separate handling for sandbox and live environments
**Priority**: High
**Inputs**:
- API Key
- API Secret
- Access Token (sandbox) / Authorization Code (live)
- TOTP Seed (live)
- Environment mode (sandbox/live)
**Outputs**:
- Valid authenticated session
- Access token with refresh capability
- User profile information (live only)
**Success Criteria**:
- **Sandbox Mode**: Static token validation (user profile not available)
- **Live Mode**: Complete OAuth2 flow with TOTP 2FA, token storage, and automatic refresh
- Environment-specific error handling
- Secure token storage and rotation

#### FR-AUTH-002: OAuth2 Token Management
**Description**: System must manage OAuth2 tokens for live trading with automatic refresh
**Priority**: High
**Inputs**:
- API Key, API Secret, TOTP Seed
- Current access token and refresh token
**Outputs**:
- Valid access token
- Refresh token for renewal
- Token expiry information
**Success Criteria**:
- Automatic token refresh before expiry
- Secure token storage
- TOTP-based 2FA handling
- Error recovery for token failures

#### FR-AUTH-002: Environment Configuration
**Description**: System must support multiple environments (sandbox, live)  
**Priority**: Medium  
**Inputs**: Environment configuration file (.env)  
**Outputs**: 
- Environment-specific settings
- API endpoint configuration
**Success Criteria**:
- Sandbox environment for testing
- Live environment for production
- Secure credential storage

### 2.2 Market Data Fetching

#### FR-MARKET-001: Real-time Nifty Price
**Description**: System must fetch current NIFTY 50 index price with environment-specific data sources
**Priority**: High
**Inputs**:
- Environment mode (sandbox/live)
- Real-time feed (live only)
**Outputs**: Current Nifty price (float)
**Success Criteria**:
- **Live Mode**: Real price updates every 1 second during market hours, accuracy within 0.01%
- **Sandbox Mode**: Simulated price generation with realistic volatility patterns
- Environment-appropriate data source selection

#### FR-MARKET-002: Option Chain Data
**Description**: System must fetch complete option chain for specified expiry with environment-specific data handling
**Priority**: High
**Inputs**:
- Expiry date (YYYY-MM-DD)
- Symbol (NIFTY)
- Environment mode (sandbox/live)
**Outputs**:
- Array of option contracts with:
  - Strike price
  - Call/Put prices
  - Implied volatility
  - Delta values
  - Open Interest
  - Volume
**Success Criteria**:
- **Live Mode**: Complete real-time chain for all strikes with accurate Greeks
- **Sandbox Mode**: Simulated option chain with Black-Scholes calculated prices and realistic market parameters
- Environment-appropriate data source selection

#### FR-MARKET-003: Historical Data
**Description**: System must store and retrieve historical market data  
**Priority**: Medium  
**Inputs**: 
- Symbol
- Date range
- Data type (price, volume, IV)
**Outputs**: Historical data series  
**Success Criteria**:
- Data retention for analysis
- Efficient querying
- Data integrity maintained

### 2.3 Order Execution

#### FR-ORDER-001: Market Order Placement
**Description**: System must place market orders for options with environment-specific execution
**Priority**: High
**Inputs**:
- Symbol
- Option type (CALL/PUT)
- Strike price
- Quantity (lots)
- Transaction type (BUY/SELL)
- Environment mode (sandbox/live)
**Outputs**:
- Order ID
- Order status
- Execution confirmation
**Success Criteria**:
- **Live Mode**: Real order placement within 1 second with confirmation
- **Sandbox Mode**: Simulated order execution with mock confirmations and database logging
- Environment-appropriate error handling

#### FR-ORDER-002: Order Status Tracking
**Description**: System must track order execution status  
**Priority**: High  
**Inputs**: Order ID  
**Outputs**: 
- Order status (PENDING, EXECUTED, CANCELLED)
- Execution price
- Execution timestamp
**Success Criteria**:
- Real-time status updates
- Complete audit trail
- Failed order recovery

#### FR-ORDER-003: Position Management
**Description**: System must maintain accurate position records  
**Priority**: High  
**Inputs**: Order execution data  
**Outputs**: Updated position information  
**Success Criteria**:
- Real-time position updates
- Position reconciliation
- Accurate P&L calculation

### 2.4 Database Logging

#### FR-DB-001: Transaction Logging
**Description**: System must log all trading transactions to database  
**Priority**: High  
**Inputs**: 
- Order details
- Execution data
- Timestamp
**Outputs**: Persistent transaction records  
**Success Criteria**:
- ACID compliance
- Real-time logging
- Data consistency

#### FR-DB-002: Position Tracking
**Description**: System must track all open and closed positions  
**Priority**: High  
**Inputs**: Position updates  
**Outputs**: Position history and current status  
**Success Criteria**:
- Complete position lifecycle
- Historical analysis capability
- Performance metrics calculation

#### FR-DB-003: Risk Metrics Storage
**Description**: System must store portfolio risk metrics  
**Priority**: Medium  
**Inputs**: 
- Portfolio value
- Delta exposure
- P&L data
**Outputs**: Risk analysis data  
**Success Criteria**:
- Regular metric updates
- Historical risk analysis
- Alert generation capability

### 2.5 Core Straddle Trading Logic

#### FR-STRADDLE-001: Straddle Identification
**Description**: System must identify suitable ATM straddles for trading  
**Priority**: High  
**Inputs**: 
- Current Nifty price
- Available expiry dates
**Outputs**: 
- ATM strike price
- Call and put option details
- Straddle cost and delta
**Success Criteria**:
- Accurate ATM calculation
- Liquidity validation
- IV spread analysis

#### FR-STRADDLE-002: Position Entry
**Description**: System must execute straddle entry when conditions are met  
**Priority**: High  
**Inputs**: Valid straddle opportunity  
**Outputs**: 
- Position creation
- Database records
- Entry confirmation
**Success Criteria**:
- Simultaneous call/put purchase
- Entry price recording
- Position status tracking

#### FR-STRADDLE-003: Delta Neutrality Maintenance
**Description**: System must maintain delta neutral portfolio  
**Priority**: High  
**Inputs**: Current market conditions  
**Outputs**: Delta exposure calculations  
**Success Criteria**:
- Real-time delta monitoring
- Neutrality threshold enforcement
- Rebalancing recommendations

### 2.6 Position Monitoring

#### FR-MONITOR-001: Real-time Monitoring
**Description**: System must continuously monitor all open positions  
**Priority**: High  
**Inputs**: Market data feeds  
**Outputs**: Position status updates  
**Success Criteria**:
- 3-minute monitoring intervals
- Real-time P&L calculation
- Risk threshold alerts

#### FR-MONITOR-002: Market Condition Analysis
**Description**: System must analyze market conditions affecting positions  
**Priority**: Medium  
**Inputs**: 
- Price movements
- Volatility changes
- Time decay
**Outputs**: Risk assessments  
**Success Criteria**:
- Accurate impact analysis
- Predictive modeling
- Early warning system

### 2.7 Position Exit Logic

#### FR-EXIT-001: Delta Deviation Exit
**Description**: System must close positions when delta neutrality is lost  
**Priority**: High  
**Inputs**: Current delta vs entry delta  
**Outputs**: Exit signal  
**Success Criteria**:
- 15% delta deviation threshold
- Automatic position closure
- Exit reason recording

#### FR-EXIT-002: Price Movement Exit
**Description**: System must exit positions on significant price movements  
**Priority**: High  
**Inputs**: Underlying price changes  
**Outputs**: Exit signal  
**Success Criteria**:
- 1% price movement threshold
- Risk management enforcement
- Loss limitation

#### FR-EXIT-003: Time-based Exit
**Description**: System must close positions approaching expiry  
**Priority**: Medium  
**Inputs**: Days to expiry  
**Outputs**: Exit signal  
**Success Criteria**:
- 2-day expiry threshold
- Assignment risk avoidance
- Time decay optimization

#### FR-EXIT-004: Profit Target Exit
**Description**: System must exit positions at profit targets  
**Priority**: Medium  
**Inputs**: Current P&L  
**Outputs**: Exit signal  
**Success Criteria**:
- Configurable profit targets
- Automatic execution
- Performance optimization

### 2.8 Risk Management

#### FR-RISK-001: Position Limits
**Description**: System must enforce maximum position limits  
**Priority**: High  
**Inputs**: Current positions count  
**Outputs**: Position creation approval/rejection  
**Success Criteria**:
- Maximum 5 concurrent positions
- Capital allocation limits
- Risk concentration prevention

#### FR-RISK-002: Portfolio Monitoring
**Description**: System must monitor overall portfolio risk  
**Priority**: High  
**Inputs**: All position data  
**Outputs**: Portfolio risk metrics  
**Success Criteria**:
- Real-time risk calculation
- Exposure limits enforcement
- Alert generation

#### FR-RISK-003: Stop Loss Management
**Description**: System must implement stop loss mechanisms  
**Priority**: High  
**Inputs**: Position P&L  
**Outputs**: Stop loss triggers  
**Success Criteria**:
- Configurable stop loss levels
- Automatic execution
- Loss limitation

### 2.9 Performance Analytics

#### FR-ANALYTICS-001: Performance Metrics
**Description**: System must calculate comprehensive performance metrics  
**Priority**: Medium  
**Inputs**: Trading history  
**Outputs**: Performance reports  
**Success Criteria**:
- Win rate calculation
- P&L analysis
- Risk-adjusted returns

#### FR-ANALYTICS-002: Backtesting
**Description**: System must support strategy backtesting  
**Priority**: Medium  
**Inputs**: Historical data and parameters  
**Outputs**: Backtest results  
**Success Criteria**:
- Historical simulation
- Performance validation
- Parameter optimization

---

## 3. NON-FUNCTIONAL REQUIREMENTS

### 3.1 Performance
- **Response Time**: Order placement within 1 second
- **Throughput**: Support 100+ concurrent positions
- **Availability**: 99.9% uptime during market hours

### 3.2 Security
- **Authentication**: OAuth2 with Upstox API
- **Data Protection**: Encrypted credential storage
- **Audit Trail**: Complete transaction logging

### 3.3 Reliability
- **Error Handling**: Graceful degradation on failures
- **Recovery**: Automatic reconnection on disconnection
- **Data Integrity**: ACID compliance for transactions

### 3.4 Scalability
- **Horizontal Scaling**: Support multiple strategy instances
- **Database Scaling**: Efficient query optimization
- **Resource Management**: Memory and CPU optimization

---

## 4. SYSTEM ARCHITECTURE

### 4.1 Technology Stack
- **Programming Language**: Python 3.8+
- **Trading API**: Upstox API v2
- **Database**: PostgreSQL 14+
- **Market Data**: Real-time feeds via Upstox
- **Deployment**: Windows 11 environment

### 4.2 Component Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Trading Bot   │    │   Database      │    │   Upstox API    │
│                 │    │                 │    │                 │
│ ┌─────────────┐ │    │ ┌─────────────┐ │    │ ┌─────────────┐ │
│ │ Strategy    │ │◄──►│ │ PostgreSQL  │ │◄──►│ │ Market Data │ │
│ │ Engine      │ │    │ │ Database    │ │    │ │ Orders      │ │
│ └─────────────┘ │    │ └─────────────┘ │    │ └─────────────┘ │
│ ┌─────────────┐ │    │                 │    │                 │
│ │ Risk        │ │    │                 │    │                 │
│ │ Management  │ │    │                 │    │                 │
│ └─────────────┘ │    │                 │    │                 │
│ ┌─────────────┐ │    │                 │    │                 │
│ │ Analytics   │ │    │                 │    │                 │
│ │ Engine      │ │    │                 │    │                 │
│ └─────────────┘ │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 4.3 Database Schema
- **positions**: Individual option positions
- **trades**: Transaction records
- **market_data**: Historical market data
- **risk_metrics**: Portfolio risk snapshots
- **strategy_performance**: Strategy analytics

---

## 5. CONSTRAINTS

### 5.1 Business Constraints
- Trading limited to NIFTY options only
- Maximum 5 concurrent positions
- 30% maximum capital allocation per strategy
- Monday-only position entry (weekly strategy)

### 5.2 Technical Constraints
- Windows 11 environment
- PostgreSQL 14+ database
- Upstox API rate limits
- Real-time data dependency

### 5.3 Regulatory Constraints
- SEBI regulations compliance
- Risk management requirements
- Audit trail maintenance
- Position reporting obligations

---

## 5. ENVIRONMENT-SPECIFIC REQUIREMENTS

### 5.1 Sandbox Mode Requirements
**Description**: Complete sandbox environment isolation for testing
- **Market Data**: Simulated Nifty prices and option chains using Black-Scholes models
- **Order Execution**: Mock order placement with database logging only
- **Authentication**: Token validation without profile API calls (unsupported in sandbox)
- **Monitoring**: Full position monitoring and exit logic testing
- **Risk Management**: Complete risk calculations and threshold enforcement

### 5.2 Live Mode Requirements
**Description**: Full production environment with real trading capabilities
- **Market Data**: Real-time Upstox API feeds for Nifty and options
- **Order Execution**: Actual order placement through Upstox platform
- **Authentication**: Full OAuth2 flow with user profile retrieval
- **Monitoring**: Real-time position tracking with live market data
- **Risk Management**: Production risk controls with real P&L tracking

### 5.3 Mode Switching Requirements
**Description**: Clean separation between sandbox and live operations
- **Configuration**: Environment-specific settings loaded from .env
- **Data Isolation**: Separate database schemas or clear mode indicators
- **API Endpoints**: Automatic selection of sandbox vs live URLs
- **Logging**: Environment-tagged logs for audit trails

---

## 6. ASSUMPTIONS AND DEPENDENCIES

### 6.1 Assumptions
- Upstox API remains stable and available
- Market data feeds are accurate and timely
- Network connectivity is reliable
- Database performance meets requirements

### 6.2 Dependencies
- Upstox trading platform
- PostgreSQL database
- Windows 11 operating system
- Stable internet connectivity

---

## 7. ACCEPTANCE CRITERIA

### 7.1 Functional Acceptance
- [ ] All 25 functional requirements implemented
- [ ] Delta neutral strategy executes correctly
- [ ] Position monitoring works as specified
- [ ] Exit logic triggers appropriately
- [ ] Database logging is complete and accurate

### 7.2 Performance Acceptance
- [ ] Order placement response time < 1 second
- [ ] System handles 100+ positions without degradation
- [ ] Database queries execute efficiently
- [ ] Real-time monitoring functions properly

### 7.3 Security Acceptance
- [ ] Credentials stored securely
- [ ] API authentication works reliably
- [ ] Audit trail is complete
- [ ] Data encryption is implemented

### 7.4 Integration Acceptance
- [ ] Upstox API integration functional
- [ ] Database operations work correctly
- [ ] Market data feeds are accurate
- [ ] Order execution is reliable

---

## 8. TESTING REQUIREMENTS

### 8.1 Unit Testing
- Individual component testing
- Function-level validation
- Error condition testing

### 8.2 Integration Testing
- API integration testing
- Database integration testing
- End-to-end workflow testing

### 8.3 Performance Testing
- Load testing with multiple positions
- Stress testing under market conditions
- Response time validation

### 8.4 User Acceptance Testing
- Strategy performance validation
- Risk management verification
- Operational procedure testing

---

## 9. DELIVERY REQUIREMENTS

### 9.1 Documentation
- Technical documentation
- User manuals
- API documentation
- Deployment guides

### 9.2 Training
- System operation training
- Risk management procedures
- Troubleshooting guides

### 9.3 Support
- Bug fix support
- Performance optimization
- Feature enhancements

---

**Document Control**:
- **Author**: Trading Bot Development Team
- **Reviewer**: System Architect
- **Approver**: Project Manager
- **Next Review Date**: 2026-01-18