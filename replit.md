# Trading Strategy Backtesting Platform

## Overview

This is a comprehensive trading strategy backtesting platform built with Streamlit that allows users to analyze and compare trading strategies using historical market data. The application provides a web-based interface for strategy development, backtesting, and performance analysis with interactive visualizations and detailed metrics.

The platform supports custom strategy development through code execution, provides sample strategies for learning, and integrates with external data providers (currently Polygon API) to fetch historical market data. Users can run backtests, compare multiple strategies, and export results for further analysis.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application framework
- **Layout**: Multi-page application with sidebar navigation
- **State Management**: Session state for persistent data across page interactions
- **Visualization**: Plotly for interactive charts and graphs
- **UI Components**: Native Streamlit components for forms, data display, and controls

### Backend Architecture
- **Strategy Execution Engine**: Safe code execution environment with restricted imports and sandboxed execution
- **Backtesting Engine**: Comprehensive backtesting system supporting position sizing, commissions, slippage, stop-loss, and take-profit orders
- **Performance Metrics Calculator**: Statistical analysis including Sharpe ratio, maximum drawdown, volatility, and other trading metrics
- **Data Processing**: Pandas-based data manipulation and NumPy for numerical calculations

### Data Layer
- **Data Provider Pattern**: Abstracted data provider interface with StockData.org API implementation
- **Persistent Data Connection**: Auto-reconnect functionality that survives page refresh and navigation
- **Connection Status Indicators**: Visual status indicators in sidebar and data connection page
- **Multiple Timeframes**: Support for minute (7 days max), hour (180 days max), and daily data
- **Custom Date Ranges**: Preset ranges including 2002-2012 (10 years) for long-term backtesting
- **Data Storage**: In-memory data handling with session state persistence
- **Data Formats**: OHLCV (Open, High, Low, Close, Volume) time series data structure
- **Rate Limiting**: Built-in API rate limiting for free tier compliance (100 calls/day)
- **User API Key Integration**: Pre-configured with user's StockData.org API key
- **Connection Management**: Manual connect/disconnect controls with test data fetch functionality

### Strategy Management
- **Categorized Strategy Library**: 43+ professional strategies organized into 8 logical categories:
  * 📊 Technical Indicators: Classic oscillators and moving averages (11 strategies)
  * 🚀 Momentum & Trend Following: Trend-following and momentum strategies (7 strategies)  
  * 📈 Breakout Trading: Price breakout and breakdown strategies (6 strategies)
  * 🔄 Mean Reversion: Reversal and mean reversion strategies (5 strategies)
  * 📉 Volatility Based: Volatility expansion/contraction strategies (3 strategies)
  * 🕯️ Candlestick Patterns: Pattern recognition strategies (9 strategies)
  * 📊 Volume Analysis: Volume-based trading strategies (5 strategies)
  * ⚙️ Advanced Strategies: Complex multi-factor and chart patterns (10 strategies)
- **Enhanced Strategy Manager**: Category-based organization with search and filter capabilities
- **Visual Strategy Browser**: Expandable cards showing strategy details, code, and quick actions
- **Strategy Portfolio Management**: Add, remove, and manage selected strategies for backtesting
- **Multiple Timeframe Support**: All strategies work with minute, hour, and daily data
- **Code Validation**: Built-in syntax validation and security checks
- **Custom Strategy Support**: User-defined strategy functions with safe execution environment
- **Strategy Storage**: Session-based strategy management with persistent portfolio

### Security Model
- **Code Sandboxing**: Restricted execution environment preventing dangerous operations
- **Import Restrictions**: Whitelist of allowed libraries (pandas, numpy, talib, scipy)
- **Input Validation**: Strategy code validation to prevent malicious operations
- **Safe Execution**: Custom globals dictionary with limited built-in functions

### Visualization Layer
- **Chart Generator**: Interactive plotly-based charts for portfolio performance and price data
- **Multi-strategy Comparison**: Overlay multiple strategy results for comparison
- **Technical Indicators**: Support for various technical analysis indicators in charts
- **Export Functionality**: Results export to CSV and JSON formats

### Performance Analysis
- **Risk Metrics**: Comprehensive risk-adjusted performance metrics
- **Trade Analysis**: Individual trade tracking and analysis
- **Portfolio Tracking**: Real-time portfolio value calculation during backtests
- **Benchmark Comparison**: Strategy performance comparison against buy-and-hold baseline

## External Dependencies

### Data Providers
- **Polygon API**: Primary data source for historical stock market data
  - Supports multiple timeframes (minute, hour, day, week, month)
  - Rate-limited requests for free tier compatibility
  - Adjustable data parameters and date ranges

### Python Libraries
- **Core Framework**: Streamlit for web application interface
- **Data Processing**: Pandas and NumPy for data manipulation and analysis
- **Visualization**: Plotly for interactive charts and graphs
- **Statistical Analysis**: SciPy for advanced statistical calculations
- **Technical Analysis**: Optional TA-Lib integration for technical indicators
- **Date/Time Handling**: Python datetime and standard libraries

### Optional Integrations
- **TA-Lib**: Technical Analysis Library for advanced indicators (gracefully handled if not available)
- **Pandas-TA**: Alternative technical analysis library
- **Export Formats**: CSV and JSON support for results export

### Configuration Requirements
- **API Keys**: Polygon API key required for data fetching
- **Rate Limiting**: Configurable delays for API compliance
- **Capital Settings**: Configurable initial capital, commission, and slippage parameters