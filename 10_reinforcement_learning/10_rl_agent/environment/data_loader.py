"""
Data Loader for Stock Market Data

This module handles downloading, preprocessing, and managing financial data
for the RL trading environment. It supports both real data from Yahoo Finance
and synthetic data generation for testing.
"""

from typing import Dict, List, Optional, Tuple, Union
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import os
from pathlib import Path


class StockDataLoader:
    """
    Handles loading and preprocessing of stock market data.
    
    Features:
    - Download real data from Yahoo Finance
    - Generate synthetic data for testing
    - Data validation and cleaning
    - Caching for efficient data access
    - Support for multiple tickers
    """
    
    def __init__(self, cache_dir: str = "data/cache"):
        """
        Initialize the data loader.
        
        Args:
            cache_dir: Directory for caching downloaded data
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
    def download_stock_data(
        self,
        ticker: str,
        start_date: Union[str, datetime],
        end_date: Union[str, datetime],
        interval: str = "1d",
        use_cache: bool = True
    ) -> pd.DataFrame:
        """
        Download stock data from Yahoo Finance.
        
        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL', 'SPY')
            start_date: Start date for data
            end_date: End date for data
            interval: Data frequency ('1d', '1h', '5m', etc.)
            use_cache: Whether to use cached data if available
            
        Returns:
            DataFrame with OHLCV data indexed by date
        """
        # Convert dates to string format
        if isinstance(start_date, datetime):
            start_date = start_date.strftime('%Y-%m-%d')
        if isinstance(end_date, datetime):
            end_date = end_date.strftime('%Y-%m-%d')
        
        # Check cache
        cache_file = self.cache_dir / f"{ticker}_{start_date}_{end_date}_{interval}.pkl"
        
        if use_cache and cache_file.exists():
            print(f"Loading cached data for {ticker}")
            df = pd.read_pickle(cache_file)
            return df
        
        # Download from Yahoo Finance
        print(f"Downloading data for {ticker} from {start_date} to {end_date}")
        try:
            stock = yf.Ticker(ticker)
            df = stock.history(start=start_date, end=end_date, interval=interval)
            
            # Clean column names
            df.columns = df.columns.str.lower()
            
            # Remove timezone info for simplicity
            df.index = pd.to_datetime(df.index).tz_localize(None)
            
            # Validate data
            if df.empty:
                raise ValueError(f"No data found for {ticker}")
            
            # Handle missing values
            df = self._handle_missing_values(df)
            
            # Save to cache
            if use_cache:
                df.to_pickle(cache_file)
                print(f"Data cached to {cache_file}")
            
            return df
            
        except Exception as e:
            print(f"Error downloading data for {ticker}: {e}")
            raise
    
    def download_multiple_stocks(
        self,
        tickers: List[str],
        start_date: Union[str, datetime],
        end_date: Union[str, datetime],
        interval: str = "1d"
    ) -> Dict[str, pd.DataFrame]:
        """
        Download data for multiple stocks.
        
        Args:
            tickers: List of stock ticker symbols
            start_date: Start date for data
            end_date: End date for data
            interval: Data frequency
            
        Returns:
            Dictionary mapping ticker to DataFrame
        """
        data = {}
        for ticker in tickers:
            try:
                data[ticker] = self.download_stock_data(
                    ticker, start_date, end_date, interval
                )
            except Exception as e:
                print(f"Failed to download {ticker}: {e}")
                
        return data
    
    def generate_synthetic_data(
        self,
        num_days: int = 1000,
        initial_price: float = 100.0,
        volatility: float = 0.02,
        drift: float = 0.0001,
        volume_base: int = 1000000,
        seed: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Generate synthetic stock data using geometric Brownian motion.
        
        This is useful for:
        - Testing without internet connection
        - Controlled experiments with known parameters
        - Stress testing with extreme scenarios
        
        Args:
            num_days: Number of trading days to generate
            initial_price: Starting price
            volatility: Daily volatility (standard deviation of returns)
            drift: Daily drift (average return)
            volume_base: Base trading volume
            seed: Random seed for reproducibility
            
        Returns:
            DataFrame with synthetic OHLCV data
        """
        if seed is not None:
            np.random.seed(seed)
        
        # Generate dates
        dates = pd.date_range(end=datetime.now(), periods=num_days, freq='B')
        
        # Generate price series using geometric Brownian motion
        returns = np.random.normal(drift, volatility, num_days)
        price_series = initial_price * np.exp(np.cumsum(returns))
        
        # Generate OHLCV data
        data = []
        for i, (date, close_price) in enumerate(zip(dates, price_series)):
            # Add intraday variation
            daily_vol = volatility * 0.5
            high = close_price * (1 + abs(np.random.normal(0, daily_vol)))
            low = close_price * (1 - abs(np.random.normal(0, daily_vol)))
            
            # Open is previous close with gap
            if i > 0:
                gap = np.random.normal(0, volatility * 0.3)
                open_price = price_series[i-1] * (1 + gap)
            else:
                open_price = close_price
            
            # Ensure OHLC relationships
            high = max(high, open_price, close_price)
            low = min(low, open_price, close_price)
            
            # Generate volume with some randomness
            volume = int(volume_base * (1 + np.random.normal(0, 0.3)))
            volume = max(volume, 100000)  # Minimum volume
            
            data.append({
                'open': open_price,
                'high': high,
                'low': low,
                'close': close_price,
                'volume': volume
            })
        
        df = pd.DataFrame(data, index=dates)
        
        return df
    
    def create_market_scenarios(self) -> Dict[str, pd.DataFrame]:
        """
        Create different market scenarios for testing.
        
        Returns:
            Dictionary with different market scenarios:
            - bull: Upward trending market
            - bear: Downward trending market
            - volatile: High volatility market
            - sideways: Range-bound market
        """
        scenarios = {}
        
        # Bull market
        scenarios['bull'] = self.generate_synthetic_data(
            num_days=500,
            drift=0.001,  # 0.1% daily drift (25% annual)
            volatility=0.015,
            seed=42
        )
        
        # Bear market
        scenarios['bear'] = self.generate_synthetic_data(
            num_days=500,
            drift=-0.0008,  # -0.08% daily drift (-20% annual)
            volatility=0.025,
            seed=43
        )
        
        # High volatility
        scenarios['volatile'] = self.generate_synthetic_data(
            num_days=500,
            drift=0.0002,
            volatility=0.04,  # High volatility
            seed=44
        )
        
        # Sideways market
        scenarios['sideways'] = self.generate_synthetic_data(
            num_days=500,
            drift=0,  # No drift
            volatility=0.01,  # Low volatility
            seed=45
        )
        
        return scenarios
    
    def prepare_data_for_training(
        self,
        df: pd.DataFrame,
        train_split: float = 0.7,
        val_split: float = 0.15,
        test_split: float = 0.15
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Split data into training, validation, and test sets.
        
        Args:
            df: Input DataFrame
            train_split: Fraction for training
            val_split: Fraction for validation
            test_split: Fraction for testing
            
        Returns:
            Tuple of (train_df, val_df, test_df)
        """
        assert abs(train_split + val_split + test_split - 1.0) < 1e-6, \
            "Splits must sum to 1.0"
        
        n = len(df)
        train_end = int(n * train_split)
        val_end = int(n * (train_split + val_split))
        
        train_df = df.iloc[:train_end]
        val_df = df.iloc[train_end:val_end]
        test_df = df.iloc[val_end:]
        
        print(f"Data split - Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")
        
        return train_df, val_df, test_df
    
    def add_market_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add additional market features to the data.
        
        Features added:
        - Returns (daily, log)
        - High-Low spread
        - Close-Open spread
        - Volume changes
        
        Args:
            df: Input DataFrame with OHLCV data
            
        Returns:
            DataFrame with additional features
        """
        df = df.copy()
        
        # Price returns
        df['returns'] = df['close'].pct_change()
        df['log_returns'] = np.log(df['close'] / df['close'].shift(1))
        
        # Price spreads
        df['high_low_spread'] = (df['high'] - df['low']) / df['close']
        df['close_open_spread'] = (df['close'] - df['open']) / df['open']
        
        # Volume features
        df['volume_change'] = df['volume'].pct_change()
        df['volume_ma'] = df['volume'].rolling(window=20).mean()
        df['volume_ratio'] = df['volume'] / df['volume_ma']
        
        # Price position within day's range
        df['price_position'] = (df['close'] - df['low']) / (df['high'] - df['low'] + 1e-10)
        
        # Handle NaN values
        df = df.ffill().fillna(0)
        
        return df
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Handle missing values in the data.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with handled missing values
        """
        # Forward fill for small gaps (weekends, holidays)
        df = df.ffill(limit=5)
        
        # For remaining NaNs, use interpolation
        df = df.interpolate(method='linear')
        
        # Drop rows with any remaining NaNs
        initial_len = len(df)
        df = df.dropna()
        
        if len(df) < initial_len:
            print(f"Dropped {initial_len - len(df)} rows with missing values")
        
        return df
    
    def validate_data(self, df: pd.DataFrame) -> bool:
        """
        Validate the integrity of stock data.
        
        Args:
            df: DataFrame to validate
            
        Returns:
            True if data is valid, raises ValueError otherwise
        """
        # Check required columns
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        missing_columns = set(required_columns) - set(df.columns)
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        # Check data types
        for col in ['open', 'high', 'low', 'close']:
            if not pd.api.types.is_numeric_dtype(df[col]):
                raise ValueError(f"Column {col} must be numeric")
        
        # Check OHLC relationships
        invalid_ohlc = (
            (df['high'] < df['low']) |
            (df['high'] < df['open']) |
            (df['high'] < df['close']) |
            (df['low'] > df['open']) |
            (df['low'] > df['close'])
        ).any()
        
        if invalid_ohlc:
            raise ValueError("Invalid OHLC relationships found in data")
        
        # Check for negative prices
        if (df[['open', 'high', 'low', 'close']] < 0).any().any():
            raise ValueError("Negative prices found in data")
        
        # Check for zero volume
        if (df['volume'] <= 0).all():
            raise ValueError("All volume values are zero or negative")
        
        # Check date index
        if not isinstance(df.index, pd.DatetimeIndex):
            raise ValueError("DataFrame must have DatetimeIndex")
        
        print("Data validation passed ✓")
        return True


def test_data_loader():
    """Test the data loader functionality."""
    loader = StockDataLoader()
    
    # Test synthetic data generation
    print("Generating synthetic data...")
    synthetic_df = loader.generate_synthetic_data(num_days=100, seed=42)
    print(f"Generated {len(synthetic_df)} days of synthetic data")
    print(synthetic_df.head())
    
    # Validate synthetic data
    loader.validate_data(synthetic_df)
    
    # Test market scenarios
    print("\nGenerating market scenarios...")
    scenarios = loader.create_market_scenarios()
    for name, df in scenarios.items():
        print(f"{name.capitalize()} market: {len(df)} days")
    
    return synthetic_df


if __name__ == "__main__":
    # Run test when module is executed directly
    test_data_loader()