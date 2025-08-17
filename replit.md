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
- **Multiple Timeframes**: Support for minute (7 days max), hour (180 days max), and daily data
- **Custom Date Ranges**: Preset ranges including 2002-2012 (10 years) for long-term backtesting
- **Data Storage**: In-memory data handling with session state persistence
- **Data Formats**: OHLCV (Open, High, Low, Close, Volume) time series data structure
- **Rate Limiting**: Built-in API rate limiting for free tier compliance (100 calls/day)
- **User API Key Integration**: Pre-configured with user's StockData.org API key
- **15-minute Data Alternative**: Clear guidance on using daily data for historical analysis

### Strategy Management
- **Enhanced Strategy Manager**: User-friendly interface with search/filter capabilities for sample strategies
- **Visual Strategy Builder**: Drag-and-drop interface for creating strategies using technical indicators
- **Multiple Timeframe Support**: Minute, hour, and daily data analysis with proper API rate limiting
- **Code Validation**: Built-in syntax validation and security checks
- **Comprehensive Strategy Library**: 17 professional trading strategies including:
  * Moving Average Crossover & Golden Cross
  * RSI Mean Reversion & Stochastic Oscillator
  * Bollinger Bands Breakout & MACD Momentum
  * Support/Resistance Bounce & Breakout Trading
  * Fibonacci Retracements & Moving Average Pullback
  * Donchian Channel & Parabolic SAR Trend Following
  * ADX Trend Strength & EMA Mean Reversion
  * Pivot Point Reversals & Gap Trading
  * VWAP Strategy & Breakout Retest Confirmation
  * Divergence Trading & Multi-Timeframe Analysis
- **Custom Strategy Support**: User-defined strategy functions with safe execution environment
- **Strategy Storage**: Session-based strategy management with import/export capabilities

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