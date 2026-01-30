"""
Technical Indicators for Trading

This module implements various technical indicators commonly used in trading
strategies. These indicators help the RL agent understand market conditions
and make informed trading decisions.
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional, Union


class TechnicalIndicators:
    """
    A collection of technical indicators for financial analysis.
    
    Each indicator is implemented as a static method for easy use.
    All indicators are designed to work with pandas DataFrames and
    handle edge cases gracefully.
    """
    
    @staticmethod
    def sma(data: pd.Series, window: int) -> pd.Series:
        """
        Simple Moving Average (SMA)
        
        The SMA is the average price over a specified period.
        It helps identify trends by smoothing out price action.
        
        Args:
            data: Price series (typically close prices)
            window: Period for the moving average
            
        Returns:
            Series with SMA values
        """
        return data.rolling(window=window, min_periods=1).mean()
    
    @staticmethod
    def ema(data: pd.Series, window: int) -> pd.Series:
        """
        Exponential Moving Average (EMA)
        
        The EMA gives more weight to recent prices, making it more
        responsive to new information compared to SMA.
        
        Args:
            data: Price series
            window: Period for the moving average
            
        Returns:
            Series with EMA values
        """
        return data.ewm(span=window, adjust=False).mean()
    
    @staticmethod
    def rsi(data: pd.Series, window: int = 14) -> pd.Series:
        """
        Relative Strength Index (RSI)
        
        RSI measures momentum - whether a stock is overbought or oversold.
        Values range from 0 to 100:
        - Above 70: Potentially overbought
        - Below 30: Potentially oversold
        
        Args:
            data: Price series
            window: Period for RSI calculation (default: 14)
            
        Returns:
            Series with RSI values
        """
        delta = data.diff()
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)
        
        avg_gain = gain.rolling(window=window, min_periods=1).mean()
        avg_loss = loss.rolling(window=window, min_periods=1).mean()
        
        rs = avg_gain / (avg_loss + 1e-10)  # Avoid division by zero
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    @staticmethod
    def macd(
        data: pd.Series,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9
    ) -> Dict[str, pd.Series]:
        """
        Moving Average Convergence Divergence (MACD)
        
        MACD is a trend-following momentum indicator showing the
        relationship between two moving averages. It consists of:
        - MACD line: 12-day EMA - 26-day EMA
        - Signal line: 9-day EMA of MACD line
        - Histogram: MACD line - Signal line
        
        Args:
            data: Price series
            fast_period: Fast EMA period (default: 12)
            slow_period: Slow EMA period (default: 26)
            signal_period: Signal line EMA period (default: 9)
            
        Returns:
            Dictionary with 'macd', 'signal', and 'histogram' Series
        """
        ema_fast = TechnicalIndicators.ema(data, fast_period)
        ema_slow = TechnicalIndicators.ema(data, slow_period)
        
        macd_line = ema_fast - ema_slow
        signal_line = TechnicalIndicators.ema(macd_line, signal_period)
        histogram = macd_line - signal_line
        
        return {
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram
        }
    
    @staticmethod
    def bollinger_bands(
        data: pd.Series,
        window: int = 20,
        num_std: float = 2.0
    ) -> Dict[str, pd.Series]:
        """
        Bollinger Bands
        
        Bollinger Bands consist of:
        - Middle Band: 20-day SMA
        - Upper Band: Middle Band + (2 × 20-day standard deviation)
        - Lower Band: Middle Band - (2 × 20-day standard deviation)
        
        They help identify overbought/oversold conditions and volatility.
        
        Args:
            data: Price series
            window: Period for SMA and standard deviation (default: 20)
            num_std: Number of standard deviations (default: 2.0)
            
        Returns:
            Dictionary with 'upper', 'middle', and 'lower' bands
        """
        middle = TechnicalIndicators.sma(data, window)
        std = data.rolling(window=window, min_periods=1).std()
        
        upper = middle + (num_std * std)
        lower = middle - (num_std * std)
        
        return {
            'upper': upper,
            'middle': middle,
            'lower': lower
        }
    
    @staticmethod
    def atr(high: pd.Series, low: pd.Series, close: pd.Series, window: int = 14) -> pd.Series:
        """
        Average True Range (ATR)
        
        ATR measures market volatility. It's calculated as the average
        of true ranges over a period. True range is the greatest of:
        - Current high - current low
        - Abs(current high - previous close)
        - Abs(current low - previous close)
        
        Args:
            high: High prices
            low: Low prices
            close: Close prices
            window: Period for averaging (default: 14)
            
        Returns:
            Series with ATR values
        """
        high_low = high - low
        high_close = abs(high - close.shift(1))
        low_close = abs(low - close.shift(1))
        
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = true_range.rolling(window=window, min_periods=1).mean()
        
        return atr
    
    @staticmethod
    def stochastic_oscillator(
        high: pd.Series,
        low: pd.Series,
        close: pd.Series,
        window: int = 14,
        smooth_k: int = 3,
        smooth_d: int = 3
    ) -> Dict[str, pd.Series]:
        """
        Stochastic Oscillator
        
        A momentum indicator comparing closing price to price range
        over a period. Values range from 0 to 100:
        - Above 80: Potentially overbought
        - Below 20: Potentially oversold
        
        Args:
            high: High prices
            low: Low prices
            close: Close prices
            window: Look-back period (default: 14)
            smooth_k: Smoothing for %K line (default: 3)
            smooth_d: Smoothing for %D line (default: 3)
            
        Returns:
            Dictionary with '%K' and '%D' Series
        """
        lowest_low = low.rolling(window=window, min_periods=1).min()
        highest_high = high.rolling(window=window, min_periods=1).max()
        
        k_percent = 100 * (close - lowest_low) / (highest_high - lowest_low + 1e-10)
        k_percent = k_percent.rolling(window=smooth_k, min_periods=1).mean()
        
        d_percent = k_percent.rolling(window=smooth_d, min_periods=1).mean()
        
        return {
            '%K': k_percent,
            '%D': d_percent
        }
    
    @staticmethod
    def obv(close: pd.Series, volume: pd.Series) -> pd.Series:
        """
        On-Balance Volume (OBV)
        
        OBV uses volume flow to predict changes in stock price.
        It's a cumulative indicator that adds volume on up days
        and subtracts volume on down days.
        
        Args:
            close: Close prices
            volume: Volume data
            
        Returns:
            Series with OBV values
        """
        price_diff = close.diff()
        volume_direction = volume.where(price_diff > 0, -volume)
        volume_direction = volume_direction.where(price_diff != 0, 0)
        obv = volume_direction.cumsum()
        
        return obv
    
    @staticmethod
    def vwap(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
        """
        Volume Weighted Average Price (VWAP)
        
        VWAP gives the average price weighted by volume. It's often
        used as a trading benchmark - trades above VWAP are considered
        good buys, below VWAP are good sells.
        
        Args:
            high: High prices
            low: Low prices
            close: Close prices
            volume: Volume data
            
        Returns:
            Series with VWAP values
        """
        typical_price = (high + low + close) / 3
        vwap = (typical_price * volume).cumsum() / volume.cumsum()
        
        return vwap
    
    @staticmethod
    def add_all_indicators(df: pd.DataFrame, include_volume: bool = True) -> pd.DataFrame:
        """
        Add all technical indicators to a DataFrame.
        
        This is a convenience method that adds commonly used indicators
        to the DataFrame for use in the trading environment.
        
        Args:
            df: DataFrame with OHLCV data
            include_volume: Whether to include volume-based indicators
            
        Returns:
            DataFrame with additional indicator columns
        """
        df = df.copy()
        
        # Moving averages
        df['sma_20'] = TechnicalIndicators.sma(df['close'], 20)
        df['sma_50'] = TechnicalIndicators.sma(df['close'], 50)
        df['ema_12'] = TechnicalIndicators.ema(df['close'], 12)
        df['ema_26'] = TechnicalIndicators.ema(df['close'], 26)
        
        # RSI
        df['rsi'] = TechnicalIndicators.rsi(df['close'])
        
        # MACD
        macd_dict = TechnicalIndicators.macd(df['close'])
        df['macd'] = macd_dict['macd']
        df['macd_signal'] = macd_dict['signal']
        df['macd_histogram'] = macd_dict['histogram']
        
        # Bollinger Bands
        bb_dict = TechnicalIndicators.bollinger_bands(df['close'])
        df['bb_upper'] = bb_dict['upper']
        df['bb_middle'] = bb_dict['middle']
        df['bb_lower'] = bb_dict['lower']
        df['bb_width'] = df['bb_upper'] - df['bb_lower']
        df['bb_position'] = (df['close'] - df['bb_lower']) / (df['bb_width'] + 1e-10)
        
        # ATR for volatility
        df['atr'] = TechnicalIndicators.atr(df['high'], df['low'], df['close'])
        
        # Stochastic
        stoch_dict = TechnicalIndicators.stochastic_oscillator(
            df['high'], df['low'], df['close']
        )
        df['stoch_k'] = stoch_dict['%K']
        df['stoch_d'] = stoch_dict['%D']
        
        # Volume indicators
        if include_volume and 'volume' in df.columns:
            df['obv'] = TechnicalIndicators.obv(df['close'], df['volume'])
            df['vwap'] = TechnicalIndicators.vwap(
                df['high'], df['low'], df['close'], df['volume']
            )
            df['volume_sma'] = TechnicalIndicators.sma(df['volume'], 20)
            df['volume_ratio'] = df['volume'] / (df['volume_sma'] + 1e-10)
        
        # Price features
        df['high_low_ratio'] = df['high'] / (df['low'] + 1e-10)
        df['close_open_ratio'] = df['close'] / (df['open'] + 1e-10)
        
        # Clean up any NaN values from indicators
        df = df.ffill().fillna(0)
        
        return df
    
    @staticmethod
    def normalize_indicators(df: pd.DataFrame, lookback: int = 252) -> pd.DataFrame:
        """
        Normalize indicators to a common scale.
        
        This helps the RL agent learn more effectively by ensuring
        all features are on similar scales.
        
        Args:
            df: DataFrame with indicators
            lookback: Period for rolling normalization (default: 252 trading days)
            
        Returns:
            DataFrame with normalized indicators
        """
        df = df.copy()
        
        # List of columns to normalize (excluding price data)
        indicator_columns = [col for col in df.columns 
                           if col not in ['open', 'high', 'low', 'close', 'volume', 
                                        'returns', 'log_returns']]
        
        for col in indicator_columns:
            if col in df.columns:
                # Rolling z-score normalization
                rolling_mean = df[col].rolling(window=lookback, min_periods=20).mean()
                rolling_std = df[col].rolling(window=lookback, min_periods=20).std()
                df[f'{col}_normalized'] = (df[col] - rolling_mean) / (rolling_std + 1e-10)
        
        return df


def test_indicators():
    """Test the technical indicators functionality."""
    # Create sample data
    dates = pd.date_range(start='2023-01-01', periods=100, freq='D')
    np.random.seed(42)
    
    # Generate realistic OHLCV data
    close_prices = 100 + np.cumsum(np.random.randn(100) * 2)
    df = pd.DataFrame({
        'open': close_prices + np.random.randn(100) * 0.5,
        'high': close_prices + abs(np.random.randn(100)) * 1.5,
        'low': close_prices - abs(np.random.randn(100)) * 1.5,
        'close': close_prices,
        'volume': np.random.randint(1000000, 5000000, 100)
    }, index=dates)
    
    # Ensure OHLC relationships
    df['high'] = df[['open', 'high', 'close']].max(axis=1)
    df['low'] = df[['open', 'low', 'close']].min(axis=1)
    
    print("Original DataFrame shape:", df.shape)
    print("\nFirst few rows:")
    print(df.head())
    
    # Add all indicators
    df_with_indicators = TechnicalIndicators.add_all_indicators(df)
    print("\nDataFrame with indicators shape:", df_with_indicators.shape)
    print("\nIndicator columns added:")
    new_columns = set(df_with_indicators.columns) - set(df.columns)
    print(sorted(new_columns))
    
    # Test individual indicators
    print("\nTesting individual indicators:")
    print(f"RSI range: {df_with_indicators['rsi'].min():.2f} - {df_with_indicators['rsi'].max():.2f}")
    print(f"MACD mean: {df_with_indicators['macd'].mean():.2f}")
    print(f"ATR mean: {df_with_indicators['atr'].mean():.2f}")
    
    return df_with_indicators


if __name__ == "__main__":
    # Run test when module is executed directly
    test_indicators()