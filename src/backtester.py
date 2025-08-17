import pandas as pd
import numpy as np
from datetime import datetime

class Backtester:
    """
    Comprehensive backtesting engine for trading strategies
    """
    
    def __init__(self, initial_capital=100000, commission=1.0, slippage=0.001, 
                 stop_loss=None, take_profit=None):
        """
        Initialize backtester
        
        Args:
            initial_capital: Initial capital amount
            commission: Commission per trade
            slippage: Slippage as percentage (e.g., 0.001 = 0.1%)
            stop_loss: Stop loss percentage (e.g., 0.05 = 5%)
            take_profit: Take profit percentage (e.g., 0.10 = 10%)
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage
        self.stop_loss = stop_loss
        self.take_profit = take_profit
    
    def run_backtest(self, data, signals, position_size=0.1):
        """
        Run comprehensive backtest
        
        Args:
            data: DataFrame with OHLCV data
            signals: DataFrame with trading signals
            position_size: Fraction of capital to use per trade
            
        Returns:
            dict: Comprehensive backtest results
        """
        try:
            # Initialize tracking variables
            cash = self.initial_capital
            position = 0
            entry_price = 0
            trades = []
            portfolio_values = []
            dates = []
            
            # Align signals with data
            signals_aligned = signals.reindex(data.index, fill_value=0)
            
            for i, (date, row) in enumerate(data.iterrows()):
                current_price = row['close']
                signal = signals_aligned['signal'].iloc[i] if i < len(signals_aligned) else 0
                
                # Check for stop loss or take profit
                if position != 0:
                    price_change = (current_price - entry_price) / entry_price
                    
                    # Stop loss check
                    if self.stop_loss and position > 0 and price_change <= -self.stop_loss:
                        signal = -1  # Force sell
                    elif self.stop_loss and position < 0 and price_change >= self.stop_loss:
                        signal = 1  # Force cover
                    
                    # Take profit check
                    elif self.take_profit and position > 0 and price_change >= self.take_profit:
                        signal = -1  # Force sell
                    elif self.take_profit and position < 0 and price_change <= -self.take_profit:
                        signal = 1  # Force cover
                
                # Execute trades based on signals
                if signal == 1 and position <= 0:  # Buy signal
                    if position < 0:  # Close short position first
                        trade_result = self._execute_trade('cover', abs(position), current_price, cash)
                        cash = trade_result['new_cash']
                        trades.append({
                            'date': date,
                            'type': 'cover',
                            'quantity': abs(position),
                            'price': current_price,
                            'value': abs(position) * current_price,
                            'commission': self.commission,
                            'cash_after': cash
                        })
                        position = 0
                    
                    # Open long position
                    trade_value = cash * position_size
                    shares = trade_value / (current_price * (1 + self.slippage))
                    
                    if shares > 0 and cash >= trade_value + self.commission:
                        position = shares
                        cash -= (trade_value + self.commission)
                        entry_price = current_price * (1 + self.slippage)
                        
                        trades.append({
                            'date': date,
                            'type': 'buy',
                            'quantity': shares,
                            'price': entry_price,
                            'value': trade_value,
                            'commission': self.commission,
                            'cash_after': cash
                        })
                
                elif signal == -1 and position >= 0:  # Sell signal
                    if position > 0:  # Close long position
                        sale_price = current_price * (1 - self.slippage)
                        sale_value = position * sale_price
                        cash += (sale_value - self.commission)
                        
                        trades.append({
                            'date': date,
                            'type': 'sell',
                            'quantity': position,
                            'price': sale_price,
                            'value': sale_value,
                            'commission': self.commission,
                            'cash_after': cash
                        })
                        
                        position = 0
                        entry_price = 0
                
                # Calculate current portfolio value
                if position > 0:
                    portfolio_value = cash + (position * current_price)
                elif position < 0:
                    portfolio_value = cash - (abs(position) * current_price)
                else:
                    portfolio_value = cash
                
                portfolio_values.append(portfolio_value)
                dates.append(date)
            
            # Create portfolio value series
            portfolio_series = pd.Series(portfolio_values, index=dates)
            
            # Calculate trade statistics
            trade_stats = self._calculate_trade_statistics(trades)
            
            # Calculate benchmark (buy and hold)
            benchmark = self._calculate_benchmark(data)
            
            return {
                'portfolio_value': portfolio_series,
                'trades': trade_stats,
                'final_cash': cash,
                'final_position': position,
                'benchmark': benchmark,
                'trade_list': trades
            }
            
        except Exception as e:
            raise Exception(f"Backtesting error: {str(e)}")
    
    def _execute_trade(self, trade_type, quantity, price, cash):
        """
        Execute a single trade with slippage and commission
        
        Returns:
            dict: Trade execution results
        """
        if trade_type in ['buy', 'cover']:
            execution_price = price * (1 + self.slippage)
            cost = quantity * execution_price + self.commission
            new_cash = cash - cost
        else:  # sell, short
            execution_price = price * (1 - self.slippage)
            proceeds = quantity * execution_price - self.commission
            new_cash = cash + proceeds
        
        return {
            'execution_price': execution_price,
            'new_cash': new_cash,
            'cost': cost if trade_type in ['buy', 'cover'] else -proceeds
        }
    
    def _calculate_trade_statistics(self, trades):
        """
        Calculate comprehensive trade statistics
        """
        if not trades:
            return {
                'total_trades': 0,
                'win_rate': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'best_trade': 0,
                'worst_trade': 0,
                'profit_factor': 0,
                'expectancy': 0
            }
        
        # Group trades into complete round trips
        trade_returns = []
        buy_trades = []
        
        for trade in trades:
            if trade['type'] in ['buy']:
                buy_trades.append(trade)
            elif trade['type'] in ['sell'] and buy_trades:
                buy_trade = buy_trades.pop(0)
                trade_return = ((trade['price'] - buy_trade['price']) / buy_trade['price']) * 100
                trade_returns.append(trade_return)
        
        if not trade_returns:
            return {
                'total_trades': len(trades),
                'win_rate': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'best_trade': 0,
                'worst_trade': 0,
                'profit_factor': 0,
                'expectancy': 0
            }
        
        # Calculate statistics
        winning_trades = [ret for ret in trade_returns if ret > 0]
        losing_trades = [ret for ret in trade_returns if ret < 0]
        
        win_rate = (len(winning_trades) / len(trade_returns)) * 100 if trade_returns else 0
        avg_win = np.mean(winning_trades) if winning_trades else 0
        avg_loss = np.mean(losing_trades) if losing_trades else 0
        best_trade = max(trade_returns) if trade_returns else 0
        worst_trade = min(trade_returns) if trade_returns else 0
        
        # Profit factor
        total_wins = sum(winning_trades) if winning_trades else 0
        total_losses = abs(sum(losing_trades)) if losing_trades else 0
        profit_factor = total_wins / total_losses if total_losses > 0 else float('inf') if total_wins > 0 else 0
        
        # Expectancy
        expectancy = np.mean(trade_returns) if trade_returns else 0
        
        return {
            'total_trades': len(trade_returns),
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'best_trade': best_trade,
            'worst_trade': worst_trade,
            'profit_factor': profit_factor,
            'expectancy': expectancy,
            'trade_returns': trade_returns
        }
    
    def _calculate_benchmark(self, data):
        """
        Calculate buy and hold benchmark
        """
        start_price = data['close'].iloc[0]
        end_price = data['close'].iloc[-1]
        benchmark_return = ((end_price - start_price) / start_price) * 100
        
        # Calculate benchmark portfolio values
        benchmark_values = (data['close'] / start_price) * self.initial_capital
        
        return {
            'return': benchmark_return,
            'portfolio_values': benchmark_values
        }
