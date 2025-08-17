"""
Sample trading strategies for the backtesting platform
"""

SAMPLE_STRATEGIES = {
    "Simple Moving Average Crossover": {
        "description": "Buy when short-term SMA crosses above long-term SMA, sell when it crosses below",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    Simple Moving Average Crossover Strategy
    
    Buy signal when 10-day SMA crosses above 30-day SMA
    Sell signal when 10-day SMA crosses below 30-day SMA
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate moving averages
    data['sma_short'] = data['close'].rolling(window=10).mean()
    data['sma_long'] = data['close'].rolling(window=30).mean()
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: short SMA crosses above long SMA
    data.loc[data['sma_short'] > data['sma_long'], 'signal'] = 1
    
    # Sell signal: short SMA crosses below long SMA  
    data.loc[data['sma_short'] < data['sma_long'], 'signal'] = -1
    
    # Only generate signal on crossover (not continuous)
    data['prev_short'] = data['sma_short'].shift(1)
    data['prev_long'] = data['sma_long'].shift(1)
    
    # Reset signals to only trigger on crossover
    cross_above = (data['sma_short'] > data['sma_long']) & (data['prev_short'] <= data['prev_long'])
    cross_below = (data['sma_short'] < data['sma_long']) & (data['prev_short'] >= data['prev_long'])
    
    data['signal'] = 0
    data.loc[cross_above, 'signal'] = 1
    data.loc[cross_below, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "RSI Mean Reversion": {
        "description": "Buy when RSI < 30 (oversold), sell when RSI > 70 (overbought)",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    RSI Mean Reversion Strategy
    
    Buy when RSI is below 30 (oversold condition)
    Sell when RSI is above 70 (overbought condition)
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate RSI
    def calculate_rsi(prices, window=14):
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    data['rsi'] = calculate_rsi(data['close'])
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: RSI < 30 (oversold)
    data.loc[data['rsi'] < 30, 'signal'] = 1
    
    # Sell signal: RSI > 70 (overbought)
    data.loc[data['rsi'] > 70, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Bollinger Bands Breakout": {
        "description": "Buy when price breaks above upper band, sell when price breaks below lower band",
        "type": "Technical", 
        "code": """def strategy_function(data):
    \"\"\"
    Bollinger Bands Breakout Strategy
    
    Buy when price closes above upper Bollinger Band
    Sell when price closes below lower Bollinger Band
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate Bollinger Bands
    window = 20
    data['bb_middle'] = data['close'].rolling(window=window).mean()
    bb_std = data['close'].rolling(window=window).std()
    data['bb_upper'] = data['bb_middle'] + (bb_std * 2)
    data['bb_lower'] = data['bb_middle'] - (bb_std * 2)
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: price breaks above upper band
    data.loc[data['close'] > data['bb_upper'], 'signal'] = 1
    
    # Sell signal: price breaks below lower band
    data.loc[data['close'] < data['bb_lower'], 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "MACD Momentum": {
        "description": "Buy when MACD line crosses above signal line, sell when it crosses below",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    MACD Momentum Strategy
    
    Buy when MACD line crosses above signal line
    Sell when MACD line crosses below signal line
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate MACD
    ema_12 = data['close'].ewm(span=12).mean()
    ema_26 = data['close'].ewm(span=26).mean()
    data['macd'] = ema_12 - ema_26
    data['macd_signal'] = data['macd'].ewm(span=9).mean()
    data['macd_histogram'] = data['macd'] - data['macd_signal']
    
    # Generate signals based on MACD crossover
    data['signal'] = 0
    
    # Previous values for crossover detection
    data['prev_macd'] = data['macd'].shift(1)
    data['prev_signal'] = data['macd_signal'].shift(1)
    
    # Buy signal: MACD crosses above signal line
    cross_above = (data['macd'] > data['macd_signal']) & (data['prev_macd'] <= data['prev_signal'])
    data.loc[cross_above, 'signal'] = 1
    
    # Sell signal: MACD crosses below signal line
    cross_below = (data['macd'] < data['macd_signal']) & (data['prev_macd'] >= data['prev_signal'])
    data.loc[cross_below, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Golden Cross": {
        "description": "Buy when 50-day SMA crosses above 200-day SMA, sell on opposite cross",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    Golden Cross Strategy
    
    Buy when 50-day SMA crosses above 200-day SMA (Golden Cross)
    Sell when 50-day SMA crosses below 200-day SMA (Death Cross)
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate moving averages
    data['sma_50'] = data['close'].rolling(window=50).mean()
    data['sma_200'] = data['close'].rolling(window=200).mean()
    
    # Generate signals
    data['signal'] = 0
    
    # Previous values for crossover detection
    data['prev_sma_50'] = data['sma_50'].shift(1)
    data['prev_sma_200'] = data['sma_200'].shift(1)
    
    # Golden Cross: 50-day SMA crosses above 200-day SMA
    golden_cross = (data['sma_50'] > data['sma_200']) & (data['prev_sma_50'] <= data['prev_sma_200'])
    data.loc[golden_cross, 'signal'] = 1
    
    # Death Cross: 50-day SMA crosses below 200-day SMA
    death_cross = (data['sma_50'] < data['sma_200']) & (data['prev_sma_50'] >= data['prev_sma_200'])
    data.loc[death_cross, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Volume Breakout": {
        "description": "Buy on high volume price breakouts above 20-day high, sell on volume breakdown",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    Volume Breakout Strategy
    
    Buy when price breaks 20-day high with above-average volume
    Sell when price breaks 20-day low with above-average volume
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate indicators
    data['high_20'] = data['high'].rolling(window=20).max()
    data['low_20'] = data['low'].rolling(window=20).min()
    data['volume_avg'] = data['volume'].rolling(window=20).mean()
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: price breaks above 20-day high with high volume
    breakout_up = (data['close'] > data['high_20'].shift(1)) & (data['volume'] > data['volume_avg'] * 1.5)
    data.loc[breakout_up, 'signal'] = 1
    
    # Sell signal: price breaks below 20-day low with high volume
    breakout_down = (data['close'] < data['low_20'].shift(1)) & (data['volume'] > data['volume_avg'] * 1.5)
    data.loc[breakout_down, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Multi-Timeframe Trend": {
        "description": "Combines short-term and long-term trend indicators for trade signals",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    Multi-Timeframe Trend Strategy
    
    Combines multiple timeframe analysis:
    - Short-term: 5 and 20 day moving averages
    - Long-term: 50 day moving average for trend direction
    - Entry: When short-term aligns with long-term trend
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate moving averages for different timeframes
    data['sma_5'] = data['close'].rolling(window=5).mean()
    data['sma_20'] = data['close'].rolling(window=20).mean()
    data['sma_50'] = data['close'].rolling(window=50).mean()
    
    # Determine long-term trend
    data['long_trend'] = 0
    data.loc[data['close'] > data['sma_50'], 'long_trend'] = 1  # Uptrend
    data.loc[data['close'] < data['sma_50'], 'long_trend'] = -1  # Downtrend
    
    # Generate signals
    data['signal'] = 0
    
    # Previous values for crossover detection
    data['prev_sma_5'] = data['sma_5'].shift(1)
    data['prev_sma_20'] = data['sma_20'].shift(1)
    
    # Buy signal: 5-day crosses above 20-day in uptrend
    buy_cross = (data['sma_5'] > data['sma_20']) & (data['prev_sma_5'] <= data['prev_sma_20'])
    buy_signal = buy_cross & (data['long_trend'] == 1)
    data.loc[buy_signal, 'signal'] = 1
    
    # Sell signal: 5-day crosses below 20-day in downtrend
    sell_cross = (data['sma_5'] < data['sma_20']) & (data['prev_sma_5'] >= data['prev_sma_20'])
    sell_signal = sell_cross & (data['long_trend'] == -1)
    data.loc[sell_signal, 'signal'] = -1
    
    return data[['signal']]
"""
    }
}
