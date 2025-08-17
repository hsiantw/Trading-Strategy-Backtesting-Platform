import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, date, timedelta
import os
import json
import io

# Import custom modules
from src.data_provider import StockDataProvider
from src.strategy_engine import StrategyEngine
from src.backtester import Backtester
from src.metrics import PerformanceMetrics
from src.visualizations import ChartGenerator
from src.utils import export_results, validate_strategy_code
from strategies.sample_strategies import SAMPLE_STRATEGIES

# Page configuration
st.set_page_config(
    page_title="Trading Strategy Backtesting Platform",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'data_provider' not in st.session_state:
    st.session_state.data_provider = None
if 'strategies' not in st.session_state:
    st.session_state.strategies = {}
if 'backtest_results' not in st.session_state:
    st.session_state.backtest_results = {}

def main():
    st.title("📈 Trading Strategy Backtesting Platform")
    st.markdown("**Analyze and compare trading strategies using historical market data**")
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Choose a page:",
        ["🏠 Home", "🔌 Data Connection", "📝 Strategy Manager", "🔄 Backtesting", "📊 Results & Analytics", "📁 Export & Reports"]
    )
    
    if page == "🏠 Home":
        show_home_page()
    elif page == "🔌 Data Connection":
        show_data_connection_page()
    elif page == "📝 Strategy Manager":
        show_strategy_manager_page()
    elif page == "🔄 Backtesting":
        show_backtesting_page()
    elif page == "📊 Results & Analytics":
        show_results_page()
    elif page == "📁 Export & Reports":
        show_export_page()

def show_home_page():
    st.header("Welcome to the Trading Strategy Backtesting Platform")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Features")
        st.markdown("""
        - **Real Market Data**: Connect to StockData.org API for accurate historical data
        - **Custom Strategies**: Upload and configure your own trading strategies
        - **Comprehensive Analysis**: Calculate returns, Sharpe ratio, max drawdown, and more
        - **Interactive Charts**: Visualize strategy performance vs benchmarks
        - **Risk Management**: Portfolio allocation and risk assessment tools
        - **Export Results**: Download detailed reports and analysis
        """)
        
    with col2:
        st.subheader("📋 Getting Started")
        st.markdown("""
        1. **Data Connection**: Set up your StockData.org API key
        2. **Strategy Manager**: Create or upload trading strategies
        3. **Backtesting**: Configure and run backtests
        4. **Results**: Analyze performance metrics
        5. **Export**: Download reports and data
        """)
    
    st.subheader("💰 Data Cost Information")
    st.info("""
    **StockData.org API Pricing** (as of 2025):
    - **Free Tier**: 100 API calls per day, US stock data
    - **Standard Plan**: Real-time data, higher limits, historical intraday data
    - **Premium Plans**: Advanced features and unlimited calls
    
    For comparison with other providers:
    - Bloomberg Terminal: ~$27,660/year
    - Refinitiv: $20,000-$50,000/year
    - Interactive Brokers: Free with trading activity
    """)

def show_data_connection_page():
    st.header("🔌 Data Connection Setup")
    
    # API Key input
    st.subheader("StockData.org API Configuration")
    api_key = st.text_input(
        "StockData.org API Key",
        value="uh8kCdBkyEjbME9WtzMPiwMkgcNOyARSgJe34mIq",
        type="password",
        help="Get your API key from stockdata.org"
    )
    
    if st.button("Test Connection"):
        if api_key:
            try:
                data_provider = StockDataProvider(api_key)
                st.session_state.data_provider = data_provider
                
                # Test with a simple request
                test_data = data_provider.get_stock_data("AAPL", "2024-01-01", "2024-01-05")
                if not test_data.empty:
                    st.success("✅ Connection successful!")
                    st.dataframe(test_data.head())
                else:
                    st.error("❌ No data returned. Check your API key and try again.")
            except Exception as e:
                st.error(f"❌ Connection failed: {str(e)}")
        else:
            st.error("Please enter your StockData.org API key")
    
    # API usage information
    st.subheader("📊 API Usage Guidelines")
    st.markdown("""
    **Daily Limits**:
    - Free tier: 100 requests per day
    - Paid tiers: Higher limits based on plan
    
    **Best Practices**:
    - Cache frequently used data
    - Use appropriate time ranges
    - Batch requests when possible
    - Monitor your usage in the StockData.org dashboard
    """)

def show_strategy_manager_page():
    st.header("📝 Strategy Manager")
    
    # Strategy creation tabs
    tab1, tab2, tab3 = st.tabs(["📄 Sample Strategies", "➕ Create New", "📂 Upload Strategy"])
    
    with tab1:
        st.subheader("Sample Trading Strategies")
        
        for strategy_name, strategy_info in SAMPLE_STRATEGIES.items():
            with st.expander(f"📈 {strategy_name}"):
                st.markdown(f"**Description**: {strategy_info['description']}")
                st.markdown(f"**Type**: {strategy_info['type']}")
                st.code(strategy_info['code'], language='python')
                
                if st.button(f"Add {strategy_name}", key=f"add_{strategy_name}"):
                    st.session_state.strategies[strategy_name] = strategy_info
                    st.success(f"Added {strategy_name} to your strategies!")
    
    with tab2:
        st.subheader("Create New Strategy")
        
        strategy_name = st.text_input("Strategy Name")
        strategy_description = st.text_area("Description")
        strategy_type = st.selectbox("Strategy Type", ["Technical", "Fundamental", "Quantitative", "Hybrid"])
        
        st.markdown("**Strategy Code** (Python function):")
        st.markdown("Your function should accept a DataFrame with OHLCV data and return buy/sell signals")
        
        strategy_code = st.text_area(
            "Python Code",
            height=300,
            value="""def strategy_function(data):
    \"\"\"
    Custom trading strategy
    
    Args:
        data: DataFrame with columns ['open', 'high', 'low', 'close', 'volume']
    
    Returns:
        DataFrame with 'signal' column (1 for buy, -1 for sell, 0 for hold)
    \"\"\"
    import pandas as pd
    
    # Example: Simple moving average crossover
    data['sma_short'] = data['close'].rolling(10).mean()
    data['sma_long'] = data['close'].rolling(30).mean()
    
    data['signal'] = 0
    data.loc[data['sma_short'] > data['sma_long'], 'signal'] = 1
    data.loc[data['sma_short'] < data['sma_long'], 'signal'] = -1
    
    return data[['signal']]
"""
        )
        
        if st.button("Validate & Save Strategy"):
            if strategy_name and strategy_code:
                try:
                    # Validate strategy code
                    validation_result = validate_strategy_code(strategy_code)
                    if validation_result['valid']:
                        strategy_info = {
                            'description': strategy_description,
                            'type': strategy_type,
                            'code': strategy_code
                        }
                        st.session_state.strategies[strategy_name] = strategy_info
                        st.success(f"✅ Strategy '{strategy_name}' saved successfully!")
                    else:
                        st.error(f"❌ Strategy validation failed: {validation_result['error']}")
                except Exception as e:
                    st.error(f"❌ Error saving strategy: {str(e)}")
            else:
                st.error("Please provide both strategy name and code")
    
    with tab3:
        st.subheader("Upload Strategy File")
        uploaded_file = st.file_uploader("Choose a Python file", type=['py'])
        
        if uploaded_file is not None:
            file_content = uploaded_file.read().decode('utf-8')
            st.code(file_content, language='python')
            
            strategy_name = st.text_input("Strategy Name for Upload")
            strategy_description = st.text_area("Description for Upload")
            
            if st.button("Import Strategy"):
                if strategy_name:
                    try:
                        validation_result = validate_strategy_code(file_content)
                        if validation_result['valid']:
                            strategy_info = {
                                'description': strategy_description,
                                'type': 'Uploaded',
                                'code': file_content
                            }
                            st.session_state.strategies[strategy_name] = strategy_info
                            st.success(f"✅ Strategy '{strategy_name}' imported successfully!")
                        else:
                            st.error(f"❌ Strategy validation failed: {validation_result['error']}")
                    except Exception as e:
                        st.error(f"❌ Error importing strategy: {str(e)}")
                else:
                    st.error("Please provide a strategy name")
    
    # Display current strategies
    st.subheader("📚 Current Strategies")
    if st.session_state.strategies:
        for name, info in st.session_state.strategies.items():
            with st.expander(f"📊 {name}"):
                st.write(f"**Description**: {info['description']}")
                st.write(f"**Type**: {info['type']}")
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.code(info['code'][:200] + "..." if len(info['code']) > 200 else info['code'])
                with col2:
                    if st.button(f"Delete", key=f"del_{name}"):
                        del st.session_state.strategies[name]
                        st.rerun()
    else:
        st.info("No strategies created yet. Use the tabs above to add strategies.")

def show_backtesting_page():
    st.header("🔄 Strategy Backtesting")
    
    if not st.session_state.data_provider:
        st.error("❌ Please configure data connection first in the Data Connection page")
        return
    
    if not st.session_state.strategies:
        st.error("❌ Please create or add strategies first in the Strategy Manager page")
        return
    
    # Backtesting configuration
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Configuration")
        
        # Strategy selection
        selected_strategies = st.multiselect(
            "Select Strategies to Test",
            list(st.session_state.strategies.keys()),
            default=list(st.session_state.strategies.keys())[:1] if st.session_state.strategies else []
        )
        
        # Stock symbol
        symbol = st.text_input("Stock Symbol", value="AAPL").upper()
        
        # Date range
        start_date = st.date_input(
            "Start Date",
            value=date.today() - timedelta(days=365)
        )
        end_date = st.date_input(
            "End Date",
            value=date.today()
        )
        
        # Initial capital
        initial_capital = st.number_input(
            "Initial Capital ($)",
            min_value=1000,
            value=100000,
            step=1000
        )
        
        # Position sizing
        position_size = st.slider(
            "Position Size (%)",
            min_value=1,
            max_value=100,
            value=10,
            help="Percentage of capital to risk per trade"
        )
    
    with col2:
        st.subheader("⚙️ Advanced Settings")
        
        # Transaction costs
        commission = st.number_input(
            "Commission per Trade ($)",
            min_value=0.0,
            value=1.0,
            step=0.1
        )
        
        slippage = st.number_input(
            "Slippage (%)",
            min_value=0.0,
            value=0.05,
            step=0.01
        )
        
        # Risk management
        stop_loss = st.number_input(
            "Stop Loss (%)",
            min_value=0.0,
            value=5.0,
            step=0.5,
            help="0 to disable stop loss"
        )
        
        take_profit = st.number_input(
            "Take Profit (%)",
            min_value=0.0,
            value=10.0,
            step=0.5,
            help="0 to disable take profit"
        )
    
    # Run backtest
    if st.button("🚀 Run Backtest", type="primary"):
        if selected_strategies and symbol:
            try:
                with st.spinner("Fetching data and running backtests..."):
                    # Fetch data
                    data = st.session_state.data_provider.get_stock_data(
                        symbol, 
                        start_date.strftime("%Y-%m-%d"), 
                        end_date.strftime("%Y-%m-%d")
                    )
                    
                    if data.empty:
                        st.error("❌ No data found for the specified symbol and date range")
                        return
                    
                    # Run backtests for each strategy
                    backtester = Backtester(
                        initial_capital=initial_capital,
                        commission=commission,
                        slippage=slippage/100,
                        stop_loss=stop_loss/100 if stop_loss > 0 else None,
                        take_profit=take_profit/100 if take_profit > 0 else None
                    )
                    
                    results = {}
                    strategy_engine = StrategyEngine()
                    
                    for strategy_name in selected_strategies:
                        strategy_info = st.session_state.strategies[strategy_name]
                        
                        # Execute strategy
                        signals = strategy_engine.execute_strategy(
                            strategy_info['code'], 
                            data
                        )
                        
                        # Run backtest
                        result = backtester.run_backtest(
                            data, 
                            signals, 
                            position_size/100
                        )
                        
                        results[strategy_name] = result
                    
                    # Store results
                    st.session_state.backtest_results[symbol] = {
                        'data': data,
                        'results': results,
                        'config': {
                            'symbol': symbol,
                            'start_date': start_date,
                            'end_date': end_date,
                            'initial_capital': initial_capital,
                            'position_size': position_size,
                            'commission': commission,
                            'slippage': slippage
                        }
                    }
                    
                    st.success("✅ Backtest completed successfully!")
                    
                    # Show quick results
                    st.subheader("📊 Quick Results")
                    
                    metrics_calculator = PerformanceMetrics()
                    summary_data = []
                    
                    for strategy_name, result in results.items():
                        metrics = metrics_calculator.calculate_metrics(result['portfolio_value'])
                        summary_data.append({
                            'Strategy': strategy_name,
                            'Total Return (%)': f"{metrics['total_return']:.2f}",
                            'Sharpe Ratio': f"{metrics['sharpe_ratio']:.2f}",
                            'Max Drawdown (%)': f"{metrics['max_drawdown']:.2f}",
                            'Win Rate (%)': f"{result['trades']['win_rate']:.2f}" if 'trades' in result else "N/A"
                        })
                    
                    st.dataframe(pd.DataFrame(summary_data))
                    
            except Exception as e:
                st.error(f"❌ Error running backtest: {str(e)}")
        else:
            st.error("Please select at least one strategy and enter a stock symbol")

def show_results_page():
    st.header("📊 Results & Analytics")
    
    if not st.session_state.backtest_results:
        st.warning("⚠️ No backtest results available. Please run a backtest first.")
        return
    
    # Select results to analyze
    available_results = list(st.session_state.backtest_results.keys())
    selected_symbol = st.selectbox("Select Symbol", available_results)
    
    if selected_symbol:
        results_data = st.session_state.backtest_results[selected_symbol]
        data = results_data['data']
        results = results_data['results']
        config = results_data['config']
        
        # Create tabs for different analysis views
        tab1, tab2, tab3, tab4 = st.tabs(["📈 Performance", "📊 Metrics", "🔍 Trade Analysis", "⚖️ Risk Analysis"])
        
        with tab1:
            show_performance_charts(data, results, config)
        
        with tab2:
            show_detailed_metrics(results)
        
        with tab3:
            show_trade_analysis(results)
        
        with tab4:
            show_risk_analysis(results, data)

def show_performance_charts(data, results, config):
    st.subheader("📈 Performance Charts")
    
    chart_generator = ChartGenerator()
    
    # Portfolio value over time
    fig = chart_generator.create_portfolio_chart(data, results)
    st.plotly_chart(fig, use_container_width=True)
    
    # Returns distribution
    col1, col2 = st.columns(2)
    
    with col1:
        fig_returns = chart_generator.create_returns_histogram(results)
        st.plotly_chart(fig_returns, use_container_width=True)
    
    with col2:
        fig_drawdown = chart_generator.create_drawdown_chart(results)
        st.plotly_chart(fig_drawdown, use_container_width=True)

def show_detailed_metrics(results):
    st.subheader("📊 Detailed Performance Metrics")
    
    metrics_calculator = PerformanceMetrics()
    
    for strategy_name, result in results.items():
        with st.expander(f"📈 {strategy_name} Metrics"):
            metrics = metrics_calculator.calculate_all_metrics(
                result['portfolio_value'],
                result.get('trades', {})
            )
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Return", f"{metrics['total_return']:.2f}%")
                st.metric("Annualized Return", f"{metrics['annualized_return']:.2f}%")
                st.metric("Volatility", f"{metrics['volatility']:.2f}%")
            
            with col2:
                st.metric("Sharpe Ratio", f"{metrics['sharpe_ratio']:.2f}")
                st.metric("Sortino Ratio", f"{metrics['sortino_ratio']:.2f}")
                st.metric("Calmar Ratio", f"{metrics['calmar_ratio']:.2f}")
            
            with col3:
                st.metric("Max Drawdown", f"{metrics['max_drawdown']:.2f}%")
                st.metric("VaR (95%)", f"{metrics['var_95']:.2f}%")
                st.metric("Beta", f"{metrics.get('beta', 0):.2f}")

def show_trade_analysis(results):
    st.subheader("🔍 Trade Analysis")
    
    for strategy_name, result in results.items():
        if 'trades' in result and result['trades']['total_trades'] > 0:
            with st.expander(f"💼 {strategy_name} Trades"):
                trades = result['trades']
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Total Trades", trades['total_trades'])
                    st.metric("Win Rate", f"{trades['win_rate']:.2f}%")
                
                with col2:
                    st.metric("Avg Win", f"{trades['avg_win']:.2f}%")
                    st.metric("Avg Loss", f"{trades['avg_loss']:.2f}%")
                
                with col3:
                    st.metric("Best Trade", f"{trades['best_trade']:.2f}%")
                    st.metric("Worst Trade", f"{trades['worst_trade']:.2f}%")
                
                with col4:
                    st.metric("Profit Factor", f"{trades['profit_factor']:.2f}")
                    st.metric("Expectancy", f"{trades['expectancy']:.2f}%")
                
                # Trade distribution chart
                if 'trade_returns' in trades:
                    fig = go.Figure()
                    fig.add_trace(go.Histogram(
                        x=trades['trade_returns'],
                        nbinsx=20,
                        name="Trade Returns"
                    ))
                    fig.update_layout(
                        title="Trade Returns Distribution",
                        xaxis_title="Return (%)",
                        yaxis_title="Frequency"
                    )
                    st.plotly_chart(fig, use_container_width=True)

def show_risk_analysis(results, data):
    st.subheader("⚖️ Risk Analysis")
    
    for strategy_name, result in results.items():
        with st.expander(f"⚠️ {strategy_name} Risk Metrics"):
            portfolio_values = result['portfolio_value']
            returns = portfolio_values.pct_change().dropna()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Risk Metrics**")
                st.write(f"Daily VaR (95%): {np.percentile(returns, 5)*100:.2f}%")
                st.write(f"Daily VaR (99%): {np.percentile(returns, 1)*100:.2f}%")
                st.write(f"Expected Shortfall: {returns[returns <= np.percentile(returns, 5)].mean()*100:.2f}%")
                
            with col2:
                st.write("**Correlation Analysis**")
                benchmark_returns = data['close'].pct_change().dropna()
                correlation = returns.corr(benchmark_returns)
                st.write(f"Correlation with {result.get('symbol', 'Asset')}: {correlation:.3f}")

def show_export_page():
    st.header("📁 Export & Reports")
    
    if not st.session_state.backtest_results:
        st.warning("⚠️ No results to export. Please run a backtest first.")
        return
    
    # Select data to export
    available_results = list(st.session_state.backtest_results.keys())
    selected_symbols = st.multiselect("Select Results to Export", available_results, default=available_results)
    
    if selected_symbols:
        export_format = st.radio("Export Format", ["CSV", "JSON", "Excel"])
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📊 Export Performance Data"):
                try:
                    export_data = export_results(
                        st.session_state.backtest_results,
                        selected_symbols,
                        export_format,
                        "performance"
                    )
                    
                    if export_format == "CSV":
                        st.download_button(
                            label="Download Performance Data (CSV)",
                            data=export_data,
                            file_name=f"performance_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv"
                        )
                    elif export_format == "JSON":
                        st.download_button(
                            label="Download Performance Data (JSON)",
                            data=export_data,
                            file_name=f"performance_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                    elif export_format == "Excel":
                        st.download_button(
                            label="Download Performance Data (Excel)",
                            data=export_data,
                            file_name=f"performance_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
                        
                except Exception as e:
                    st.error(f"❌ Error exporting data: {str(e)}")
        
        with col2:
            if st.button("📈 Generate Report"):
                try:
                    report_data = export_results(
                        st.session_state.backtest_results,
                        selected_symbols,
                        "HTML",
                        "report"
                    )
                    
                    st.download_button(
                        label="Download Complete Report (HTML)",
                        data=report_data,
                        file_name=f"backtest_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                        mime="text/html"
                    )
                    
                except Exception as e:
                    st.error(f"❌ Error generating report: {str(e)}")

if __name__ == "__main__":
    main()
