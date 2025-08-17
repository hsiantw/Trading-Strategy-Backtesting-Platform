import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import os

class StockDataProvider:
    """
    Data provider for fetching historical stock data from stockdata.org API
    """
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.stockdata.org/v1"
        self.session = requests.Session()
        self.rate_limit_delay = 1  # seconds between requests
        
    def get_stock_data(self, symbol, start_date, end_date, interval="day"):
        """
        Fetch historical stock data from stockdata.org API
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            interval: Time interval ('minute', '5minute', '15minute', '30minute', 'hour', '4hour', 'day', 'week', 'month')
            
        Returns:
            pandas.DataFrame: OHLCV data
        """
        try:
            # Map timeframes to StockData.org API intervals (only supports minute and hour)
            interval_mapping = {
                "minute": "minute",
                "5minute": "minute",  # Use minute data and resample
                "15minute": "minute", # Use minute data and resample
                "30minute": "minute", # Use minute data and resample
                "hour": "hour",
                "4hour": "hour",      # Use hour data and resample
                "day": "hour",        # Use hour data and aggregate to daily
                "week": "hour",       # Use hour data and aggregate to weekly
                "month": "hour"       # Use hour data and aggregate to monthly
            }
            
            # Get the API interval
            api_interval = interval_mapping.get(interval, interval)
            
            # For daily and longer timeframes, use different approach
            if interval in ["day", "week", "month"]:
                return self._get_daily_data(symbol, start_date, end_date, api_interval)
            else:
                # Get raw data and resample if needed
                raw_data = self._get_intraday_data(symbol, start_date, end_date, api_interval)
                
                if raw_data.empty:
                    return raw_data
                
                # Resample if needed for specific intervals
                if interval == "5minute":
                    return self._resample_data(raw_data, '5T')
                elif interval == "15minute":
                    return self._resample_data(raw_data, '15T')
                elif interval == "30minute":
                    return self._resample_data(raw_data, '30T')
                elif interval == "4hour":
                    return self._resample_data(raw_data, '4H')
                else:
                    return raw_data
                
        except Exception as e:
            raise Exception(f"Error fetching data: {str(e)}")
    
    def _get_daily_data(self, symbol, start_date, end_date, api_interval="1d"):
        """Get daily aggregated data using hourly intraday data or direct daily API"""
        try:
            # Use intraday hour data and aggregate to daily
            hourly_data = self._get_intraday_data(symbol, start_date, end_date, "hour")
            
            if hourly_data.empty:
                return pd.DataFrame()
            
            # Aggregate hourly data to daily
            daily_data = hourly_data.resample('D').agg({
                'open': 'first',
                'high': 'max',
                'low': 'min',
                'close': 'last',
                'volume': 'sum'
            }).dropna()
            
            return daily_data
            
        except Exception as e:
            # Fallback to quote data for recent prices
            try:
                quote_data = self.get_current_quote(symbol)
                if quote_data:
                    # Create single row DataFrame with current quote
                    df = pd.DataFrame([{
                        'open': quote_data['day_open'],
                        'high': quote_data['day_high'],
                        'low': quote_data['day_low'],
                        'close': quote_data['price'],
                        'volume': quote_data['volume']
                    }])
                    df.index = [pd.to_datetime('today').normalize()]
                    return df
                else:
                    return pd.DataFrame()
            except:
                raise Exception(f"Error fetching daily data: {str(e)}")
    
    def _get_intraday_data(self, symbol, start_date, end_date, interval):
        """Get intraday data from stockdata.org API"""
        try:
            # Construct API URL for intraday data
            url = f"{self.base_url}/data/intraday"
            
            # Parameters
            params = {
                'api_token': self.api_key,
                'symbols': symbol,
                'interval': interval,
                'date_from': start_date,
                'date_to': end_date,
                'sort': 'asc'
            }
            
            # Make request with rate limiting
            time.sleep(self.rate_limit_delay)
            response = self.session.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'data' in data and data['data']:
                    # Convert to DataFrame
                    rows = []
                    for item in data['data']:
                        row = {
                            'timestamp': item['date'],
                            'open': item['data']['open'],
                            'high': item['data']['high'],
                            'low': item['data']['low'],
                            'close': item['data']['close'],
                            'volume': item['data']['volume']
                        }
                        rows.append(row)
                    
                    df = pd.DataFrame(rows)
                    
                    if not df.empty:
                        # Convert timestamp to datetime and set as index
                        df['timestamp'] = pd.to_datetime(df['timestamp'])
                        df.set_index('timestamp', inplace=True)
                        
                        # Ensure numeric types
                        numeric_columns = ['open', 'high', 'low', 'close', 'volume']
                        for col in numeric_columns:
                            if col in df.columns:
                                df[col] = pd.to_numeric(df[col], errors='coerce')
                        
                        return df.sort_index()
                    else:
                        return pd.DataFrame()
                else:
                    return pd.DataFrame()
            else:
                raise Exception(f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            raise Exception(f"Error fetching intraday data: {str(e)}")
    
    def _resample_data(self, df, freq):
        """Resample OHLCV data to specified frequency"""
        try:
            if df.empty:
                return df
            
            # Resample the data
            resampled = df.resample(freq).agg({
                'open': 'first',
                'high': 'max',
                'low': 'min',
                'close': 'last',
                'volume': 'sum'
            }).dropna()
            
            return resampled
            
        except Exception as e:
            raise Exception(f"Error resampling data: {str(e)}")
    
    def get_current_quote(self, symbol):
        """
        Get current quote for a stock symbol
        
        Args:
            symbol: Stock symbol
            
        Returns:
            dict: Current quote data
        """
        try:
            url = f"{self.base_url}/data/quote"
            params = {
                'api_token': self.api_key,
                'symbols': symbol
            }
            
            time.sleep(self.rate_limit_delay)
            response = self.session.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                if 'data' in data and data['data']:
                    return data['data'][0]  # Return first (and only) quote
            
            return {}
            
        except Exception as e:
            print(f"Error fetching quote: {str(e)}")
            return {}
    
    def get_intraday_data(self, symbol, date, interval="minute"):
        """
        Fetch intraday data for a specific date
        
        Args:
            symbol: Stock symbol
            date: Date in 'YYYY-MM-DD' format
            interval: Time interval ('minute' or 'hour')
            
        Returns:
            pandas.DataFrame: Intraday OHLCV data
        """
        return self.get_stock_data(symbol, date, date, interval)
    
    def get_stock_info(self, symbol):
        """
        Get basic information about a stock using quote endpoint
        
        Args:
            symbol: Stock symbol
            
        Returns:
            dict: Stock information
        """
        try:
            quote_data = self.get_current_quote(symbol)
            if quote_data:
                return {
                    'ticker': quote_data.get('ticker'),
                    'name': quote_data.get('name'),
                    'exchange': quote_data.get('exchange_long'),
                    'currency': quote_data.get('currency'),
                    'market_cap': quote_data.get('market_cap')
                }
            return {}
            
        except Exception as e:
            print(f"Error fetching stock info: {str(e)}")
            return {}
    
    def validate_symbol(self, symbol):
        """
        Validate if a stock symbol exists
        
        Args:
            symbol: Stock symbol to validate
            
        Returns:
            bool: True if symbol exists, False otherwise
        """
        try:
            info = self.get_stock_info(symbol)
            return bool(info)
        except:
            return False
    
    def get_market_status(self):
        """
        Get market status (simplified for stockdata.org)
        
        Returns:
            dict: Market status information
        """
        try:
            # stockdata.org doesn't have a specific market status endpoint
            # We'll use current quote to determine if market is active
            quote_data = self.get_current_quote('AAPL')  # Use AAPL as market indicator
            if quote_data:
                return {
                    'market': 'US',
                    'status': 'open' if quote_data.get('price') else 'closed'
                }
            return {'market': 'US', 'status': 'unknown'}
            
        except Exception as e:
            print(f"Error fetching market status: {str(e)}")
            return {'market': 'US', 'status': 'unknown'}
