"""
Trading Environment for Reinforcement Learning

This module implements a Gymnasium-compatible trading environment that simulates
stock market trading. The environment supports:
- Continuous observation space with price history and technical indicators
- Discrete action space (Buy, Hold, Sell) with position sizing
- Realistic transaction costs and market mechanics
- Portfolio tracking and performance metrics
"""

from typing import Dict, List, Optional, Tuple, Any
import numpy as np
import pandas as pd
import gymnasium as gym
from gymnasium import spaces
from datetime import datetime, timedelta


class TradingEnvironment(gym.Env):
    """
    A Gymnasium environment for stock trading using reinforcement learning.
    
    The agent observes market data and makes trading decisions to maximize
    portfolio returns while managing risk.
    
    Observation Space:
        - Price history (normalized)
        - Technical indicators (SMA, RSI, MACD)
        - Portfolio state (cash ratio, position size, unrealized PnL)
        
    Action Space:
        - 0: Sell (close position or short)
        - 1: Hold (do nothing)
        - 2: Buy (open position or increase)
        
    Reward:
        - Based on portfolio value change
        - Includes transaction costs
        - Risk-adjusted returns (Sharpe ratio component)
    """
    
    metadata = {"render_modes": ["human", "rgb_array"], "render_fps": 1}
    
    def __init__(
        self,
        df: pd.DataFrame,
        initial_balance: float = 10000.0,
        commission: float = 0.001,  # 0.1% commission
        window_size: int = 20,  # lookback period
        features: List[str] = None,
        max_position_size: float = 1.0,  # max 100% of portfolio in one position
        render_mode: Optional[str] = None,
    ):
        """
        Initialize the trading environment.
        
        Args:
            df: DataFrame with OHLCV data and technical indicators
            initial_balance: Starting cash balance
            commission: Transaction cost as percentage
            window_size: Number of historical periods to observe
            features: List of feature columns to use from df
            max_position_size: Maximum position size as fraction of portfolio
            render_mode: Rendering mode for visualization
        """
        super().__init__()
        
        # Market data
        self.df = df.copy()
        self.prices = df['close'].values
        self.dates = df.index
        
        # Default features if none provided
        if features is None:
            features = ['open', 'high', 'low', 'close', 'volume']
        self.features = features
        
        # Environment parameters
        self.initial_balance = initial_balance
        self.commission = commission
        self.window_size = window_size
        self.max_position_size = max_position_size
        self.render_mode = render_mode
        
        # Episode tracking
        self.current_step = 0
        self.max_steps = len(self.df) - window_size - 1
        
        # Portfolio state
        self.balance = initial_balance
        self.shares_held = 0
        self.cost_basis = 0
        self.total_shares_sold = 0
        self.total_sales_value = 0
        
        # Performance tracking
        self.trades = []
        self.portfolio_values = []
        
        # Define action and observation spaces
        # Actions: 0=Sell, 1=Hold, 2=Buy
        self.action_space = spaces.Discrete(3)
        
        # Observation space includes:
        # - Historical price data (window_size-1 * num_features) due to diff normalization
        # - Portfolio state (cash_ratio, position_ratio, unrealized_pnl_ratio)
        # - Market state (volatility, trend)
        obs_dimension = (window_size - 1) * len(features) + 5
        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf, shape=(obs_dimension,), dtype=np.float32
        )
        
    def reset(
        self, 
        seed: Optional[int] = None,
        options: Optional[Dict[str, Any]] = None
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Reset the environment to initial state.
        
        Returns:
            observation: Initial observation
            info: Additional information dictionary
        """
        super().reset(seed=seed)
        
        # Reset to random starting point for variety in training
        if options and 'start_step' in options:
            self.current_step = options['start_step']
        else:
            self.current_step = self.np_random.integers(
                0, self.max_steps - 100  # Ensure at least 100 steps
            )
        
        # Reset portfolio
        self.balance = self.initial_balance
        self.shares_held = 0
        self.cost_basis = 0
        self.total_shares_sold = 0
        self.total_sales_value = 0
        
        # Reset tracking
        self.trades = []
        self.portfolio_values = [self.initial_balance]
        
        return self._get_observation(), self._get_info()
    
    def step(self, action: int) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
        """
        Execute one trading step.
        
        Args:
            action: Trading action (0=Sell, 1=Hold, 2=Buy)
            
        Returns:
            observation: New market observation
            reward: Reward from the action
            terminated: Whether episode is complete
            truncated: Whether episode was cut short
            info: Additional information
        """
        # Store previous portfolio value
        prev_portfolio_value = self._get_portfolio_value()
        
        # Execute trading action
        self._execute_trade(action)
        
        # Move to next time step
        self.current_step += 1
        
        # Calculate reward
        current_portfolio_value = self._get_portfolio_value()
        reward = self._calculate_reward(prev_portfolio_value, current_portfolio_value)
        
        # Track portfolio value
        self.portfolio_values.append(current_portfolio_value)
        
        # Check if episode is done
        terminated = self.current_step >= self.max_steps
        truncated = False
        
        # Get new observation
        observation = self._get_observation()
        info = self._get_info()
        
        return observation, reward, terminated, truncated, info
    
    def _execute_trade(self, action: int) -> None:
        """
        Execute the trading action.
        
        Args:
            action: 0=Sell, 1=Hold, 2=Buy
        """
        current_price = self.prices[self.current_step + self.window_size]
        
        if action == 0:  # Sell
            if self.shares_held > 0:
                # Calculate transaction
                sell_value = self.shares_held * current_price
                commission_cost = sell_value * self.commission
                net_proceeds = sell_value - commission_cost
                
                # Update portfolio
                self.balance += net_proceeds
                profit = (current_price - self.cost_basis) * self.shares_held - commission_cost
                
                # Record trade
                self.trades.append({
                    'step': self.current_step,
                    'type': 'sell',
                    'price': current_price,
                    'shares': self.shares_held,
                    'value': sell_value,
                    'commission': commission_cost,
                    'profit': profit
                })
                
                # Reset position
                self.shares_held = 0
                self.cost_basis = 0
                
        elif action == 2:  # Buy
            # Calculate maximum shares we can buy
            max_buy_value = self.balance * self.max_position_size
            max_shares = int(max_buy_value / (current_price * (1 + self.commission)))
            
            if max_shares > 0:
                # Execute buy
                buy_cost = max_shares * current_price
                commission_cost = buy_cost * self.commission
                total_cost = buy_cost + commission_cost
                
                # Update portfolio
                self.balance -= total_cost
                
                # Update position tracking using weighted average
                if self.shares_held > 0:
                    # Average cost basis
                    total_shares = self.shares_held + max_shares
                    self.cost_basis = (
                        (self.cost_basis * self.shares_held + current_price * max_shares) 
                        / total_shares
                    )
                    self.shares_held = total_shares
                else:
                    self.shares_held = max_shares
                    self.cost_basis = current_price
                
                # Record trade
                self.trades.append({
                    'step': self.current_step,
                    'type': 'buy',
                    'price': current_price,
                    'shares': max_shares,
                    'value': buy_cost,
                    'commission': commission_cost
                })
        
        # Action 1 (Hold) requires no execution
    
    def _get_observation(self) -> np.ndarray:
        """
        Get current market observation.
        
        Returns:
            Normalized observation vector containing:
            - Historical price/volume data
            - Portfolio state
            - Market indicators
        """
        # Get historical data window
        start_idx = self.current_step
        end_idx = self.current_step + self.window_size
        
        # Extract features and normalize
        window_data = self.df[self.features].iloc[start_idx:end_idx].values
        
        # Normalize price data (using returns)
        # Add small epsilon to avoid division by zero
        normalized_data = np.diff(window_data, axis=0) / (window_data[:-1] + 1e-8)
        normalized_data = np.nan_to_num(normalized_data, 0)
        # Clip extreme values
        normalized_data = np.clip(normalized_data, -10, 10)
        
        # Flatten historical data
        historical_features = normalized_data.flatten()
        
        # Portfolio state features
        current_price = self.prices[self.current_step + self.window_size]
        portfolio_value = self._get_portfolio_value()
        
        cash_ratio = self.balance / portfolio_value
        position_value = self.shares_held * current_price
        position_ratio = position_value / portfolio_value
        
        # Unrealized PnL ratio
        if self.shares_held > 0:
            unrealized_pnl = (current_price - self.cost_basis) * self.shares_held
            unrealized_pnl_ratio = unrealized_pnl / portfolio_value
        else:
            unrealized_pnl_ratio = 0
        
        # Market state features
        recent_returns = np.diff(self.prices[end_idx-20:end_idx]) / self.prices[end_idx-20:end_idx-1]
        volatility = np.std(recent_returns)
        trend = np.mean(recent_returns)
        
        # Combine all features
        portfolio_features = np.array([
            cash_ratio,
            position_ratio,
            unrealized_pnl_ratio,
            volatility,
            trend
        ], dtype=np.float32)
        
        observation = np.concatenate([historical_features, portfolio_features])
        
        return observation.astype(np.float32)
    
    def _calculate_reward(self, prev_value: float, current_value: float) -> float:
        """
        Calculate step reward based on portfolio performance.
        
        This reward function encourages:
        - Positive returns
        - Risk-adjusted performance
        - Avoiding excessive trading
        
        Args:
            prev_value: Previous portfolio value
            current_value: Current portfolio value
            
        Returns:
            Calculated reward
        """
        # Basic return component with safety checks
        if prev_value <= 0:
            return 0.0
        
        returns = (current_value - prev_value) / prev_value
        
        # Clip extreme returns to prevent numerical instability
        returns = np.clip(returns, -0.1, 0.1)  # Limit to ±10% per step
        
        # Risk adjustment (simplified Sharpe ratio component)
        if len(self.portfolio_values) > 20:
            recent_values = self.portfolio_values[-20:]
            recent_returns = np.diff(recent_values) / recent_values[:-1]
            
            # Clip extreme returns in volatility calculation
            recent_returns = np.clip(recent_returns, -0.1, 0.1)
            volatility = np.std(recent_returns)
            
            # Avoid division by very small volatility
            if volatility > 0.001:
                sharpe_component = returns / volatility
            else:
                sharpe_component = returns * 10  # Reasonable scaling when volatility is low
            
            # Clip the Sharpe ratio component
            sharpe_component = np.clip(sharpe_component, -5, 5)
        else:
            sharpe_component = returns * 10
        
        # Transaction cost penalty (already factored into returns)
        # Additional penalty for overtrading
        trade_penalty = 0
        if len(self.trades) > 0 and self.trades[-1]['step'] == self.current_step - 1:
            trade_penalty = -0.001  # Small penalty for consecutive trades
        
        # Combine reward components with reasonable scaling
        reward = sharpe_component * 10 + trade_penalty  # Reduced from 100 to 10
        
        # Final safety clip
        reward = np.clip(reward, -100, 100)
        
        return float(reward)
    
    def _get_portfolio_value(self) -> float:
        """Calculate total portfolio value (cash + positions)."""
        current_price = self.prices[self.current_step + self.window_size]
        position_value = self.shares_held * current_price
        return self.balance + position_value
    
    def _get_info(self) -> Dict[str, Any]:
        """
        Get additional environment information.
        
        Returns:
            Dictionary with portfolio metrics and trade history
        """
        current_price = self.prices[self.current_step + self.window_size]
        portfolio_value = self._get_portfolio_value()
        
        return {
            'portfolio_value': portfolio_value,
            'cash_balance': self.balance,
            'shares_held': self.shares_held,
            'current_price': current_price,
            'cost_basis': self.cost_basis,
            'position_value': self.shares_held * current_price,
            'total_trades': len(self.trades),
            'current_step': self.current_step,
            'date': self.dates[self.current_step + self.window_size]
        }
    
    def render(self) -> Optional[np.ndarray]:
        """
        Render the environment (optional, for visualization).
        
        Returns:
            RGB array if render_mode is 'rgb_array', None otherwise
        """
        if self.render_mode == "human":
            info = self._get_info()
            print(f"\nStep: {info['current_step']} | Date: {info['date']}")
            print(f"Portfolio Value: ${info['portfolio_value']:,.2f}")
            print(f"Cash: ${info['cash_balance']:,.2f}")
            print(f"Shares: {info['shares_held']} @ ${info['current_price']:.2f}")
            print(f"Position Value: ${info['position_value']:,.2f}")
            print(f"Total Trades: {info['total_trades']}")
            print("-" * 50)
        
        return None