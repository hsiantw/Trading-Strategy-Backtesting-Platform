import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

class ChartGenerator:
    """
    Generate interactive charts for trading strategy analysis
    """
    
    def __init__(self):
        self.colors = {
            'primary': '#1f77b4',
            'secondary': '#ff7f0e',
            'success': '#2ca02c',
            'danger': '#d62728',
            'warning': '#ff9800',
            'info': '#17a2b8'
        }
    
    def create_portfolio_chart(self, data, results):
        """
        Create portfolio performance chart with benchmark comparison
        
        Args:
            data: DataFrame with OHLCV data
            results: Dictionary of strategy results
            
        Returns:
            plotly.graph_objects.Figure
        """
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Portfolio Value Over Time', 'Asset Price'),
            vertical_spacing=0.1,
            row_heights=[0.7, 0.3]
        )
        
        # Add strategy portfolio values
        for strategy_name, result in results.items():
            portfolio_values = result['portfolio_value']
            fig.add_trace(
                go.Scatter(
                    x=portfolio_values.index,
                    y=portfolio_values.values,
                    mode='lines',
                    name=f'{strategy_name} Portfolio',
                    line=dict(width=2)
                ),
                row=1, col=1
            )
            
            # Add benchmark if available
            if 'benchmark' in result:
                benchmark_values = result['benchmark']['portfolio_values']
                fig.add_trace(
                    go.Scatter(
                        x=benchmark_values.index,
                        y=benchmark_values.values,
                        mode='lines',
                        name='Buy & Hold',
                        line=dict(dash='dash', color='gray', width=1)
                    ),
                    row=1, col=1
                )
        
        # Add asset price
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=data['close'],
                mode='lines',
                name='Asset Price',
                line=dict(color='black', width=1)
            ),
            row=2, col=1
        )
        
        # Update layout
        fig.update_layout(
            title='Strategy Performance Analysis',
            height=600,
            showlegend=True,
            hovermode='x unified'
        )
        
        fig.update_xaxes(title_text="Date", row=2, col=1)
        fig.update_yaxes(title_text="Portfolio Value ($)", row=1, col=1)
        fig.update_yaxes(title_text="Price ($)", row=2, col=1)
        
        return fig
    
    def create_returns_histogram(self, results):
        """
        Create returns distribution histogram
        
        Args:
            results: Dictionary of strategy results
            
        Returns:
            plotly.graph_objects.Figure
        """
        fig = go.Figure()
        
        for strategy_name, result in results.items():
            portfolio_values = result['portfolio_value']
            returns = portfolio_values.pct_change().dropna() * 100
            
            fig.add_trace(
                go.Histogram(
                    x=returns,
                    name=f'{strategy_name} Returns',
                    opacity=0.7,
                    nbinsx=50
                )
            )
        
        fig.update_layout(
            title='Daily Returns Distribution',
            xaxis_title='Daily Return (%)',
            yaxis_title='Frequency',
            barmode='overlay',
            height=400
        )
        
        return fig
    
    def create_drawdown_chart(self, results):
        """
        Create drawdown chart
        
        Args:
            results: Dictionary of strategy results
            
        Returns:
            plotly.graph_objects.Figure
        """
        fig = go.Figure()
        
        for strategy_name, result in results.items():
            portfolio_values = result['portfolio_value']
            
            # Calculate drawdown
            cumulative_max = portfolio_values.expanding().max()
            drawdown = ((portfolio_values - cumulative_max) / cumulative_max) * 100
            
            fig.add_trace(
                go.Scatter(
                    x=drawdown.index,
                    y=drawdown.values,
                    mode='lines',
                    name=f'{strategy_name} Drawdown',
                    fill='tonexty' if len(fig.data) == 0 else None,
                    fillcolor='rgba(255, 0, 0, 0.3)'
                )
            )
        
        fig.update_layout(
            title='Portfolio Drawdown',
            xaxis_title='Date',
            yaxis_title='Drawdown (%)',
            height=400,
            hovermode='x unified'
        )
        
        return fig
    
    def create_monthly_returns_heatmap(self, portfolio_values):
        """
        Create monthly returns heatmap
        
        Args:
            portfolio_values: pandas.Series of portfolio values
            
        Returns:
            plotly.graph_objects.Figure
        """
        # Calculate monthly returns
        monthly_values = portfolio_values.resample('M').last()
        monthly_returns = monthly_values.pct_change().dropna() * 100
        
        # Create pivot table for heatmap
        monthly_returns.index = pd.to_datetime(monthly_returns.index)
        monthly_returns_df = pd.DataFrame({
            'Year': monthly_returns.index.year,
            'Month': monthly_returns.index.strftime('%b'),
            'Return': monthly_returns.values
        })
        
        pivot_table = monthly_returns_df.pivot(index='Year', columns='Month', values='Return')
        
        # Reorder columns to match calendar months
        month_order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        pivot_table = pivot_table.reindex(columns=month_order)
        
        fig = go.Figure(data=go.Heatmap(
            z=pivot_table.values,
            x=pivot_table.columns,
            y=pivot_table.index,
            colorscale='RdYlGn',
            text=np.round(pivot_table.values, 2),
            texttemplate='%{text}%',
            textfont={"size": 10},
            hoverongaps=False
        ))
        
        fig.update_layout(
            title='Monthly Returns Heatmap (%)',
            xaxis_title='Month',
            yaxis_title='Year',
            height=400
        )
        
        return fig
    
    def create_risk_return_scatter(self, strategy_metrics):
        """
        Create risk-return scatter plot
        
        Args:
            strategy_metrics: Dictionary of strategy_name -> metrics
            
        Returns:
            plotly.graph_objects.Figure
        """
        fig = go.Figure()
        
        for strategy_name, metrics in strategy_metrics.items():
            fig.add_trace(
                go.Scatter(
                    x=[metrics['volatility']],
                    y=[metrics['annualized_return']],
                    mode='markers+text',
                    name=strategy_name,
                    text=[strategy_name],
                    textposition='top center',
                    marker=dict(size=12)
                )
            )
        
        fig.update_layout(
            title='Risk-Return Analysis',
            xaxis_title='Volatility (Annual %)',
            yaxis_title='Annualized Return (%)',
            height=500,
            showlegend=False
        )
        
        return fig
    
    def create_rolling_sharpe_chart(self, portfolio_values, window=252):
        """
        Create rolling Sharpe ratio chart
        
        Args:
            portfolio_values: pandas.Series of portfolio values
            window: Rolling window size
            
        Returns:
            plotly.graph_objects.Figure
        """
        returns = portfolio_values.pct_change().dropna()
        rolling_sharpe = returns.rolling(window).mean() / returns.rolling(window).std() * np.sqrt(252)
        
        fig = go.Figure()
        
        fig.add_trace(
            go.Scatter(
                x=rolling_sharpe.index,
                y=rolling_sharpe.values,
                mode='lines',
                name='Rolling Sharpe Ratio',
                line=dict(width=2)
            )
        )
        
        # Add horizontal line at 0
        fig.add_hline(y=0, line_dash="dash", line_color="gray")
        fig.add_hline(y=1, line_dash="dash", line_color="green", annotation_text="Good")
        fig.add_hline(y=2, line_dash="dash", line_color="blue", annotation_text="Excellent")
        
        fig.update_layout(
            title=f'Rolling Sharpe Ratio ({window} days)',
            xaxis_title='Date',
            yaxis_title='Sharpe Ratio',
            height=400
        )
        
        return fig
    
    def create_trade_analysis_chart(self, trades):
        """
        Create trade analysis chart
        
        Args:
            trades: List of trade dictionaries
            
        Returns:
            plotly.graph_objects.Figure
        """
        if not trades:
            return go.Figure().add_annotation(
                text="No trades to display",
                x=0.5, y=0.5,
                showarrow=False
            )
        
        # Calculate trade returns
        trade_returns = []
        buy_trades = {}
        
        for trade in trades:
            if trade['type'] == 'buy':
                buy_trades[trade['date']] = trade
            elif trade['type'] == 'sell' and buy_trades:
                # Find matching buy trade
                buy_date = max([date for date in buy_trades.keys() if date <= trade['date']])
                buy_trade = buy_trades.pop(buy_date)
                
                trade_return = ((trade['price'] - buy_trade['price']) / buy_trade['price']) * 100
                trade_returns.append({
                    'date': trade['date'],
                    'return': trade_return,
                    'cumulative': sum([t['return'] for t in trade_returns]) + trade_return
                })
        
        if not trade_returns:
            return go.Figure().add_annotation(
                text="No completed trades to display",
                x=0.5, y=0.5,
                showarrow=False
            )
        
        df = pd.DataFrame(trade_returns)
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Individual Trade Returns', 'Cumulative Trade Returns'),
            vertical_spacing=0.1
        )
        
        # Individual trade returns
        colors = ['green' if ret >= 0 else 'red' for ret in df['return']]
        fig.add_trace(
            go.Bar(
                x=df['date'],
                y=df['return'],
                name='Trade Return',
                marker_color=colors
            ),
            row=1, col=1
        )
        
        # Cumulative trade returns
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=df['cumulative'],
                mode='lines+markers',
                name='Cumulative Return',
                line=dict(width=2)
            ),
            row=2, col=1
        )
        
        fig.update_layout(
            title='Trade Analysis',
            height=600,
            showlegend=False
        )
        
        fig.update_yaxes(title_text="Return (%)", row=1, col=1)
        fig.update_yaxes(title_text="Cumulative Return (%)", row=2, col=1)
        fig.update_xaxes(title_text="Date", row=2, col=1)
        
        return fig
