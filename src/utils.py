import pandas as pd
import numpy as np
import json
import io
from datetime import datetime
import ast
import types

def validate_strategy_code(strategy_code):
    """
    Validate trading strategy code
    
    Args:
        strategy_code: Python code string
        
    Returns:
        dict: Validation result
    """
    try:
        # Check syntax
        ast.parse(strategy_code)
        
        # Check for required function
        if 'def strategy_function(' not in strategy_code:
            return {
                'valid': False,
                'error': "Strategy must define a function named 'strategy_function'"
            }
        
        # Check for dangerous operations
        dangerous_keywords = ['import os', 'import sys', 'exec(', 'eval(', '__import__', 'open(', 'file(']
        for keyword in dangerous_keywords:
            if keyword in strategy_code:
                return {
                    'valid': False,
                    'error': f"Dangerous operation detected: {keyword}"
                }
        
        return {'valid': True, 'error': None}
        
    except SyntaxError as e:
        return {
            'valid': False,
            'error': f"Syntax error: {str(e)}"
        }
    except Exception as e:
        return {
            'valid': False,
            'error': f"Validation error: {str(e)}"
        }

def export_results(backtest_results, selected_symbols, export_format, export_type):
    """
    Export backtest results in various formats
    
    Args:
        backtest_results: Dictionary of backtest results
        selected_symbols: List of symbols to export
        export_format: Export format ('CSV', 'JSON', 'Excel', 'HTML')
        export_type: Type of export ('performance', 'trades', 'report')
        
    Returns:
        Exported data as string or bytes
    """
    try:
        if export_type == "performance":
            return _export_performance_data(backtest_results, selected_symbols, export_format)
        elif export_type == "trades":
            return _export_trade_data(backtest_results, selected_symbols, export_format)
        elif export_type == "report":
            return _generate_html_report(backtest_results, selected_symbols)
        else:
            raise ValueError("Invalid export type")
            
    except Exception as e:
        raise Exception(f"Export error: {str(e)}")

def _export_performance_data(backtest_results, selected_symbols, export_format):
    """Export performance data"""
    performance_data = []
    
    for symbol in selected_symbols:
        if symbol in backtest_results:
            results = backtest_results[symbol]['results']
            
            for strategy_name, result in results.items():
                portfolio_values = result['portfolio_value']
                
                # Calculate basic metrics
                total_return = ((portfolio_values.iloc[-1] - portfolio_values.iloc[0]) / portfolio_values.iloc[0]) * 100
                max_value = portfolio_values.max()
                min_value = portfolio_values.min()
                final_value = portfolio_values.iloc[-1]
                
                performance_data.append({
                    'Symbol': symbol,
                    'Strategy': strategy_name,
                    'Start_Date': portfolio_values.index[0].strftime('%Y-%m-%d'),
                    'End_Date': portfolio_values.index[-1].strftime('%Y-%m-%d'),
                    'Initial_Value': portfolio_values.iloc[0],
                    'Final_Value': final_value,
                    'Max_Value': max_value,
                    'Min_Value': min_value,
                    'Total_Return_Pct': total_return,
                    'Total_Return_Dollar': final_value - portfolio_values.iloc[0]
                })
    
    df = pd.DataFrame(performance_data)
    
    if export_format == "CSV":
        return df.to_csv(index=False)
    elif export_format == "JSON":
        return df.to_json(orient='records', indent=2)
    elif export_format == "Excel":
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Performance', index=False)
        return output.getvalue()
    
    return ""

def _export_trade_data(backtest_results, selected_symbols, export_format):
    """Export trade data"""
    trade_data = []
    
    for symbol in selected_symbols:
        if symbol in backtest_results:
            results = backtest_results[symbol]['results']
            
            for strategy_name, result in results.items():
                if 'trade_list' in result:
                    for trade in result['trade_list']:
                        trade_data.append({
                            'Symbol': symbol,
                            'Strategy': strategy_name,
                            'Date': trade['date'].strftime('%Y-%m-%d %H:%M:%S'),
                            'Type': trade['type'],
                            'Quantity': trade['quantity'],
                            'Price': trade['price'],
                            'Value': trade['value'],
                            'Commission': trade['commission'],
                            'Cash_After': trade['cash_after']
                        })
    
    df = pd.DataFrame(trade_data)
    
    if export_format == "CSV":
        return df.to_csv(index=False)
    elif export_format == "JSON":
        return df.to_json(orient='records', indent=2)
    elif export_format == "Excel":
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Trades', index=False)
        return output.getvalue()
    
    return ""

def _generate_html_report(backtest_results, selected_symbols):
    """Generate comprehensive HTML report"""
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Trading Strategy Backtest Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .header {{ background-color: #f8f9fa; padding: 20px; border-radius: 5px; }}
            .summary {{ margin: 20px 0; }}
            .strategy {{ border: 1px solid #ddd; margin: 10px 0; padding: 15px; border-radius: 5px; }}
            .metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; }}
            .metric {{ background-color: #f8f9fa; padding: 10px; border-radius: 3px; }}
            table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📈 Trading Strategy Backtest Report</h1>
            <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
    """
    
    for symbol in selected_symbols:
        if symbol not in backtest_results:
            continue
            
        results_data = backtest_results[symbol]
        config = results_data['config']
        results = results_data['results']
        
        html_content += f"""
        <div class="summary">
            <h2>📊 {symbol} Analysis</h2>
            <p><strong>Period:</strong> {config['start_date']} to {config['end_date']}</p>
            <p><strong>Initial Capital:</strong> ${config['initial_capital']:,.2f}</p>
            <p><strong>Position Size:</strong> {config['position_size']}%</p>
        </div>
        """
        
        for strategy_name, result in results.items():
            portfolio_values = result['portfolio_value']
            
            # Calculate metrics
            total_return = ((portfolio_values.iloc[-1] - portfolio_values.iloc[0]) / portfolio_values.iloc[0]) * 100
            final_value = portfolio_values.iloc[-1]
            
            html_content += f"""
            <div class="strategy">
                <h3>📈 {strategy_name}</h3>
                <div class="metrics">
                    <div class="metric">
                        <strong>Final Portfolio Value</strong><br>
                        ${final_value:,.2f}
                    </div>
                    <div class="metric">
                        <strong>Total Return</strong><br>
                        {total_return:.2f}%
                    </div>
                    <div class="metric">
                        <strong>Total Trades</strong><br>
                        {result.get('trades', {}).get('total_trades', 0)}
                    </div>
                    <div class="metric">
                        <strong>Win Rate</strong><br>
                        {result.get('trades', {}).get('win_rate', 0):.1f}%
                    </div>
                </div>
            </div>
            """
    
    html_content += """
        </body>
    </html>
    """
    
    return html_content

def format_currency(value):
    """Format value as currency"""
    return f"${value:,.2f}"

def format_percentage(value):
    """Format value as percentage"""
    return f"{value:.2f}%"

def calculate_correlation(series1, series2):
    """Calculate correlation between two series"""
    try:
        return series1.corr(series2)
    except:
        return 0

def safe_divide(numerator, denominator, default=0):
    """Safe division with default value"""
    try:
        return numerator / denominator if denominator != 0 else default
    except:
        return default

def clean_data(data):
    """Clean and validate OHLCV data"""
    try:
        # Remove any rows with missing values
        data = data.dropna()
        
        # Ensure positive values for OHLCV
        numeric_cols = ['open', 'high', 'low', 'close', 'volume']
        for col in numeric_cols:
            if col in data.columns:
                data = data[data[col] > 0]
        
        # Ensure high >= low
        if 'high' in data.columns and 'low' in data.columns:
            data = data[data['high'] >= data['low']]
        
        # Sort by index (date)
        data = data.sort_index()
        
        return data
        
    except Exception as e:
        print(f"Warning: Error cleaning data: {str(e)}")
        return data

def resample_data(data, frequency='D'):
    """Resample OHLCV data to different frequency"""
    try:
        resampled = data.resample(frequency).agg({
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }).dropna()
        
        return resampled
        
    except Exception as e:
        print(f"Warning: Error resampling data: {str(e)}")
        return data
