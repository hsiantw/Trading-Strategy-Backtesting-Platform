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
    }
}
