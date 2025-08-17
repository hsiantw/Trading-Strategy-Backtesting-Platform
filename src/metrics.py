import pandas as pd
import numpy as np
from scipy import stats

class PerformanceMetrics:
    """
    Calculate comprehensive performance metrics for trading strategies
    """
    
    def __init__(self, risk_free_rate=0.02):
        """
        Initialize metrics calculator
        
        Args:
            risk_free_rate: Annual risk-free rate for Sharpe ratio calculation
        """
        self.risk_free_rate = risk_free_rate
    
    def calculate_metrics(self, portfolio_values):
        """
        Calculate basic performance metrics
        
        Args:
            portfolio_values: pandas.Series of portfolio values over time
            
        Returns:
            dict: Dictionary of performance metrics
        """
        if portfolio_values.empty or len(portfolio_values) < 2:
            return self._empty_metrics()
        
        # Calculate returns
        returns = portfolio_values.pct_change().dropna()
        
        if returns.empty:
            return self._empty_metrics()
        
        # Basic metrics
        total_return = ((portfolio_values.iloc[-1] - portfolio_values.iloc[0]) / portfolio_values.iloc[0]) * 100
        
        # Annualized return
        num_periods = len(portfolio_values)
        years = num_periods / 252  # Assuming daily data
        annualized_return = ((portfolio_values.iloc[-1] / portfolio_values.iloc[0]) ** (1/years) - 1) * 100 if years > 0 else 0
        
        # Volatility (annualized)
        volatility = returns.std() * np.sqrt(252) * 100
        
        # Sharpe ratio
        excess_returns = returns - (self.risk_free_rate / 252)
        sharpe_ratio = (excess_returns.mean() / returns.std()) * np.sqrt(252) if returns.std() > 0 else 0
        
        # Maximum drawdown
        max_drawdown = self._calculate_max_drawdown(portfolio_values)
        
        return {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown
        }
    
    def calculate_all_metrics(self, portfolio_values, trade_stats=None):
        """
        Calculate comprehensive performance metrics
        
        Args:
            portfolio_values: pandas.Series of portfolio values over time
            trade_stats: Dictionary of trade statistics
            
        Returns:
            dict: Comprehensive performance metrics
        """
        if portfolio_values.empty or len(portfolio_values) < 2:
            return self._empty_metrics()
        
        basic_metrics = self.calculate_metrics(portfolio_values)
        returns = portfolio_values.pct_change().dropna()
        
        if returns.empty:
            return basic_metrics
        
        # Additional risk metrics
        sortino_ratio = self._calculate_sortino_ratio(returns)
        calmar_ratio = self._calculate_calmar_ratio(portfolio_values)
        var_95 = self._calculate_var(returns, 0.05)
        var_99 = self._calculate_var(returns, 0.01)
        expected_shortfall = self._calculate_expected_shortfall(returns, 0.05)
        
        # Performance ratios
        information_ratio = self._calculate_information_ratio(returns)
        
        # Update basic metrics with additional ones
        comprehensive_metrics = {
            **basic_metrics,
            'sortino_ratio': sortino_ratio,
            'calmar_ratio': calmar_ratio,
            'var_95': var_95,
            'var_99': var_99,
            'expected_shortfall': expected_shortfall,
            'information_ratio': information_ratio,
            'skewness': returns.skew(),
            'kurtosis': returns.kurtosis(),
            'best_month': returns.max() * 100,
            'worst_month': returns.min() * 100,
            'positive_months': (returns > 0).sum(),
            'negative_months': (returns < 0).sum(),
            'total_months': len(returns)
        }
        
        return comprehensive_metrics
    
    def _calculate_max_drawdown(self, portfolio_values):
        """Calculate maximum drawdown"""
        cumulative = portfolio_values / portfolio_values.expanding().max()
        drawdown = (1 - cumulative) * 100
        return drawdown.max()
    
    def _calculate_sortino_ratio(self, returns):
        """Calculate Sortino ratio"""
        downside_returns = returns[returns < 0]
        if len(downside_returns) == 0:
            return float('inf') if returns.mean() > 0 else 0
        
        downside_deviation = downside_returns.std() * np.sqrt(252)
        excess_return = (returns.mean() - self.risk_free_rate / 252) * 252
        
        return excess_return / downside_deviation if downside_deviation > 0 else 0
    
    def _calculate_calmar_ratio(self, portfolio_values):
        """Calculate Calmar ratio"""
        max_drawdown = self._calculate_max_drawdown(portfolio_values)
        if max_drawdown == 0:
            return float('inf')
        
        years = len(portfolio_values) / 252
        annualized_return = ((portfolio_values.iloc[-1] / portfolio_values.iloc[0]) ** (1/years) - 1) * 100
        
        return annualized_return / max_drawdown
    
    def _calculate_var(self, returns, confidence_level):
        """Calculate Value at Risk"""
        return np.percentile(returns, confidence_level * 100) * 100
    
    def _calculate_expected_shortfall(self, returns, confidence_level):
        """Calculate Expected Shortfall (Conditional VaR)"""
        var = np.percentile(returns, confidence_level * 100)
        return returns[returns <= var].mean() * 100
    
    def _calculate_information_ratio(self, returns, benchmark_returns=None):
        """Calculate Information Ratio"""
        if benchmark_returns is None:
            # Use zero returns as benchmark if no benchmark provided
            benchmark_returns = pd.Series(0, index=returns.index)
        
        excess_returns = returns - benchmark_returns
        tracking_error = excess_returns.std() * np.sqrt(252)
        
        if tracking_error == 0:
            return 0
        
        return (excess_returns.mean() * 252) / tracking_error
    
    def _empty_metrics(self):
        """Return empty metrics dictionary"""
        return {
            'total_return': 0,
            'annualized_return': 0,
            'volatility': 0,
            'sharpe_ratio': 0,
            'max_drawdown': 0,
            'sortino_ratio': 0,
            'calmar_ratio': 0,
            'var_95': 0,
            'var_99': 0,
            'expected_shortfall': 0,
            'information_ratio': 0
        }
    
    def calculate_rolling_metrics(self, portfolio_values, window=252):
        """
        Calculate rolling performance metrics
        
        Args:
            portfolio_values: pandas.Series of portfolio values
            window: Rolling window size (default: 252 for 1 year)
            
        Returns:
            pandas.DataFrame: Rolling metrics over time
        """
        if len(portfolio_values) < window:
            return pd.DataFrame()
        
        rolling_metrics = []
        
        for i in range(window, len(portfolio_values)):
            window_values = portfolio_values.iloc[i-window:i]
            metrics = self.calculate_metrics(window_values)
            metrics['date'] = portfolio_values.index[i]
            rolling_metrics.append(metrics)
        
        return pd.DataFrame(rolling_metrics).set_index('date')
    
    def compare_strategies(self, strategy_results):
        """
        Compare multiple strategies
        
        Args:
            strategy_results: Dict of strategy_name -> portfolio_values
            
        Returns:
            pandas.DataFrame: Comparison table
        """
        comparison_data = []
        
        for strategy_name, portfolio_values in strategy_results.items():
            metrics = self.calculate_metrics(portfolio_values)
            metrics['Strategy'] = strategy_name
            comparison_data.append(metrics)
        
        comparison_df = pd.DataFrame(comparison_data)
        comparison_df.set_index('Strategy', inplace=True)
        
        return comparison_df
