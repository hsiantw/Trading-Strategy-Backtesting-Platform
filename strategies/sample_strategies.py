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
    },
    
    "Stochastic Oscillator Cross": {
        "description": "Buy when %K crosses above %D in oversold region, sell when crossing below in overbought",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    Stochastic Oscillator Crossover Strategy
    
    Buy when %K line crosses above %D line in oversold territory
    Sell when %K line crosses below %D line in overbought territory
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate Stochastic Oscillator
    def calculate_stochastic(high, low, close, k_window=14, d_window=3):
        lowest_low = low.rolling(window=k_window).min()
        highest_high = high.rolling(window=k_window).max()
        k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
        d_percent = k_percent.rolling(window=d_window).mean()
        return k_percent, d_percent
    
    data['stoch_k'], data['stoch_d'] = calculate_stochastic(data['high'], data['low'], data['close'])
    
    # Generate signals
    data['signal'] = 0
    
    # Previous values for crossover detection
    data['prev_k'] = data['stoch_k'].shift(1)
    data['prev_d'] = data['stoch_d'].shift(1)
    
    # Buy signal: %K crosses above %D in oversold region (< 20)
    buy_cross = (data['stoch_k'] > data['stoch_d']) & (data['prev_k'] <= data['prev_d'])
    buy_oversold = buy_cross & (data['stoch_k'] < 30)
    data.loc[buy_oversold, 'signal'] = 1
    
    # Sell signal: %K crosses below %D in overbought region (> 80)
    sell_cross = (data['stoch_k'] < data['stoch_d']) & (data['prev_k'] >= data['prev_d'])
    sell_overbought = sell_cross & (data['stoch_k'] > 70)
    data.loc[sell_overbought, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Support Resistance Bounce": {
        "description": "Buy at support levels, sell at resistance levels based on pivot points",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    Support and Resistance Bounce Trading
    
    Identifies support and resistance levels and trades bounces
    Buy near support, sell near resistance
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate pivot points and support/resistance levels
    data['pivot'] = (data['high'] + data['low'] + data['close']) / 3
    data['pivot_ma'] = data['pivot'].rolling(window=20).mean()
    
    # Calculate dynamic support and resistance
    data['resistance'] = data['high'].rolling(window=20).max()
    data['support'] = data['low'].rolling(window=20).min()
    
    # Calculate distance to support/resistance as percentage
    data['dist_to_resistance'] = (data['resistance'] - data['close']) / data['close']
    data['dist_to_support'] = (data['close'] - data['support']) / data['close']
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: Price near support (within 2%) with upward momentum
    near_support = data['dist_to_support'] < 0.02
    upward_momentum = data['close'] > data['close'].shift(1)
    data.loc[near_support & upward_momentum, 'signal'] = 1
    
    # Sell signal: Price near resistance (within 2%) with downward momentum
    near_resistance = data['dist_to_resistance'] < 0.02
    downward_momentum = data['close'] < data['close'].shift(1)
    data.loc[near_resistance & downward_momentum, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Breakout Trading": {
        "description": "Buy when price breaks above resistance, sell when price breaks below support",
        "type": "Breakout",
        "code": """def strategy_function(data):
    \"\"\"
    Breakout Trading Strategy
    
    Buy when price breaks above recent high (resistance)
    Sell when price breaks below recent low (support)
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate breakout levels
    lookback_period = 20
    data['resistance'] = data['high'].rolling(window=lookback_period).max()
    data['support'] = data['low'].rolling(window=lookback_period).min()
    
    # Calculate volume confirmation
    data['avg_volume'] = data['volume'].rolling(window=lookback_period).mean()
    data['volume_surge'] = data['volume'] > (data['avg_volume'] * 1.5)
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: Close above resistance with volume confirmation
    breakout_up = data['close'] > data['resistance'].shift(1)
    data.loc[breakout_up & data['volume_surge'], 'signal'] = 1
    
    # Sell signal: Close below support with volume confirmation
    breakdown = data['close'] < data['support'].shift(1)
    data.loc[breakdown & data['volume_surge'], 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Fibonacci Retracement": {
        "description": "Buy at Fibonacci retracement levels (38.2%, 50%, 61.8%) in trending markets",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    Fibonacci Retracement Strategy
    
    Identifies Fibonacci retracement levels and trades bounces
    Buy at 38.2%, 50%, or 61.8% retracement levels in uptrends
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate swing highs and lows
    window = 20
    data['swing_high'] = data['high'].rolling(window=window, center=True).max()
    data['swing_low'] = data['low'].rolling(window=window, center=True).min()
    
    # Calculate Fibonacci retracement levels
    data['fib_range'] = data['swing_high'] - data['swing_low']
    data['fib_382'] = data['swing_high'] - (data['fib_range'] * 0.382)
    data['fib_500'] = data['swing_high'] - (data['fib_range'] * 0.500)
    data['fib_618'] = data['swing_high'] - (data['fib_range'] * 0.618)
    
    # Identify trend
    data['trend'] = 0
    data['sma_50'] = data['close'].rolling(window=50).mean()
    data.loc[data['close'] > data['sma_50'], 'trend'] = 1  # Uptrend
    data.loc[data['close'] < data['sma_50'], 'trend'] = -1  # Downtrend
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: Price bounces from Fibonacci levels in uptrend
    at_fib_382 = (data['close'] <= data['fib_382']) & (data['close'] >= data['fib_382'] * 0.99)
    at_fib_500 = (data['close'] <= data['fib_500']) & (data['close'] >= data['fib_500'] * 0.99)
    at_fib_618 = (data['close'] <= data['fib_618']) & (data['close'] >= data['fib_618'] * 0.99)
    
    fib_bounce = (at_fib_382 | at_fib_500 | at_fib_618) & (data['trend'] == 1)
    upward_momentum = data['close'] > data['close'].shift(1)
    data.loc[fib_bounce & upward_momentum, 'signal'] = 1
    
    return data[['signal']]
"""
    },
    
    "Moving Average Pullback": {
        "description": "Buy dips to moving average in established uptrends",
        "type": "Trend Following",
        "code": """def strategy_function(data):
    \"\"\"
    Moving Average Pullback Strategy
    
    Buy when price pulls back to moving average in uptrend
    Sell when price pulls back to moving average in downtrend
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate moving averages
    data['sma_20'] = data['close'].rolling(window=20).mean()
    data['sma_50'] = data['close'].rolling(window=50).mean()
    
    # Identify trend
    data['trend'] = 0
    data.loc[data['sma_20'] > data['sma_50'], 'trend'] = 1  # Uptrend
    data.loc[data['sma_20'] < data['sma_50'], 'trend'] = -1  # Downtrend
    
    # Calculate distance from moving average
    data['dist_from_ma'] = (data['close'] - data['sma_20']) / data['sma_20']
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: Price near 20-day MA in uptrend (within 2%)
    near_ma_up = (abs(data['dist_from_ma']) < 0.02) & (data['trend'] == 1)
    bouncing_up = (data['close'] > data['low'].rolling(window=3).min()) & (data['close'] > data['close'].shift(1))
    data.loc[near_ma_up & bouncing_up, 'signal'] = 1
    
    # Sell signal: Price near 20-day MA in downtrend
    near_ma_down = (abs(data['dist_from_ma']) < 0.02) & (data['trend'] == -1)
    bouncing_down = (data['close'] < data['high'].rolling(window=3).max()) & (data['close'] < data['close'].shift(1))
    data.loc[near_ma_down & bouncing_down, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Donchian Channel Breakout": {
        "description": "Buy when price breaks above upper Donchian channel, sell when breaks below lower channel",
        "type": "Breakout",
        "code": """def strategy_function(data):
    \"\"\"
    Donchian Channel Breakout Strategy
    
    Buy when price breaks above highest high of N periods
    Sell when price breaks below lowest low of N periods
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate Donchian Channels
    period = 20
    data['donchian_upper'] = data['high'].rolling(window=period).max()
    data['donchian_lower'] = data['low'].rolling(window=period).min()
    data['donchian_middle'] = (data['donchian_upper'] + data['donchian_lower']) / 2
    
    # Calculate ATR for volatility filter
    data['tr'] = np.maximum(
        data['high'] - data['low'],
        np.maximum(
            abs(data['high'] - data['close'].shift(1)),
            abs(data['low'] - data['close'].shift(1))
        )
    )
    data['atr'] = data['tr'].rolling(window=14).mean()
    data['volatility_filter'] = data['atr'] > data['atr'].rolling(window=50).mean()
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: Close above upper Donchian channel
    breakout_up = data['close'] > data['donchian_upper'].shift(1)
    data.loc[breakout_up & data['volatility_filter'], 'signal'] = 1
    
    # Sell signal: Close below lower Donchian channel
    breakout_down = data['close'] < data['donchian_lower'].shift(1)
    data.loc[breakout_down & data['volatility_filter'], 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Parabolic SAR Trend": {
        "description": "Follow trends using Parabolic SAR indicator for entry and exit signals",
        "type": "Trend Following",
        "code": """def strategy_function(data):
    \"\"\"
    Parabolic SAR Trend Following Strategy
    
    Buy when SAR switches below price (trend change to up)
    Sell when SAR switches above price (trend change to down)
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate Parabolic SAR
    def calculate_parabolic_sar(high, low, close, af_step=0.02, af_max=0.2):
        length = len(close)
        psar = np.zeros(length)
        trend = np.zeros(length)
        af = af_step
        ep = 0
        
        # Initialize
        psar[0] = low[0]
        trend[0] = 1  # 1 for uptrend, -1 for downtrend
        
        for i in range(1, length):
            if trend[i-1] == 1:  # Uptrend
                psar[i] = psar[i-1] + af * (ep - psar[i-1])
                if high[i] > ep:
                    ep = high[i]
                    af = min(af + af_step, af_max)
                if low[i] <= psar[i]:
                    trend[i] = -1
                    psar[i] = ep
                    ep = low[i]
                    af = af_step
                else:
                    trend[i] = 1
            else:  # Downtrend
                psar[i] = psar[i-1] + af * (ep - psar[i-1])
                if low[i] < ep:
                    ep = low[i]
                    af = min(af + af_step, af_max)
                if high[i] >= psar[i]:
                    trend[i] = 1
                    psar[i] = ep
                    ep = high[i]
                    af = af_step
                else:
                    trend[i] = -1
        
        return psar, trend
    
    data['psar'], data['psar_trend'] = calculate_parabolic_sar(
        data['high'].values, data['low'].values, data['close'].values
    )
    
    # Generate signals
    data['signal'] = 0
    data['prev_trend'] = data['psar_trend'].shift(1)
    
    # Buy signal: Trend changes from -1 to 1 (SAR below price)
    trend_up = (data['psar_trend'] == 1) & (data['prev_trend'] == -1)
    data.loc[trend_up, 'signal'] = 1
    
    # Sell signal: Trend changes from 1 to -1 (SAR above price)
    trend_down = (data['psar_trend'] == -1) & (data['prev_trend'] == 1)
    data.loc[trend_down, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "ADX Trend Strength": {
        "description": "Enter trades only when ADX shows strong trend (>25), exit when trend weakens",
        "type": "Trend Following",
        "code": """def strategy_function(data):
    \"\"\"
    ADX (Average Directional Index) Trend Strength Strategy
    
    Only trade when ADX > 25 (strong trend)
    Use +DI and -DI crossovers for entry signals
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate True Range
    data['tr'] = np.maximum(
        data['high'] - data['low'],
        np.maximum(
            abs(data['high'] - data['close'].shift(1)),
            abs(data['low'] - data['close'].shift(1))
        )
    )
    
    # Calculate Directional Movement
    data['dm_plus'] = np.where(
        (data['high'] - data['high'].shift(1)) > (data['low'].shift(1) - data['low']),
        np.maximum(data['high'] - data['high'].shift(1), 0),
        0
    )
    data['dm_minus'] = np.where(
        (data['low'].shift(1) - data['low']) > (data['high'] - data['high'].shift(1)),
        np.maximum(data['low'].shift(1) - data['low'], 0),
        0
    )
    
    # Calculate ADX components
    period = 14
    data['tr_smooth'] = data['tr'].rolling(window=period).sum()
    data['dm_plus_smooth'] = data['dm_plus'].rolling(window=period).sum()
    data['dm_minus_smooth'] = data['dm_minus'].rolling(window=period).sum()
    
    data['di_plus'] = 100 * (data['dm_plus_smooth'] / data['tr_smooth'])
    data['di_minus'] = 100 * (data['dm_minus_smooth'] / data['tr_smooth'])
    
    data['dx'] = 100 * abs(data['di_plus'] - data['di_minus']) / (data['di_plus'] + data['di_minus'])
    data['adx'] = data['dx'].rolling(window=period).mean()
    
    # Generate signals
    data['signal'] = 0
    
    # Only trade when ADX > 25 (strong trend)
    strong_trend = data['adx'] > 25
    
    # Buy signal: +DI crosses above -DI in strong trend
    di_cross_up = (data['di_plus'] > data['di_minus']) & (data['di_plus'].shift(1) <= data['di_minus'].shift(1))
    data.loc[di_cross_up & strong_trend, 'signal'] = 1
    
    # Sell signal: -DI crosses above +DI in strong trend
    di_cross_down = (data['di_minus'] > data['di_plus']) & (data['di_minus'].shift(1) <= data['di_plus'].shift(1))
    data.loc[di_cross_down & strong_trend, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "EMA Mean Reversion": {
        "description": "Buy when price deviates significantly from EMA and reverts back",
        "type": "Mean Reversion",
        "code": """def strategy_function(data):
    \"\"\"
    EMA Mean Reversion Strategy
    
    Buy when price is oversold relative to EMA
    Sell when price is overbought relative to EMA
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate EMA and standard deviation
    data['ema_20'] = data['close'].ewm(span=20).mean()
    data['price_std'] = data['close'].rolling(window=20).std()
    
    # Calculate deviation from EMA in standard deviations
    data['deviation'] = (data['close'] - data['ema_20']) / data['price_std']
    
    # Calculate momentum filter
    data['momentum'] = data['close'].pct_change(5)
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: Price > 2 std below EMA and showing positive momentum
    oversold = (data['deviation'] < -2) & (data['momentum'] > 0)
    data.loc[oversold, 'signal'] = 1
    
    # Sell signal: Price > 2 std above EMA and showing negative momentum
    overbought = (data['deviation'] > 2) & (data['momentum'] < 0)
    data.loc[overbought, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Pivot Point Reversals": {
        "description": "Trade reversals at classic pivot points (R1/R2/R3 and S1/S2/S3)",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    Pivot Point Reversal Strategy
    
    Calculate pivot points and trade reversals at key levels
    Buy at support pivots, sell at resistance pivots
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate classic pivot points
    data['pivot'] = (data['high'] + data['low'] + data['close']) / 3
    data['r1'] = 2 * data['pivot'] - data['low']
    data['s1'] = 2 * data['pivot'] - data['high']
    data['r2'] = data['pivot'] + (data['high'] - data['low'])
    data['s2'] = data['pivot'] - (data['high'] - data['low'])
    data['r3'] = data['high'] + 2 * (data['pivot'] - data['low'])
    data['s3'] = data['low'] - 2 * (data['high'] - data['pivot'])
    
    # Calculate distance to nearest pivot level
    pivot_levels = ['s3', 's2', 's1', 'pivot', 'r1', 'r2', 'r3']
    data['nearest_pivot_dist'] = float('inf')
    data['nearest_pivot_type'] = 'none'
    
    for level in pivot_levels:
        distance = abs(data['close'] - data[level]) / data['close']
        mask = distance < data['nearest_pivot_dist']
        data.loc[mask, 'nearest_pivot_dist'] = distance[mask]
        data.loc[mask, 'nearest_pivot_type'] = level
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: Near support levels with reversal momentum
    near_support = data['nearest_pivot_type'].isin(['s1', 's2', 's3']) & (data['nearest_pivot_dist'] < 0.01)
    reversal_up = (data['close'] > data['open']) & (data['close'] > data['close'].shift(1))
    data.loc[near_support & reversal_up, 'signal'] = 1
    
    # Sell signal: Near resistance levels with reversal momentum  
    near_resistance = data['nearest_pivot_type'].isin(['r1', 'r2', 'r3']) & (data['nearest_pivot_dist'] < 0.01)
    reversal_down = (data['close'] < data['open']) & (data['close'] < data['close'].shift(1))
    data.loc[near_resistance & reversal_down, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Gap Trading": {
        "description": "Trade gap continuations and reversals based on gap size and volume",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    Gap Trading Strategy
    
    Trade gaps up/down with continuation or reversal logic
    Based on gap size and volume confirmation
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate gaps
    data['gap'] = (data['open'] - data['close'].shift(1)) / data['close'].shift(1)
    data['gap_size'] = abs(data['gap'])
    
    # Calculate average volume for comparison
    data['avg_volume'] = data['volume'].rolling(window=20).mean()
    data['volume_ratio'] = data['volume'] / data['avg_volume']
    
    # Classify gap significance
    data['significant_gap'] = data['gap_size'] > 0.02  # 2% gap
    data['high_volume'] = data['volume_ratio'] > 1.5
    
    # Generate signals
    data['signal'] = 0
    
    # Gap up continuation: Buy if gap up > 2% with high volume
    gap_up_continue = (data['gap'] > 0.02) & data['high_volume'] & (data['close'] > data['open'])
    data.loc[gap_up_continue, 'signal'] = 1
    
    # Gap down continuation: Sell if gap down > 2% with high volume
    gap_down_continue = (data['gap'] < -0.02) & data['high_volume'] & (data['close'] < data['open'])
    data.loc[gap_down_continue, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "VWAP Strategy": {
        "description": "Trade around Volume Weighted Average Price institutional levels",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    VWAP (Volume Weighted Average Price) Strategy
    
    Buy when price is below VWAP and showing strength
    Sell when price is above VWAP and showing weakness
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate VWAP
    data['vwap'] = (data['close'] * data['volume']).cumsum() / data['volume'].cumsum()
    
    # Calculate rolling VWAP for shorter periods
    window = 20
    data['rolling_vwap'] = (
        (data['close'] * data['volume']).rolling(window=window).sum() /
        data['volume'].rolling(window=window).sum()
    )
    
    # Calculate distance from VWAP
    data['distance_from_vwap'] = (data['close'] - data['rolling_vwap']) / data['rolling_vwap']
    
    # Volume strength indicator
    data['avg_volume'] = data['volume'].rolling(window=20).mean()
    data['volume_strength'] = data['volume'] / data['avg_volume']
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: Price below VWAP with volume strength and upward momentum
    below_vwap = data['distance_from_vwap'] < -0.01  # 1% below VWAP
    volume_confirm = data['volume_strength'] > 1.2
    price_strength = data['close'] > data['close'].shift(1)
    data.loc[below_vwap & volume_confirm & price_strength, 'signal'] = 1
    
    # Sell signal: Price above VWAP with volume and downward momentum
    above_vwap = data['distance_from_vwap'] > 0.01  # 1% above VWAP
    price_weakness = data['close'] < data['close'].shift(1)
    data.loc[above_vwap & volume_confirm & price_weakness, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Breakout Retest Confirmation": {
        "description": "Wait for breakout retest before entry to confirm strength",
        "type": "Breakout",
        "code": """def strategy_function(data):
    \"\"\"
    Breakout + Retest Confirmation Strategy
    
    Buy only after breakout above resistance is retested successfully
    Sell only after breakdown below support is retested
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate support and resistance levels
    lookback = 20
    data['resistance'] = data['high'].rolling(window=lookback).max()
    data['support'] = data['low'].rolling(window=lookback).min()
    
    # Identify breakouts
    data['breakout_up'] = (data['close'] > data['resistance'].shift(1)) & (data['close'].shift(1) <= data['resistance'].shift(2))
    data['breakdown'] = (data['close'] < data['support'].shift(1)) & (data['close'].shift(1) >= data['support'].shift(2))
    
    # Track breakout state
    data['days_since_breakout'] = 0
    data['days_since_breakdown'] = 0
    
    breakout_days = 0
    breakdown_days = 0
    
    for i in range(1, len(data)):
        if data.iloc[i]['breakout_up']:
            breakout_days = 1
        elif breakout_days > 0 and breakout_days < 10:
            breakout_days += 1
        else:
            breakout_days = 0
            
        if data.iloc[i]['breakdown']:
            breakdown_days = 1
        elif breakdown_days > 0 and breakdown_days < 10:
            breakdown_days += 1
        else:
            breakdown_days = 0
            
        data.iloc[i, data.columns.get_loc('days_since_breakout')] = breakout_days
        data.iloc[i, data.columns.get_loc('days_since_breakdown')] = breakdown_days
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: After breakout, price retests resistance (now support) and holds
    in_retest_period = (data['days_since_breakout'] > 1) & (data['days_since_breakout'] <= 10)
    successful_retest = (data['low'] <= data['resistance'].shift(data['days_since_breakout'])) & (data['close'] > data['resistance'].shift(data['days_since_breakout']))
    data.loc[in_retest_period & successful_retest, 'signal'] = 1
    
    return data[['signal']]
"""
    },
    
    "Divergence Trading": {
        "description": "Trade RSI/MACD divergences vs price trend for reversal signals",
        "type": "Technical",
        "code": """def strategy_function(data):
    \"\"\"
    Divergence Trading Strategy (RSI/MACD vs Price)
    
    Look for bullish/bearish divergences between price and oscillators
    Buy on bullish divergence, sell on bearish divergence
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
    
    # Calculate MACD
    ema_12 = data['close'].ewm(span=12).mean()
    ema_26 = data['close'].ewm(span=26).mean()
    data['macd'] = ema_12 - ema_26
    
    # Find local peaks and troughs
    window = 10
    data['price_peak'] = data['close'] == data['close'].rolling(window=window, center=True).max()
    data['price_trough'] = data['close'] == data['close'].rolling(window=window, center=True).min()
    data['rsi_peak'] = data['rsi'] == data['rsi'].rolling(window=window, center=True).max()
    data['rsi_trough'] = data['rsi'] == data['rsi'].rolling(window=window, center=True).min()
    
    # Generate signals
    data['signal'] = 0
    
    # Bullish divergence: Price makes lower low, RSI makes higher low
    price_lower_low = data['price_trough'] & (data['close'] < data['close'].shift(20))
    rsi_higher_low = data['rsi_trough'] & (data['rsi'] > data['rsi'].shift(20))
    bullish_divergence = price_lower_low & rsi_higher_low.shift(-10).fillna(False)
    
    # Bearish divergence: Price makes higher high, RSI makes lower high  
    price_higher_high = data['price_peak'] & (data['close'] > data['close'].shift(20))
    rsi_lower_high = data['rsi_peak'] & (data['rsi'] < data['rsi'].shift(20))
    bearish_divergence = price_higher_high & rsi_lower_high.shift(-10).fillna(False)
    
    data.loc[bullish_divergence, 'signal'] = 1
    data.loc[bearish_divergence, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    # Momentum / Trend-Following Strategies
    
    "Supertrend Indicator Strategy": {
        "description": "Advanced trend-following using Supertrend indicator with ATR bands",
        "type": "Momentum",
        "code": """def strategy_function(data):
    \"\"\"
    Supertrend Indicator Strategy
    
    Uses Average True Range (ATR) to create dynamic support/resistance levels
    Buy when price is above Supertrend line, sell when below
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate True Range and ATR
    data['prev_close'] = data['close'].shift(1)
    data['tr1'] = data['high'] - data['low']
    data['tr2'] = abs(data['high'] - data['prev_close'])
    data['tr3'] = abs(data['low'] - data['prev_close'])
    data['tr'] = data[['tr1', 'tr2', 'tr3']].max(axis=1)
    data['atr'] = data['tr'].rolling(window=10).mean()
    
    # Calculate Supertrend
    factor = 3.0
    data['hl2'] = (data['high'] + data['low']) / 2
    data['upper_band'] = data['hl2'] + (factor * data['atr'])
    data['lower_band'] = data['hl2'] - (factor * data['atr'])
    
    # Calculate final Supertrend
    data['supertrend'] = 0.0
    data['trend_direction'] = 1
    
    for i in range(1, len(data)):
        if data['close'].iloc[i] <= data['upper_band'].iloc[i-1]:
            data.loc[data.index[i], 'supertrend'] = data['upper_band'].iloc[i]
            data.loc[data.index[i], 'trend_direction'] = -1
        elif data['close'].iloc[i] >= data['lower_band'].iloc[i-1]:
            data.loc[data.index[i], 'supertrend'] = data['lower_band'].iloc[i]
            data.loc[data.index[i], 'trend_direction'] = 1
        else:
            data.loc[data.index[i], 'supertrend'] = data['supertrend'].iloc[i-1]
            data.loc[data.index[i], 'trend_direction'] = data['trend_direction'].iloc[i-1]
    
    # Generate signals
    data['signal'] = 0
    trend_change = data['trend_direction'].diff()
    data.loc[trend_change == 2, 'signal'] = 1  # Trend changed to bullish
    data.loc[trend_change == -2, 'signal'] = -1  # Trend changed to bearish
    
    return data[['signal']]
"""
    },
    
    "Hull Moving Average Slope Strategy": {
        "description": "Uses Hull Moving Average slope changes for trend detection",
        "type": "Momentum", 
        "code": """def strategy_function(data):
    \"\"\"
    Hull Moving Average Slope Strategy
    
    Uses Hull MA slope to identify trend changes
    Buy when HMA slope turns positive, sell when negative
    \"\"\"
    import pandas as pd
    import numpy as np
    
    def hull_ma(series, period):
        wma1 = series.rolling(window=period//2).apply(lambda x: np.sum(x * np.arange(1, len(x)+1)) / np.sum(np.arange(1, len(x)+1)))
        wma2 = series.rolling(window=period).apply(lambda x: np.sum(x * np.arange(1, len(x)+1)) / np.sum(np.arange(1, len(x)+1)))
        hull_raw = 2 * wma1 - wma2
        hull_period = int(np.sqrt(period))
        hull = hull_raw.rolling(window=hull_period).apply(lambda x: np.sum(x * np.arange(1, len(x)+1)) / np.sum(np.arange(1, len(x)+1)))
        return hull
    
    data['hma'] = hull_ma(data['close'], 21)
    data['hma_slope'] = data['hma'].diff()
    data['hma_slope_smooth'] = data['hma_slope'].rolling(window=3).mean()
    
    # Generate signals
    data['signal'] = 0
    slope_positive = (data['hma_slope_smooth'] > 0) & (data['hma_slope_smooth'].shift(1) <= 0)
    slope_negative = (data['hma_slope_smooth'] < 0) & (data['hma_slope_smooth'].shift(1) >= 0)
    
    data.loc[slope_positive, 'signal'] = 1
    data.loc[slope_negative, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Keltner Channel Breakouts": {
        "description": "Trades breakouts above/below Keltner Channel bands",
        "type": "Momentum",
        "code": """def strategy_function(data):
    \"\"\"
    Keltner Channel Breakouts Strategy
    
    Buy on breakouts above upper Keltner band
    Sell on breakdowns below lower Keltner band
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate EMA and ATR
    period = 20
    data['ema'] = data['close'].ewm(span=period).mean()
    
    data['prev_close'] = data['close'].shift(1)
    data['tr1'] = data['high'] - data['low']
    data['tr2'] = abs(data['high'] - data['prev_close'])
    data['tr3'] = abs(data['low'] - data['prev_close'])
    data['tr'] = data[['tr1', 'tr2', 'tr3']].max(axis=1)
    data['atr'] = data['tr'].rolling(window=period).mean()
    
    # Calculate Keltner Channels
    multiplier = 2.0
    data['upper_channel'] = data['ema'] + (multiplier * data['atr'])
    data['lower_channel'] = data['ema'] - (multiplier * data['atr'])
    
    # Generate signals
    data['signal'] = 0
    
    # Breakout signals
    upper_breakout = (data['close'] > data['upper_channel']) & (data['close'].shift(1) <= data['upper_channel'].shift(1))
    lower_breakdown = (data['close'] < data['lower_channel']) & (data['close'].shift(1) >= data['lower_channel'].shift(1))
    
    data.loc[upper_breakout, 'signal'] = 1
    data.loc[lower_breakdown, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Turtle Trading System": {
        "description": "Classic Turtle Trading system with Donchian breakouts and position sizing",
        "type": "Momentum",
        "code": """def strategy_function(data):
    \"\"\"
    Turtle Trading System
    
    Entry: 20-period Donchian Channel breakout
    Exit: 10-period Donchian Channel breakout in opposite direction
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate Donchian Channels
    entry_period = 20
    exit_period = 10
    
    data['high_20'] = data['high'].rolling(window=entry_period).max()
    data['low_20'] = data['low'].rolling(window=entry_period).min()
    data['high_10'] = data['high'].rolling(window=exit_period).max()
    data['low_10'] = data['low'].rolling(window=exit_period).min()
    
    # Calculate ATR for risk management
    data['prev_close'] = data['close'].shift(1)
    data['tr1'] = data['high'] - data['low']
    data['tr2'] = abs(data['high'] - data['prev_close'])
    data['tr3'] = abs(data['low'] - data['prev_close'])
    data['tr'] = data[['tr1', 'tr2', 'tr3']].max(axis=1)
    data['atr'] = data['tr'].rolling(window=20).mean()
    
    # Generate signals
    data['signal'] = 0
    data['position'] = 0
    
    for i in range(1, len(data)):
        prev_pos = data['position'].iloc[i-1]
        
        # Entry signals
        if prev_pos == 0:  # No position
            if data['close'].iloc[i] > data['high_20'].iloc[i-1]:
                data.loc[data.index[i], 'signal'] = 1
                data.loc[data.index[i], 'position'] = 1
            elif data['close'].iloc[i] < data['low_20'].iloc[i-1]:
                data.loc[data.index[i], 'signal'] = -1
                data.loc[data.index[i], 'position'] = -1
        
        # Exit signals
        elif prev_pos == 1:  # Long position
            if data['close'].iloc[i] < data['low_10'].iloc[i-1]:
                data.loc[data.index[i], 'signal'] = -1
                data.loc[data.index[i], 'position'] = 0
            else:
                data.loc[data.index[i], 'position'] = 1
                
        elif prev_pos == -1:  # Short position
            if data['close'].iloc[i] > data['high_10'].iloc[i-1]:
                data.loc[data.index[i], 'signal'] = 1
                data.loc[data.index[i], 'position'] = 0
            else:
                data.loc[data.index[i], 'position'] = -1
    
    return data[['signal']]
"""
    },
    
    # Mean Reversion Strategies
    
    "Z-Score Bollinger Band Reversal": {
        "description": "Uses Z-score with Bollinger Bands for mean reversion entries",
        "type": "Mean Reversion",
        "code": """def strategy_function(data):
    \"\"\"
    Z-Score Bollinger Band Reversal Strategy
    
    Combines Z-score analysis with Bollinger Bands for precise reversal entries
    \"\"\"
    import pandas as pd
    import numpy as np
    
    period = 20
    std_mult = 2.0
    
    # Calculate Bollinger Bands
    data['sma'] = data['close'].rolling(window=period).mean()
    data['std'] = data['close'].rolling(window=period).std()
    data['upper_bb'] = data['sma'] + (std_mult * data['std'])
    data['lower_bb'] = data['sma'] - (std_mult * data['std'])
    
    # Calculate Z-score
    data['z_score'] = (data['close'] - data['sma']) / data['std']
    
    # Calculate price momentum
    data['roc'] = data['close'].pct_change(5) * 100
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: Z-score < -2 and price bouncing from lower BB
    oversold = data['z_score'] < -2
    touching_lower = data['close'] <= data['lower_bb']
    bouncing = data['close'] > data['close'].shift(1)
    
    data.loc[oversold & touching_lower & bouncing, 'signal'] = 1
    
    # Sell signal: Z-score > 2 and price rejecting from upper BB
    overbought = data['z_score'] > 2
    touching_upper = data['close'] >= data['upper_bb']
    rejecting = data['close'] < data['close'].shift(1)
    
    data.loc[overbought & touching_upper & rejecting, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "CCI Mean Reversion": {
        "description": "Commodity Channel Index mean reversion strategy",
        "type": "Mean Reversion",
        "code": """def strategy_function(data):
    \"\"\"
    CCI (Commodity Channel Index) Mean Reversion Strategy
    
    Buy when CCI < -100 (oversold), sell when CCI > 100 (overbought)
    \"\"\"
    import pandas as pd
    import numpy as np
    
    def calculate_cci(data, period=20):
        tp = (data['high'] + data['low'] + data['close']) / 3
        sma_tp = tp.rolling(window=period).mean()
        mad = tp.rolling(window=period).apply(lambda x: np.mean(np.abs(x - np.mean(x))))
        cci = (tp - sma_tp) / (0.015 * mad)
        return cci
    
    data['cci'] = calculate_cci(data)
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: CCI crosses above -100 from below
    oversold_recovery = (data['cci'] > -100) & (data['cci'].shift(1) <= -100)
    data.loc[oversold_recovery, 'signal'] = 1
    
    # Sell signal: CCI crosses below 100 from above
    overbought_decline = (data['cci'] < 100) & (data['cci'].shift(1) >= 100)
    data.loc[overbought_decline, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Williams %R Reversal Strategy": {
        "description": "Uses Williams %R oscillator for reversal trading",
        "type": "Mean Reversion",
        "code": """def strategy_function(data):
    \"\"\"
    Williams %R Reversal Strategy
    
    Buy when Williams %R rises from oversold (-80), sell when falls from overbought (-20)
    \"\"\"
    import pandas as pd
    import numpy as np
    
    def williams_r(data, period=14):
        highest_high = data['high'].rolling(window=period).max()
        lowest_low = data['low'].rolling(window=period).min()
        wr = ((highest_high - data['close']) / (highest_high - lowest_low)) * -100
        return wr
    
    data['williams_r'] = williams_r(data)
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: Williams %R crosses above -80 (leaving oversold)
    leaving_oversold = (data['williams_r'] > -80) & (data['williams_r'].shift(1) <= -80)
    data.loc[leaving_oversold, 'signal'] = 1
    
    # Sell signal: Williams %R crosses below -20 (leaving overbought)
    leaving_overbought = (data['williams_r'] < -20) & (data['williams_r'].shift(1) >= -20)
    data.loc[leaving_overbought, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Stochastic Slow": {
        "description": "Stochastic Slow oscillator strategy for momentum and reversal signals",
        "type": "Momentum",
        "code": """def strategy_function(data):
    \"\"\"
    Stochastic Slow Strategy
    
    Uses %K and %D lines of Stochastic Slow oscillator
    Buy when %K crosses above %D in oversold territory
    Sell when %K crosses below %D in overbought territory
    \"\"\"
    import pandas as pd
    import numpy as np
    
    def stochastic_slow(data, k_period=14, d_period=3):
        # Calculate %K (Fast Stochastic)
        lowest_low = data['low'].rolling(window=k_period).min()
        highest_high = data['high'].rolling(window=k_period).max()
        k_fast = 100 * (data['close'] - lowest_low) / (highest_high - lowest_low)
        
        # Slow Stochastic %K is the moving average of Fast %K
        k_slow = k_fast.rolling(window=d_period).mean()
        
        # Slow Stochastic %D is the moving average of Slow %K
        d_slow = k_slow.rolling(window=d_period).mean()
        
        return k_slow, d_slow
    
    data['stoch_k'], data['stoch_d'] = stochastic_slow(data)
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: %K crosses above %D in oversold territory (< 20)
    k_cross_above_d = (data['stoch_k'] > data['stoch_d']) & (data['stoch_k'].shift(1) <= data['stoch_d'].shift(1))
    oversold_territory = data['stoch_k'] < 20
    bullish_cross = k_cross_above_d & oversold_territory
    
    data.loc[bullish_cross, 'signal'] = 1
    
    # Sell signal: %K crosses below %D in overbought territory (> 80)
    k_cross_below_d = (data['stoch_k'] < data['stoch_d']) & (data['stoch_k'].shift(1) >= data['stoch_d'].shift(1))
    overbought_territory = data['stoch_k'] > 80
    bearish_cross = k_cross_below_d & overbought_territory
    
    data.loc[bearish_cross, 'signal'] = -1
    
    # Alternative signals: Exit when leaving extreme zones
    exit_oversold = (data['stoch_k'] > 20) & (data['stoch_k'].shift(1) <= 20) & (data['stoch_k'] > data['stoch_d'])
    exit_overbought = (data['stoch_k'] < 80) & (data['stoch_k'].shift(1) >= 80) & (data['stoch_k'] < data['stoch_d'])
    
    # Uncomment these for more sensitive exits:
    # data.loc[exit_overbought, 'signal'] = -1
    # data.loc[exit_oversold, 'signal'] = 1
    
    return data[['signal']]
"""
    },
    
    # Volatility-Based Strategies
    
    "ATR Breakout": {
        "description": "Trades breakouts based on Average True Range expansion",
        "type": "Volatility",
        "code": """def strategy_function(data):
    \"\"\"
    ATR (Average True Range) Breakout Strategy
    
    Trades breakouts when price moves beyond ATR-based bands
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate ATR
    data['prev_close'] = data['close'].shift(1)
    data['tr1'] = data['high'] - data['low']
    data['tr2'] = abs(data['high'] - data['prev_close'])
    data['tr3'] = abs(data['low'] - data['prev_close'])
    data['tr'] = data[['tr1', 'tr2', 'tr3']].max(axis=1)
    data['atr'] = data['tr'].rolling(window=14).mean()
    
    # Calculate breakout levels
    data['sma_20'] = data['close'].rolling(window=20).mean()
    multiplier = 1.5
    data['upper_breakout'] = data['sma_20'] + (multiplier * data['atr'])
    data['lower_breakout'] = data['sma_20'] - (multiplier * data['atr'])
    
    # Volatility filter
    data['atr_ratio'] = data['atr'] / data['atr'].rolling(window=50).mean()
    high_volatility = data['atr_ratio'] > 1.2
    
    # Generate signals
    data['signal'] = 0
    
    # Breakout signals with volatility confirmation
    upper_break = (data['close'] > data['upper_breakout']) & high_volatility
    lower_break = (data['close'] < data['lower_breakout']) & high_volatility
    
    data.loc[upper_break, 'signal'] = 1
    data.loc[lower_break, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Volatility Contraction Pattern": {
        "description": "Identifies and trades volatility contraction patterns (VCP)",
        "type": "Volatility",
        "code": """def strategy_function(data):
    \"\"\"
    Volatility Contraction Pattern (VCP) Strategy
    
    Identifies periods of decreasing volatility before expansion breakouts
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate ATR and volatility metrics
    data['prev_close'] = data['close'].shift(1)
    data['tr1'] = data['high'] - data['low']
    data['tr2'] = abs(data['high'] - data['prev_close'])
    data['tr3'] = abs(data['low'] - data['prev_close'])
    data['tr'] = data[['tr1', 'tr2', 'tr3']].max(axis=1)
    data['atr'] = data['tr'].rolling(window=14).mean()
    
    # Calculate volatility contraction
    data['atr_ma'] = data['atr'].rolling(window=50).mean()
    data['vol_ratio'] = data['atr'] / data['atr_ma']
    
    # Identify contraction periods
    data['vol_contracting'] = data['vol_ratio'] < 0.7
    data['contraction_length'] = 0
    
    # Count consecutive contraction days
    for i in range(1, len(data)):
        if data['vol_contracting'].iloc[i]:
            data.loc[data.index[i], 'contraction_length'] = data['contraction_length'].iloc[i-1] + 1
        else:
            data.loc[data.index[i], 'contraction_length'] = 0
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: End of contraction period with breakout
    contraction_end = (data['contraction_length'] >= 10) & (~data['vol_contracting'])
    price_breakout = data['close'] > data['close'].rolling(window=20).max().shift(1)
    
    data.loc[contraction_end & price_breakout, 'signal'] = 1
    
    return data[['signal']]
"""
    },
    
    # Candlestick Pattern Strategies
    
    "Three White Soldiers": {
        "description": "Identifies Three White Soldiers bullish reversal pattern",
        "type": "Candlestick",
        "code": """def strategy_function(data):
    \"\"\"
    Three White Soldiers / Three Black Crows Strategy
    
    Identifies powerful reversal candlestick patterns
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate candle properties
    data['body_size'] = abs(data['close'] - data['open'])
    data['upper_shadow'] = data['high'] - np.maximum(data['open'], data['close'])
    data['lower_shadow'] = np.minimum(data['open'], data['close']) - data['low']
    data['is_bullish'] = data['close'] > data['open']
    data['is_bearish'] = data['close'] < data['open']
    
    # Calculate average body size for reference
    data['avg_body'] = data['body_size'].rolling(window=20).mean()
    data['large_body'] = data['body_size'] > data['avg_body'] * 1.5
    
    # Generate signals
    data['signal'] = 0
    
    # Three White Soldiers pattern
    for i in range(2, len(data)):
        # Check for three consecutive bullish candles
        bullish_1 = data['is_bullish'].iloc[i-2] and data['large_body'].iloc[i-2]
        bullish_2 = data['is_bullish'].iloc[i-1] and data['large_body'].iloc[i-1]
        bullish_3 = data['is_bullish'].iloc[i] and data['large_body'].iloc[i]
        
        # Each candle should close higher than the previous
        ascending = (data['close'].iloc[i-1] > data['close'].iloc[i-2] and 
                    data['close'].iloc[i] > data['close'].iloc[i-1])
        
        # Small shadows (strong momentum)
        small_shadows_1 = (data['upper_shadow'].iloc[i-2] < data['body_size'].iloc[i-2] * 0.3 and
                          data['lower_shadow'].iloc[i-2] < data['body_size'].iloc[i-2] * 0.3)
        small_shadows_2 = (data['upper_shadow'].iloc[i-1] < data['body_size'].iloc[i-1] * 0.3 and
                          data['lower_shadow'].iloc[i-1] < data['body_size'].iloc[i-1] * 0.3)
        small_shadows_3 = (data['upper_shadow'].iloc[i] < data['body_size'].iloc[i] * 0.3 and
                          data['lower_shadow'].iloc[i] < data['body_size'].iloc[i] * 0.3)
        
        if (bullish_1 and bullish_2 and bullish_3 and ascending and 
            small_shadows_1 and small_shadows_2 and small_shadows_3):
            data.loc[data.index[i], 'signal'] = 1
        
        # Three Black Crows pattern
        bearish_1 = data['is_bearish'].iloc[i-2] and data['large_body'].iloc[i-2]
        bearish_2 = data['is_bearish'].iloc[i-1] and data['large_body'].iloc[i-1]
        bearish_3 = data['is_bearish'].iloc[i] and data['large_body'].iloc[i]
        
        # Each candle should close lower than the previous
        descending = (data['close'].iloc[i-1] < data['close'].iloc[i-2] and 
                     data['close'].iloc[i] < data['close'].iloc[i-1])
        
        if (bearish_1 and bearish_2 and bearish_3 and descending and 
            small_shadows_1 and small_shadows_2 and small_shadows_3):
            data.loc[data.index[i], 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Harami Cross Reversal": {
        "description": "Identifies Harami Cross candlestick reversal patterns",
        "type": "Candlestick",
        "code": """def strategy_function(data):
    \"\"\"
    Harami Cross Reversal Strategy
    
    Identifies Harami Cross patterns indicating potential reversals
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate candle properties
    data['body_size'] = abs(data['close'] - data['open'])
    data['is_doji'] = data['body_size'] < (data['high'] - data['low']) * 0.1
    data['is_bullish'] = data['close'] > data['open']
    data['is_bearish'] = data['close'] < data['open']
    
    # Generate signals
    data['signal'] = 0
    
    for i in range(1, len(data)):
        prev_candle = i - 1
        curr_candle = i
        
        # Bullish Harami Cross
        prev_bearish_large = (data['is_bearish'].iloc[prev_candle] and 
                             data['body_size'].iloc[prev_candle] > data['body_size'].rolling(20).mean().iloc[prev_candle])
        curr_doji_inside = (data['is_doji'].iloc[curr_candle] and
                           data['high'].iloc[curr_candle] < data['high'].iloc[prev_candle] and
                           data['low'].iloc[curr_candle] > data['low'].iloc[prev_candle])
        
        if prev_bearish_large and curr_doji_inside:
            data.loc[data.index[curr_candle], 'signal'] = 1
        
        # Bearish Harami Cross
        prev_bullish_large = (data['is_bullish'].iloc[prev_candle] and 
                             data['body_size'].iloc[prev_candle] > data['body_size'].rolling(20).mean().iloc[prev_candle])
        
        if prev_bullish_large and curr_doji_inside:
            data.loc[data.index[curr_candle], 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    # Volume & Market Microstructure Strategies
    
    "On-Balance Volume Strategy": {
        "description": "Uses On-Balance Volume (OBV) for trend confirmation",
        "type": "Volume",
        "code": """def strategy_function(data):
    \"\"\"
    On-Balance Volume (OBV) Confirmation Strategy
    
    Uses OBV divergence and trend confirmation for signals
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate On-Balance Volume
    data['obv'] = 0.0
    data.loc[data['close'] > data['close'].shift(1), 'obv'] = data['volume']
    data.loc[data['close'] < data['close'].shift(1), 'obv'] = -data['volume']
    data['obv'] = data['obv'].cumsum()
    
    # Calculate OBV moving averages
    data['obv_sma_10'] = data['obv'].rolling(window=10).mean()
    data['obv_sma_30'] = data['obv'].rolling(window=30).mean()
    
    # Price moving averages
    data['price_sma_10'] = data['close'].rolling(window=10).mean()
    data['price_sma_30'] = data['close'].rolling(window=30).mean()
    
    # Generate signals
    data['signal'] = 0
    
    # Bullish signal: Price above MA and OBV confirms
    price_bullish = data['price_sma_10'] > data['price_sma_30']
    obv_bullish = data['obv_sma_10'] > data['obv_sma_30']
    obv_cross_up = (data['obv_sma_10'] > data['obv_sma_30']) & (data['obv_sma_10'].shift(1) <= data['obv_sma_30'].shift(1))
    
    data.loc[price_bullish & obv_cross_up, 'signal'] = 1
    
    # Bearish signal: Price below MA and OBV confirms
    price_bearish = data['price_sma_10'] < data['price_sma_30']
    obv_cross_down = (data['obv_sma_10'] < data['obv_sma_30']) & (data['obv_sma_10'].shift(1) >= data['obv_sma_30'].shift(1))
    
    data.loc[price_bearish & obv_cross_down, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Chaikin Money Flow Strategy": {
        "description": "Uses Chaikin Money Flow for volume-price analysis",
        "type": "Volume",
        "code": """def strategy_function(data):
    \"\"\"
    Chaikin Money Flow Strategy
    
    Uses CMF to identify accumulation and distribution phases
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate Money Flow Multiplier
    data['mf_multiplier'] = ((data['close'] - data['low']) - (data['high'] - data['close'])) / (data['high'] - data['low'])
    data['mf_multiplier'].fillna(0, inplace=True)
    
    # Calculate Money Flow Volume
    data['mf_volume'] = data['mf_multiplier'] * data['volume']
    
    # Calculate Chaikin Money Flow (20-period)
    period = 20
    data['cmf'] = data['mf_volume'].rolling(window=period).sum() / data['volume'].rolling(window=period).sum()
    
    # Generate signals
    data['signal'] = 0
    
    # Buy signal: CMF crosses above 0 (accumulation)
    cmf_bullish = (data['cmf'] > 0) & (data['cmf'].shift(1) <= 0)
    strong_accumulation = data['cmf'] > 0.1
    
    data.loc[cmf_bullish & strong_accumulation, 'signal'] = 1
    
    # Sell signal: CMF crosses below 0 (distribution)
    cmf_bearish = (data['cmf'] < 0) & (data['cmf'].shift(1) >= 0)
    strong_distribution = data['cmf'] < -0.1
    
    data.loc[cmf_bearish & strong_distribution, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    # Advanced / Hybrid Strategies
    
    "Wyckoff Accumulation Strategy": {
        "description": "Identifies Wyckoff accumulation phases for long entries",
        "type": "Advanced",
        "code": """def strategy_function(data):
    \"\"\"
    Wyckoff Accumulation Strategy
    
    Identifies accumulation phases based on Wyckoff methodology
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate volume and price metrics
    data['volume_ma'] = data['volume'].rolling(window=20).mean()
    data['high_volume'] = data['volume'] > data['volume_ma'] * 1.5
    data['price_range'] = data['high'] - data['low']
    data['avg_range'] = data['price_range'].rolling(window=20).mean()
    
    # Identify potential accumulation zones
    data['narrow_range'] = data['price_range'] < data['avg_range'] * 0.7
    data['support_level'] = data['low'].rolling(window=50, center=True).min()
    data['near_support'] = abs(data['close'] - data['support_level']) < data['avg_range']
    
    # Volume analysis
    data['volume_dry_up'] = data['volume'] < data['volume_ma'] * 0.8
    data['volume_climax'] = data['volume'] > data['volume_ma'] * 2.0
    
    # Generate signals
    data['signal'] = 0
    
    # Look for sign of strength (SOS) after accumulation
    for i in range(50, len(data)):
        # Check for accumulation phase in past 30 days
        recent_data = data.iloc[i-30:i]
        accumulation_signs = (
            recent_data['narrow_range'].sum() > 15 and  # Many narrow range days
            recent_data['volume_dry_up'].sum() > 10 and  # Volume drying up
            recent_data['near_support'].sum() > 20  # Price holding near support
        )
        
        # Sign of strength: breakout with volume
        current_breakout = (data['close'].iloc[i] > data['close'].iloc[i-30:i].max() and
                           data['volume'].iloc[i] > data['volume_ma'].iloc[i] * 1.3)
        
        if accumulation_signs and current_breakout:
            data.loc[data.index[i], 'signal'] = 1
    
    return data[['signal']]
"""
    },
    
    "Ichimoku Multi-Signal Strategy": {
        "description": "Comprehensive Ichimoku strategy using cloud, TK cross, and Chikou span",
        "type": "Advanced",
        "code": """def strategy_function(data):
    \"\"\"
    Ichimoku Kinko Hyo Multi-Signal Strategy
    
    Uses all Ichimoku components for comprehensive trend analysis
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate Ichimoku components
    high_9 = data['high'].rolling(window=9).max()
    low_9 = data['low'].rolling(window=9).min()
    data['tenkan_sen'] = (high_9 + low_9) / 2
    
    high_26 = data['high'].rolling(window=26).max()
    low_26 = data['low'].rolling(window=26).min()
    data['kijun_sen'] = (high_26 + low_26) / 2
    
    data['senkou_span_a'] = ((data['tenkan_sen'] + data['kijun_sen']) / 2).shift(26)
    
    high_52 = data['high'].rolling(window=52).max()
    low_52 = data['low'].rolling(window=52).min()
    data['senkou_span_b'] = ((high_52 + low_52) / 2).shift(26)
    
    data['chikou_span'] = data['close'].shift(-26)
    
    # Generate signals
    data['signal'] = 0
    
    for i in range(26, len(data) - 26):
        # Signal 1: Tenkan-Kijun cross
        tk_bullish_cross = (data['tenkan_sen'].iloc[i] > data['kijun_sen'].iloc[i] and
                           data['tenkan_sen'].iloc[i-1] <= data['kijun_sen'].iloc[i-1])
        
        # Signal 2: Price above cloud
        cloud_top = max(data['senkou_span_a'].iloc[i], data['senkou_span_b'].iloc[i])
        cloud_bottom = min(data['senkou_span_a'].iloc[i], data['senkou_span_b'].iloc[i])
        price_above_cloud = data['close'].iloc[i] > cloud_top
        
        # Signal 3: Chikou span clear of price
        chikou_clear = (data['chikou_span'].iloc[i] > data['close'].iloc[i] and
                       data['chikou_span'].iloc[i] > max(data['high'].iloc[i-26:i]))
        
        # Combined bullish signal
        if tk_bullish_cross and price_above_cloud and chikou_clear:
            data.loc[data.index[i], 'signal'] = 1
        
        # Bearish signals
        tk_bearish_cross = (data['tenkan_sen'].iloc[i] < data['kijun_sen'].iloc[i] and
                           data['tenkan_sen'].iloc[i-1] >= data['kijun_sen'].iloc[i-1])
        price_below_cloud = data['close'].iloc[i] < cloud_bottom
        chikou_blocked = (data['chikou_span'].iloc[i] < data['close'].iloc[i] and
                         data['chikou_span'].iloc[i] < min(data['low'].iloc[i-26:i]))
        
        if tk_bearish_cross and price_below_cloud and chikou_blocked:
            data.loc[data.index[i], 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    # Candlestick Pattern Strategies
    
    "Doji Reversal Pattern": {
        "description": "Identifies Doji candlestick patterns at key levels for reversal signals",
        "type": "Candlestick",
        "code": """def strategy_function(data):
    \"\"\"
    Doji Reversal Pattern Strategy
    
    Identifies Doji candlesticks (open ≈ close) at key support/resistance levels
    Generates reversal signals when Doji appears after strong moves
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate Doji conditions
    body_size = abs(data['close'] - data['open'])
    candle_range = data['high'] - data['low']
    
    # Doji: body is very small relative to the range
    doji_threshold = 0.1  # 10% of candle range
    is_doji = body_size <= (candle_range * doji_threshold)
    
    # Calculate moving averages for trend context
    data['sma_20'] = data['close'].rolling(window=20).mean()
    data['sma_50'] = data['close'].rolling(window=50).mean()
    
    # Identify strong moves (momentum)
    price_change_5 = data['close'].pct_change(5)
    strong_up_move = price_change_5 > 0.05  # 5% up in 5 periods
    strong_down_move = price_change_5 < -0.05  # 5% down in 5 periods
    
    # Generate signals
    data['signal'] = 0
    
    # Bearish Doji: Doji after strong upward move in uptrend
    bearish_doji = (is_doji & 
                   strong_up_move.shift(1) & 
                   (data['close'] > data['sma_20']))
    
    data.loc[bearish_doji, 'signal'] = -1
    
    # Bullish Doji: Doji after strong downward move in downtrend
    bullish_doji = (is_doji & 
                   strong_down_move.shift(1) & 
                   (data['close'] < data['sma_20']))
    
    data.loc[bullish_doji, 'signal'] = 1
    
    return data[['signal']]
"""
    },
    
    "Hammer and Hanging Man": {
        "description": "Identifies Hammer and Hanging Man candlestick reversal patterns",
        "type": "Candlestick",
        "code": """def strategy_function(data):
    \"\"\"
    Hammer and Hanging Man Pattern Strategy
    
    Hammer: Bullish reversal with long lower shadow at support
    Hanging Man: Bearish reversal with long lower shadow at resistance
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate candlestick components
    body_size = abs(data['close'] - data['open'])
    upper_shadow = data['high'] - np.maximum(data['open'], data['close'])
    lower_shadow = np.minimum(data['open'], data['close']) - data['low']
    candle_range = data['high'] - data['low']
    
    # Hammer/Hanging Man conditions
    # Long lower shadow (at least 2x body size)
    long_lower_shadow = lower_shadow >= (2 * body_size)
    # Small upper shadow (less than half body size)
    small_upper_shadow = upper_shadow <= (0.5 * body_size)
    # Small body relative to range
    small_body = body_size <= (0.3 * candle_range)
    
    is_hammer_hanging = long_lower_shadow & small_upper_shadow & small_body
    
    # Calculate trend context
    data['sma_20'] = data['close'].rolling(window=20).mean()
    price_change_10 = data['close'].pct_change(10)
    
    # Generate signals
    data['signal'] = 0
    
    # Hammer: Bullish reversal after downtrend
    hammer = (is_hammer_hanging & 
             (price_change_10 < -0.05) &  # Recent decline
             (data['close'] < data['sma_20']))  # Below moving average
    
    data.loc[hammer, 'signal'] = 1
    
    # Hanging Man: Bearish reversal after uptrend
    hanging_man = (is_hammer_hanging & 
                  (price_change_10 > 0.05) &  # Recent advance
                  (data['close'] > data['sma_20']))  # Above moving average
    
    data.loc[hanging_man, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Engulfing Pattern": {
        "description": "Bullish and Bearish Engulfing candlestick pattern recognition",
        "type": "Candlestick",
        "code": """def strategy_function(data):
    \"\"\"
    Engulfing Pattern Strategy
    
    Bullish Engulfing: Large white candle engulfs previous black candle
    Bearish Engulfing: Large black candle engulfs previous white candle
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Determine candle colors
    is_bullish = data['close'] > data['open']
    is_bearish = data['close'] < data['open']
    
    # Calculate body sizes
    current_body = abs(data['close'] - data['open'])
    prev_body = abs(data['close'].shift(1) - data['open'].shift(1))
    
    # Engulfing conditions
    prev_bullish = is_bullish.shift(1)
    prev_bearish = is_bearish.shift(1)
    
    # Bullish Engulfing: Current bullish candle engulfs previous bearish candle
    bullish_engulfing = (is_bullish & 
                        prev_bearish & 
                        (data['open'] < data['close'].shift(1)) & 
                        (data['close'] > data['open'].shift(1)) &
                        (current_body > prev_body * 1.1))  # At least 10% larger body
    
    # Bearish Engulfing: Current bearish candle engulfs previous bullish candle
    bearish_engulfing = (is_bearish & 
                        prev_bullish & 
                        (data['open'] > data['close'].shift(1)) & 
                        (data['close'] < data['open'].shift(1)) &
                        (current_body > prev_body * 1.1))  # At least 10% larger body
    
    # Add trend context for better signals
    data['sma_20'] = data['close'].rolling(window=20).mean()
    
    # Generate signals
    data['signal'] = 0
    
    # Bullish engulfing in downtrend or at support
    data.loc[bullish_engulfing & (data['close'] < data['sma_20']), 'signal'] = 1
    
    # Bearish engulfing in uptrend or at resistance
    data.loc[bearish_engulfing & (data['close'] > data['sma_20']), 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Morning Star Evening Star": {
        "description": "Three-candle reversal patterns - Morning Star (bullish) and Evening Star (bearish)",
        "type": "Candlestick",
        "code": """def strategy_function(data):
    \"\"\"
    Morning Star and Evening Star Pattern Strategy
    
    Morning Star: 3-candle bullish reversal (down, doji/small, up)
    Evening Star: 3-candle bearish reversal (up, doji/small, down)
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate candle properties
    body_size = abs(data['close'] - data['open'])
    is_bullish = data['close'] > data['open']
    is_bearish = data['close'] < data['open']
    
    # Calculate relative body sizes
    avg_body = body_size.rolling(window=20).mean()
    small_body = body_size < (avg_body * 0.5)  # Small body threshold
    
    # Morning Star Pattern (Bullish Reversal)
    # 1st candle: Large bearish
    # 2nd candle: Small body (star)
    # 3rd candle: Large bullish
    first_bearish = is_bearish.shift(2) & (body_size.shift(2) > avg_body.shift(2))
    second_small = small_body.shift(1)  # Doji or small candle
    third_bullish = is_bullish & (body_size > avg_body)
    
    # Gap conditions for stronger pattern
    gap_down = data['high'].shift(1) < data['low'].shift(2)  # Gap between 1st and 2nd
    gap_up = data['low'] > data['high'].shift(1)  # Gap between 2nd and 3rd
    
    morning_star = first_bearish & second_small & third_bullish
    morning_star_strong = morning_star & gap_down & gap_up
    
    # Evening Star Pattern (Bearish Reversal)
    # 1st candle: Large bullish
    # 2nd candle: Small body (star)
    # 3rd candle: Large bearish
    first_bullish = is_bullish.shift(2) & (body_size.shift(2) > avg_body.shift(2))
    third_bearish = is_bearish & (body_size > avg_body)
    
    # Gap conditions
    gap_up_evening = data['low'].shift(1) > data['high'].shift(2)
    gap_down_evening = data['high'] < data['low'].shift(1)
    
    evening_star = first_bullish & second_small & third_bearish
    evening_star_strong = evening_star & gap_up_evening & gap_down_evening
    
    # Generate signals
    data['signal'] = 0
    
    # Prioritize strong patterns with gaps
    data.loc[morning_star_strong, 'signal'] = 1
    data.loc[morning_star & ~morning_star_strong, 'signal'] = 0.5  # Weaker signal
    
    data.loc[evening_star_strong, 'signal'] = -1
    data.loc[evening_star & ~evening_star_strong, 'signal'] = -0.5  # Weaker signal
    
    # Convert weak signals to binary for backtesting
    data.loc[data['signal'] == 0.5, 'signal'] = 1
    data.loc[data['signal'] == -0.5, 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Head and Shoulders": {
        "description": "Classic Head and Shoulders reversal pattern recognition",
        "type": "Chart Pattern",
        "code": """def strategy_function(data):
    \"\"\"
    Head and Shoulders Pattern Strategy
    
    Identifies Head and Shoulders reversal patterns using pivot highs/lows
    Generates signals on neckline breaks
    \"\"\"
    import pandas as pd
    import numpy as np
    
    def find_pivots(data, window=5):
        \"\"\"Find pivot highs and lows\"\"\"
        pivot_highs = data['high'].rolling(window=2*window+1, center=True).max() == data['high']
        pivot_lows = data['low'].rolling(window=2*window+1, center=True).min() == data['low']
        return pivot_highs, pivot_lows
    
    # Find pivot points
    pivot_highs, pivot_lows = find_pivots(data, window=3)
    
    # Calculate moving averages for trend context
    data['sma_50'] = data['close'].rolling(window=50).mean()
    
    # Simplified Head and Shoulders detection
    # Look for three consecutive pivot highs where middle is highest
    high_prices = data['high'].where(pivot_highs)
    
    # Rolling window to find potential H&S patterns
    window_size = 15
    signals = pd.Series(0, index=data.index)
    
    for i in range(window_size, len(data) - window_size):
        # Get pivot highs in the window
        window_highs = high_prices.iloc[i-window_size:i+window_size]
        valid_highs = window_highs.dropna()
        
        if len(valid_highs) >= 3:
            # Sort by index to get chronological order
            highs_sorted = valid_highs.sort_index()
            
            # Check if we have a potential H&S pattern
            if len(highs_sorted) >= 3:
                left_shoulder = highs_sorted.iloc[0]
                head = highs_sorted.iloc[1]
                right_shoulder = highs_sorted.iloc[2]
                
                # Head and Shoulders conditions
                # Head higher than both shoulders
                # Shoulders roughly equal (within 2%)
                if (head > left_shoulder * 1.02 and 
                    head > right_shoulder * 1.02 and
                    abs(left_shoulder - right_shoulder) / max(left_shoulder, right_shoulder) < 0.02):
                    
                    # Bearish H&S - signal to sell
                    if data['close'].iloc[i] < data['sma_50'].iloc[i]:
                        signals.iloc[i] = -1
    
    # Inverted Head and Shoulders (bullish)
    low_prices = data['low'].where(pivot_lows)
    
    for i in range(window_size, len(data) - window_size):
        # Get pivot lows in the window
        window_lows = low_prices.iloc[i-window_size:i+window_size]
        valid_lows = window_lows.dropna()
        
        if len(valid_lows) >= 3:
            lows_sorted = valid_lows.sort_index()
            
            if len(lows_sorted) >= 3:
                left_shoulder = lows_sorted.iloc[0]
                head = lows_sorted.iloc[1]
                right_shoulder = lows_sorted.iloc[2]
                
                # Inverted H&S conditions
                if (head < left_shoulder * 0.98 and 
                    head < right_shoulder * 0.98 and
                    abs(left_shoulder - right_shoulder) / max(left_shoulder, right_shoulder) < 0.02):
                    
                    # Bullish inverted H&S - signal to buy
                    if data['close'].iloc[i] > data['sma_50'].iloc[i]:
                        signals.iloc[i] = 1
    
    data['signal'] = signals
    return data[['signal']]
"""
    },
    
    "Double Top Double Bottom": {
        "description": "Classic double top and double bottom reversal patterns",
        "type": "Chart Pattern",
        "code": """def strategy_function(data):
    \"\"\"
    Double Top and Double Bottom Pattern Strategy
    
    Identifies double top (bearish) and double bottom (bullish) patterns
    Generates signals on pattern completion
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate pivot points
    def find_pivots(series, window=5):
        pivot_highs = series.rolling(window=2*window+1, center=True).max() == series
        pivot_lows = series.rolling(window=2*window+1, center=True).min() == series
        return pivot_highs, pivot_lows
    
    pivot_highs, pivot_lows = find_pivots(data['high'], window=4)
    pivot_highs_low, pivot_lows_low = find_pivots(data['low'], window=4)
    
    # Get pivot values
    high_pivots = data['high'].where(pivot_highs).dropna()
    low_pivots = data['low'].where(pivot_lows_low).dropna()
    
    data['signal'] = 0
    
    # Double Top Detection
    for i in range(len(high_pivots) - 1):
        first_top = high_pivots.iloc[i]
        
        # Look for second top within reasonable distance
        for j in range(i + 1, min(i + 20, len(high_pivots))):  # Look ahead up to 20 pivots
            second_top = high_pivots.iloc[j]
            
            # Double top conditions
            # Tops should be roughly equal (within 2%)
            if abs(first_top - second_top) / max(first_top, second_top) < 0.02:
                
                # Find the valley between the tops
                first_idx = high_pivots.index[i]
                second_idx = high_pivots.index[j]
                
                # Valley should be significantly lower (at least 3% below tops)
                valley_section = data.loc[first_idx:second_idx]
                valley_low = valley_section['low'].min()
                
                if valley_low < min(first_top, second_top) * 0.97:
                    # Signal bearish when price breaks below valley
                    valley_break_idx = second_idx + 5  # Look a few bars after second top
                    if valley_break_idx < len(data):
                        data.loc[valley_break_idx, 'signal'] = -1
                break
    
    # Double Bottom Detection
    for i in range(len(low_pivots) - 1):
        first_bottom = low_pivots.iloc[i]
        
        # Look for second bottom within reasonable distance
        for j in range(i + 1, min(i + 20, len(low_pivots))):
            second_bottom = low_pivots.iloc[j]
            
            # Double bottom conditions
            if abs(first_bottom - second_bottom) / max(first_bottom, second_bottom) < 0.02:
                
                # Find the peak between the bottoms
                first_idx = low_pivots.index[i]
                second_idx = low_pivots.index[j]
                
                peak_section = data.loc[first_idx:second_idx]
                peak_high = peak_section['high'].max()
                
                if peak_high > max(first_bottom, second_bottom) * 1.03:
                    # Signal bullish when price breaks above peak
                    peak_break_idx = second_idx + 5
                    if peak_break_idx < len(data):
                        data.loc[peak_break_idx, 'signal'] = 1
                break
    
    return data[['signal']]
"""
    },
    
    "Triangle Breakout": {
        "description": "Ascending, Descending, and Symmetrical Triangle breakout patterns",
        "type": "Chart Pattern",
        "code": """def strategy_function(data):
    \"\"\"
    Triangle Breakout Strategy
    
    Identifies triangle patterns and trades breakouts
    Covers ascending, descending, and symmetrical triangles
    \"\"\"
    import pandas as pd
    import numpy as np
    from scipy import stats
    
    def find_triangle_pattern(highs, lows, min_touches=4):
        \"\"\"Find triangle patterns using linear regression\"\"\"
        if len(highs) < min_touches or len(lows) < min_touches:
            return None, None, None
        
        # Fit trendlines to highs and lows
        high_indices = np.arange(len(highs))
        low_indices = np.arange(len(lows))
        
        # Linear regression for trendlines
        high_slope, high_intercept, high_r, _, _ = stats.linregress(high_indices, highs)
        low_slope, low_intercept, low_r, _, _ = stats.linregress(low_indices, lows)
        
        # Quality check - R-squared should be reasonable
        if abs(high_r) < 0.7 or abs(low_r) < 0.7:
            return None, None, None
        
        # Determine triangle type
        if abs(high_slope) < 0.001 and low_slope > 0.001:
            return "ascending", high_slope, low_slope
        elif abs(low_slope) < 0.001 and high_slope < -0.001:
            return "descending", high_slope, low_slope
        elif high_slope < -0.001 and low_slope > 0.001:
            return "symmetrical", high_slope, low_slope
        
        return None, None, None
    
    # Rolling window analysis for triangle detection
    window_size = 20
    data['signal'] = 0
    
    # Calculate ATR for breakout confirmation
    data['tr'] = np.maximum(data['high'] - data['low'], 
                           np.maximum(abs(data['high'] - data['close'].shift(1)),
                                    abs(data['low'] - data['close'].shift(1))))
    data['atr'] = data['tr'].rolling(window=14).mean()
    
    for i in range(window_size, len(data) - 5):
        # Get recent highs and lows
        recent_data = data.iloc[i-window_size:i]
        
        # Find pivot points in the window
        pivot_high_mask = recent_data['high'].rolling(window=3, center=True).max() == recent_data['high']
        pivot_low_mask = recent_data['low'].rolling(window=3, center=True).min() == recent_data['low']
        
        pivot_highs = recent_data['high'][pivot_high_mask].values
        pivot_lows = recent_data['low'][pivot_low_mask].values
        
        # Analyze for triangle pattern
        triangle_type, high_slope, low_slope = find_triangle_pattern(pivot_highs, pivot_lows)
        
        if triangle_type:
            current_price = data['close'].iloc[i]
            
            # Calculate triangle boundaries at current position
            recent_high = recent_data['high'].max()
            recent_low = recent_data['low'].min()
            
            # Breakout detection
            next_high = data['high'].iloc[i+1:i+3].max() if i+3 < len(data) else current_price
            next_low = data['low'].iloc[i+1:i+3].min() if i+3 < len(data) else current_price
            
            atr_current = data['atr'].iloc[i]
            
            # Breakout signals based on triangle type
            if triangle_type == "ascending":
                # Bullish bias - trade upward breakout
                if next_high > recent_high + (0.5 * atr_current):
                    data.loc[data.index[i+1], 'signal'] = 1
            
            elif triangle_type == "descending":
                # Bearish bias - trade downward breakout
                if next_low < recent_low - (0.5 * atr_current):
                    data.loc[data.index[i+1], 'signal'] = -1
            
            elif triangle_type == "symmetrical":
                # Trade breakout in either direction
                if next_high > recent_high + (0.5 * atr_current):
                    data.loc[data.index[i+1], 'signal'] = 1
                elif next_low < recent_low - (0.5 * atr_current):
                    data.loc[data.index[i+1], 'signal'] = -1
    
    return data[['signal']]
"""
    },
    
    "Flag and Pennant": {
        "description": "Flag and Pennant continuation patterns after strong price moves",
        "type": "Chart Pattern",
        "code": """def strategy_function(data):
    \"\"\"
    Flag and Pennant Pattern Strategy
    
    Identifies flag and pennant continuation patterns
    Trades breakouts in the direction of the prevailing trend
    \"\"\"
    import pandas as pd
    import numpy as np
    
    # Calculate price momentum and trend
    data['price_change_10'] = data['close'].pct_change(10)
    data['sma_20'] = data['close'].rolling(window=20).mean()
    data['atr'] = (data['high'] - data['low']).rolling(window=14).mean()
    
    # Identify strong price moves (flagpole)
    strong_up_move = data['price_change_10'] > 0.08  # 8% move up
    strong_down_move = data['price_change_10'] < -0.08  # 8% move down
    
    data['signal'] = 0
    
    # Look for consolidation periods after strong moves
    consolidation_window = 8
    
    for i in range(20, len(data) - consolidation_window):
        current_idx = i
        
        # Check for strong move in previous 10 periods
        recent_strong_up = strong_up_move.iloc[i-10:i].any()
        recent_strong_down = strong_down_move.iloc[i-10:i].any()
        
        if recent_strong_up or recent_strong_down:
            # Analyze consolidation pattern
            consolidation_data = data.iloc[i:i+consolidation_window]
            
            # Flag pattern: rectangular consolidation
            high_range = consolidation_data['high'].max() - consolidation_data['high'].min()
            low_range = consolidation_data['low'].max() - consolidation_data['low'].min()
            
            # Price range should be relatively small (less than 3% of recent ATR)
            atr_current = data['atr'].iloc[i]
            is_consolidation = (high_range < atr_current * 3) and (low_range < atr_current * 3)
            
            if is_consolidation:
                # Check for breakout after consolidation
                breakout_idx = i + consolidation_window
                if breakout_idx < len(data):
                    
                    consolidation_high = consolidation_data['high'].max()
                    consolidation_low = consolidation_data['low'].min()
                    
                    breakout_price = data['close'].iloc[breakout_idx]
                    
                    # Bull Flag: Strong up move followed by small consolidation, then upward breakout
                    if recent_strong_up and breakout_price > consolidation_high * 1.01:
                        data.loc[data.index[breakout_idx], 'signal'] = 1
                    
                    # Bear Flag: Strong down move followed by small consolidation, then downward breakout
                    elif recent_strong_down and breakout_price < consolidation_low * 0.99:
                        data.loc[data.index[breakout_idx], 'signal'] = -1
    
    return data[['signal']]
"""
    },
}
