import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import os

class PolygonDataProvider:
    """
    Data provider for fetching historical stock data from Polygon API
    """
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.polygon.io"
        self.session = requests.Session()
        self.rate_limit_delay = 12  # seconds between requests for free tier
        
    def get_stock_data(self, symbol, start_date, end_date, timespan="day", multiplier=1):
        """
        Fetch historical stock data from Polygon API
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            timespan: Time span ('minute', 'hour', 'day', 'week', 'month', 'quarter', 'year')
            multiplier: Size of the time window
            
        Returns:
            pandas.DataFrame: OHLCV data
        """
        try:
            # Convert dates to required format
            start_date_obj = datetime.strptime(start_date, "%Y-%m-%d")
            end_date_obj = datetime.strptime(end_date, "%Y-%m-%d")
            
            # Format dates for API
            start_date_str = start_date_obj.strftime("%Y-%m-%d")
            end_date_str = end_date_obj.strftime("%Y-%m-%d")
            
            # Construct API URL
            url = f"{self.base_url}/v2/aggs/ticker/{symbol}/range/{multiplier}/{timespan}/{start_date_str}/{end_date_str}"
            
            # Parameters
            params = {
                'adjusted': 'true',
                'sort': 'asc',
                'limit': 50000,
                'apikey': self.api_key
            }
            
            # Make request with rate limiting
            time.sleep(self.rate_limit_delay)
            response = self.session.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('status') == 'OK' and 'results' in data:
                    # Convert to DataFrame
                    df = pd.DataFrame(data['results'])
                    
                    if not df.empty:
                        # Rename columns to standard format
                        df = df.rename(columns={
                            'o': 'open',
                            'h': 'high',
                            'l': 'low',
                            'c': 'close',
                            'v': 'volume',
                            't': 'timestamp'
                        })
                        
                        # Convert timestamp to datetime
                        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
                        df.set_index('timestamp', inplace=True)
                        
                        # Ensure numeric types
                        numeric_columns = ['open', 'high', 'low', 'close', 'volume']
                        for col in numeric_columns:
                            if col in df.columns:
                                df[col] = pd.to_numeric(df[col], errors='coerce')
                        
                        return df
                    else:
                        return pd.DataFrame()
                else:
                    raise Exception(f"API returned status: {data.get('status', 'Unknown')}")
            else:
                raise Exception(f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            raise Exception(f"Error fetching data: {str(e)}")
    
    def get_intraday_data(self, symbol, date, timespan="minute", multiplier=1):
        """
        Fetch intraday data for a specific date
        
        Args:
            symbol: Stock symbol
            date: Date in 'YYYY-MM-DD' format
            timespan: Time span ('minute' or 'hour')
            multiplier: Size of the time window
            
        Returns:
            pandas.DataFrame: Intraday OHLCV data
        """
        return self.get_stock_data(symbol, date, date, timespan, multiplier)
    
    def get_stock_info(self, symbol):
        """
        Get basic information about a stock
        
        Args:
            symbol: Stock symbol
            
        Returns:
            dict: Stock information
        """
        try:
            url = f"{self.base_url}/v3/reference/tickers/{symbol}"
            params = {'apikey': self.api_key}
            
            time.sleep(self.rate_limit_delay)
            response = self.session.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'OK':
                    return data.get('results', {})
            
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
        Get current market status
        
        Returns:
            dict: Market status information
        """
        try:
            url = f"{self.base_url}/v1/marketstatus/now"
            params = {'apikey': self.api_key}
            
            time.sleep(self.rate_limit_delay)
            response = self.session.get(url, params=params)
            
            if response.status_code == 200:
                return response.json()
            
            return {}
            
        except Exception as e:
            print(f"Error fetching market status: {str(e)}")
            return {}
