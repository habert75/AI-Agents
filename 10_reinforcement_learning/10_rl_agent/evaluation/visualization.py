"""
Visualization Utilities for RL Trading Analysis

This module provides comprehensive visualization tools for analyzing
RL trading agent performance, including charts, plots, and dashboards.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Optional, Union, Tuple, Any
from pathlib import Path
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle


class TradingVisualizer:
    """
    Create visualizations for trading performance analysis.
    
    Provides both static (matplotlib) and interactive (plotly) visualizations
    for comprehensive analysis of RL trading agents.
    """
    
    def __init__(self, style: str = "seaborn-v0_8", figsize: Tuple[int, int] = (12, 8)):
        """
        Initialize visualizer.
        
        Args:
            style: Matplotlib style
            figsize: Default figure size
        """
        self.style = style
        self.figsize = figsize
        
        # Set style
        try:
            plt.style.use(style)
        except:
            # Fallback to default style if seaborn not available
            plt.style.use('default')
        
        try:
            sns.set_palette("husl")
        except:
            pass
        
    def plot_portfolio_performance(
        self,
        portfolio_values: List[float],
        benchmark_values: Optional[List[float]] = None,
        dates: Optional[List[datetime]] = None,
        title: str = "Portfolio Performance",
        save_path: Optional[str] = None
    ) -> None:
        """
        Plot portfolio value over time.
        
        Args:
            portfolio_values: Agent's portfolio values
            benchmark_values: Benchmark portfolio values
            dates: Date index
            title: Plot title
            save_path: Path to save figure
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=self.figsize, 
                                       gridspec_kw={'height_ratios': [3, 1]})
        
        # Portfolio values
        x = dates if dates else range(len(portfolio_values))
        ax1.plot(x, portfolio_values, label='Agent', linewidth=2)
        
        if benchmark_values:
            ax1.plot(x, benchmark_values, label='Buy & Hold', 
                    linewidth=2, alpha=0.7, linestyle='--')
        
        ax1.set_title(title, fontsize=16, fontweight='bold')
        ax1.set_ylabel('Portfolio Value ($)', fontsize=12)
        ax1.legend(loc='best')
        ax1.grid(True, alpha=0.3)
        
        # Relative performance
        if benchmark_values and len(benchmark_values) == len(portfolio_values):
            relative_perf = [(pv / bv - 1) * 100 for pv, bv in 
                           zip(portfolio_values, benchmark_values)]
            ax2.fill_between(x, relative_perf, 0, 
                           where=[rp >= 0 for rp in relative_perf],
                           color='green', alpha=0.3, label='Outperformance')
            ax2.fill_between(x, relative_perf, 0,
                           where=[rp < 0 for rp in relative_perf],
                           color='red', alpha=0.3, label='Underperformance')
            ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
            ax2.set_ylabel('Relative Performance (%)', fontsize=12)
            ax2.legend(loc='best')
            ax2.grid(True, alpha=0.3)
        
        ax2.set_xlabel('Time', fontsize=12)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_returns_distribution(
        self,
        returns: List[float],
        benchmark_returns: Optional[List[float]] = None,
        title: str = "Returns Distribution",
        save_path: Optional[str] = None
    ) -> None:
        """
        Plot distribution of returns.
        
        Args:
            returns: Agent's returns
            benchmark_returns: Benchmark returns
            title: Plot title
            save_path: Path to save figure
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=self.figsize)
        
        # Histogram
        ax1.hist(returns, bins=50, alpha=0.7, label='Agent', density=True)
        if benchmark_returns:
            ax1.hist(benchmark_returns, bins=50, alpha=0.7, 
                    label='Benchmark', density=True)
        
        ax1.axvline(x=np.mean(returns), color='blue', linestyle='--',
                   label=f'Agent Mean: {np.mean(returns):.4f}')
        if benchmark_returns:
            ax1.axvline(x=np.mean(benchmark_returns), color='orange', 
                       linestyle='--',
                       label=f'Benchmark Mean: {np.mean(benchmark_returns):.4f}')
        
        ax1.set_xlabel('Returns', fontsize=12)
        ax1.set_ylabel('Density', fontsize=12)
        ax1.set_title('Returns Distribution', fontsize=14)
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Q-Q plot
        from scipy import stats
        stats.probplot(returns, dist="norm", plot=ax2)
        ax2.set_title('Q-Q Plot (Normality Test)', fontsize=14)
        ax2.grid(True, alpha=0.3)
        
        fig.suptitle(title, fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_trade_analysis(
        self,
        trades: List[Dict],
        prices: pd.Series,
        title: str = "Trade Analysis",
        save_path: Optional[str] = None
    ) -> None:
        """
        Visualize trading activity.
        
        Args:
            trades: List of trade dictionaries
            prices: Price series
            title: Plot title
            save_path: Path to save figure
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=self.figsize,
                                       gridspec_kw={'height_ratios': [3, 1]})
        
        # Price chart with trade markers
        ax1.plot(prices.index, prices.values, label='Price', 
                color='black', linewidth=1, alpha=0.7)
        
        # Mark trades
        buy_trades = [t for t in trades if t['type'] == 'buy']
        sell_trades = [t for t in trades if t['type'] == 'sell']
        
        if buy_trades:
            buy_steps = [t['step'] for t in buy_trades]
            buy_prices = [t['price'] for t in buy_trades]
            ax1.scatter(buy_steps, buy_prices, color='green', 
                       marker='^', s=100, label='Buy', zorder=5)
        
        if sell_trades:
            sell_steps = [t['step'] for t in sell_trades]
            sell_prices = [t['price'] for t in sell_trades]
            ax1.scatter(sell_steps, sell_prices, color='red',
                       marker='v', s=100, label='Sell', zorder=5)
        
        ax1.set_title(title, fontsize=16, fontweight='bold')
        ax1.set_ylabel('Price ($)', fontsize=12)
        ax1.legend(loc='best')
        ax1.grid(True, alpha=0.3)
        
        # Profit/Loss per trade
        if sell_trades:
            profits = [t.get('profit', 0) for t in sell_trades]
            trade_numbers = range(1, len(profits) + 1)
            
            colors = ['green' if p > 0 else 'red' for p in profits]
            ax2.bar(trade_numbers, profits, color=colors, alpha=0.7)
            ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
            ax2.set_xlabel('Trade Number', fontsize=12)
            ax2.set_ylabel('Profit/Loss ($)', fontsize=12)
            ax2.set_title('Individual Trade P&L', fontsize=14)
            ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_action_distribution(
        self,
        actions: List[int],
        title: str = "Action Distribution",
        save_path: Optional[str] = None
    ) -> None:
        """
        Plot distribution of actions taken.
        
        Args:
            actions: List of actions (0=sell, 1=hold, 2=buy)
            title: Plot title
            save_path: Path to save figure
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=self.figsize)
        
        # Action counts
        action_names = ['Sell', 'Hold', 'Buy']
        action_counts = [actions.count(i) for i in range(3)]
        colors = ['red', 'gray', 'green']
        
        # Pie chart
        ax1.pie(action_counts, labels=action_names, colors=colors,
               autopct='%1.1f%%', startangle=90)
        ax1.set_title('Overall Action Distribution', fontsize=14)
        
        # Action timeline
        window = 100  # Rolling window
        action_array = np.array(actions)
        rolling_buy = pd.Series(action_array == 2).rolling(window).mean()
        rolling_sell = pd.Series(action_array == 0).rolling(window).mean()
        rolling_hold = pd.Series(action_array == 1).rolling(window).mean()
        
        ax2.plot(rolling_buy, label='Buy', color='green', alpha=0.7)
        ax2.plot(rolling_hold, label='Hold', color='gray', alpha=0.7)
        ax2.plot(rolling_sell, label='Sell', color='red', alpha=0.7)
        ax2.set_xlabel('Time Step', fontsize=12)
        ax2.set_ylabel(f'Action Frequency ({window}-step window)', fontsize=12)
        ax2.set_title('Action Frequency Over Time', fontsize=14)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        fig.suptitle(title, fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_learning_curves(
        self,
        episode_rewards: List[float],
        episode_lengths: Optional[List[int]] = None,
        title: str = "Learning Curves",
        save_path: Optional[str] = None
    ) -> None:
        """
        Plot training progress over episodes.
        
        Args:
            episode_rewards: Rewards per episode
            episode_lengths: Episode lengths
            title: Plot title
            save_path: Path to save figure
        """
        fig, axes = plt.subplots(2, 1, figsize=self.figsize)
        
        # Episode rewards
        episodes = range(1, len(episode_rewards) + 1)
        axes[0].plot(episodes, episode_rewards, alpha=0.3, label='Raw')
        
        # Rolling average
        window = min(100, len(episode_rewards) // 10)
        if len(episode_rewards) > window:
            rolling_mean = pd.Series(episode_rewards).rolling(window).mean()
            axes[0].plot(episodes, rolling_mean, linewidth=2, 
                        label=f'{window}-episode average')
        
        axes[0].set_xlabel('Episode', fontsize=12)
        axes[0].set_ylabel('Total Reward', fontsize=12)
        axes[0].set_title('Episode Rewards', fontsize=14)
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # Episode lengths
        if episode_lengths:
            axes[1].plot(episodes, episode_lengths, alpha=0.3)
            if len(episode_lengths) > window:
                rolling_length = pd.Series(episode_lengths).rolling(window).mean()
                axes[1].plot(episodes, rolling_length, linewidth=2)
            
            axes[1].set_xlabel('Episode', fontsize=12)
            axes[1].set_ylabel('Episode Length', fontsize=12)
            axes[1].set_title('Episode Lengths', fontsize=14)
            axes[1].grid(True, alpha=0.3)
        
        fig.suptitle(title, fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def create_interactive_dashboard(
        self,
        results: Dict[str, Any],
        save_path: Optional[str] = None
    ) -> go.Figure:
        """
        Create interactive Plotly dashboard.
        
        Args:
            results: Dictionary with backtesting results
            save_path: Path to save HTML file
            
        Returns:
            Plotly figure object
        """
        # Create subplots
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=('Portfolio Value', 'Returns Distribution',
                           'Trade Markers', 'Action Distribution',
                           'Drawdown', 'Rolling Metrics'),
            row_heights=[0.35, 0.35, 0.3],
            column_widths=[0.6, 0.4],
            specs=[[{"type": "scatter"}, {"type": "histogram"}],
                   [{"type": "scatter"}, {"type": "bar"}],
                   [{"type": "scatter"}, {"type": "scatter"}]]
        )
        
        # Portfolio value
        portfolio_values = results.get('portfolio_values', [])
        dates = results.get('dates', list(range(len(portfolio_values))))
        
        fig.add_trace(
            go.Scatter(x=dates, y=portfolio_values, 
                      name='Portfolio Value',
                      line=dict(color='blue', width=2)),
            row=1, col=1
        )
        
        # Returns distribution
        if len(portfolio_values) > 1:
            returns = np.diff(portfolio_values) / portfolio_values[:-1]
            fig.add_trace(
                go.Histogram(x=returns, name='Returns',
                           nbinsx=50, opacity=0.7),
                row=1, col=2
            )
        
        # Trade markers (simplified)
        trades = results.get('trades', [])
        if trades and 'prices' in results:
            prices = results['prices']
            fig.add_trace(
                go.Scatter(x=dates, y=prices, name='Price',
                          line=dict(color='black', width=1)),
                row=2, col=1
            )
        
        # Action distribution
        actions = results.get('actions', [])
        if actions:
            action_counts = [actions.count(i) for i in range(3)]
            fig.add_trace(
                go.Bar(x=['Sell', 'Hold', 'Buy'], y=action_counts,
                      marker_color=['red', 'gray', 'green']),
                row=2, col=2
            )
        
        # Drawdown
        if len(portfolio_values) > 1:
            running_max = np.maximum.accumulate(portfolio_values)
            drawdown = (portfolio_values - running_max) / running_max * 100
            
            fig.add_trace(
                go.Scatter(x=dates, y=drawdown, name='Drawdown',
                          fill='tozeroy', line=dict(color='red')),
                row=3, col=1
            )
        
        # Update layout
        fig.update_layout(
            title='Trading Performance Dashboard',
            showlegend=True,
            height=1000,
            template='plotly_white'
        )
        
        # Update axes
        fig.update_xaxes(title_text="Date", row=3, col=1)
        fig.update_yaxes(title_text="Value ($)", row=1, col=1)
        fig.update_yaxes(title_text="Count", row=1, col=2)
        fig.update_yaxes(title_text="Drawdown (%)", row=3, col=1)
        
        if save_path:
            fig.write_html(save_path)
        
        return fig
    
    def plot_risk_metrics(
        self,
        portfolio_values: List[float],
        title: str = "Risk Analysis",
        save_path: Optional[str] = None
    ) -> None:
        """
        Plot risk-related metrics.
        
        Args:
            portfolio_values: Portfolio value series
            title: Plot title
            save_path: Path to save figure
        """
        fig, axes = plt.subplots(2, 2, figsize=self.figsize)
        axes = axes.flatten()
        
        # Calculate metrics
        returns = np.diff(portfolio_values) / portfolio_values[:-1]
        
        # Rolling volatility
        rolling_vol = pd.Series(returns).rolling(20).std() * np.sqrt(252)
        axes[0].plot(rolling_vol)
        axes[0].set_title('Rolling Volatility (20-day)', fontsize=14)
        axes[0].set_ylabel('Annualized Volatility', fontsize=12)
        axes[0].grid(True, alpha=0.3)
        
        # Drawdown
        running_max = np.maximum.accumulate(portfolio_values)
        drawdown = (portfolio_values - running_max) / running_max * 100
        axes[1].fill_between(range(len(drawdown)), drawdown, 0,
                            color='red', alpha=0.3)
        axes[1].set_title('Drawdown', fontsize=14)
        axes[1].set_ylabel('Drawdown (%)', fontsize=12)
        axes[1].grid(True, alpha=0.3)
        
        # Value at Risk
        confidence_levels = [0.95, 0.99]
        var_values = [np.percentile(returns, (1 - cl) * 100) 
                     for cl in confidence_levels]
        
        axes[2].hist(returns, bins=50, alpha=0.7, density=True)
        for cl, var in zip(confidence_levels, var_values):
            axes[2].axvline(x=var, linestyle='--', 
                           label=f'{cl*100}% VaR: {var:.4f}')
        axes[2].set_title('Value at Risk', fontsize=14)
        axes[2].set_xlabel('Returns', fontsize=12)
        axes[2].legend()
        axes[2].grid(True, alpha=0.3)
        
        # Rolling Sharpe
        rolling_sharpe = (pd.Series(returns).rolling(60).mean() / 
                         pd.Series(returns).rolling(60).std() * np.sqrt(252))
        axes[3].plot(rolling_sharpe)
        axes[3].axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        axes[3].set_title('Rolling Sharpe Ratio (60-day)', fontsize=14)
        axes[3].set_ylabel('Sharpe Ratio', fontsize=12)
        axes[3].grid(True, alpha=0.3)
        
        fig.suptitle(title, fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_data_splits(
        self,
        full_df: pd.DataFrame,
        train_end_idx: int,
        val_end_idx: Optional[int] = None,
        title: str = "Stock Data: Train/Validation/Test Splits",
        save_path: Optional[str] = None
    ) -> None:
        """
        Visualize the stock data showing train/validation/test splits.
        
        Args:
            full_df: Complete DataFrame with stock data
            train_end_idx: Index where training data ends
            val_end_idx: Index where validation data ends (optional)
            title: Plot title
            save_path: Path to save the plot
        """
        fig, ax = plt.subplots(figsize=self.figsize)
        
        # Plot full price data
        dates = full_df.index
        prices = full_df['close'].values
        
        ax.plot(dates, prices, 'k-', linewidth=1, alpha=0.8)
        
        # Add split regions
        y_min, y_max = ax.get_ylim()
        
        # Training region
        train_rect = Rectangle((dates[0], y_min), 
                             dates[train_end_idx] - dates[0], 
                             y_max - y_min,
                             alpha=0.2, color='green', label='Training')
        ax.add_patch(train_rect)
        
        # Validation region (if exists)
        if val_end_idx:
            val_rect = Rectangle((dates[train_end_idx], y_min), 
                               dates[val_end_idx] - dates[train_end_idx], 
                               y_max - y_min,
                               alpha=0.2, color='yellow', label='Validation')
            ax.add_patch(val_rect)
            
            # Test region
            test_rect = Rectangle((dates[val_end_idx], y_min), 
                                dates[-1] - dates[val_end_idx], 
                                y_max - y_min,
                                alpha=0.2, color='red', label='Test')
            ax.add_patch(test_rect)
        else:
            # Test region
            test_rect = Rectangle((dates[train_end_idx], y_min), 
                                dates[-1] - dates[train_end_idx], 
                                y_max - y_min,
                                alpha=0.2, color='red', label='Test')
            ax.add_patch(test_rect)
        
        # Labels and formatting
        ax.set_xlabel('Date')
        ax.set_ylabel('Stock Price ($)')
        ax.set_title(title)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Format dates
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        
        # Add split information
        info_text = f"Training: {train_end_idx} days\n"
        if val_end_idx:
            info_text += f"Validation: {val_end_idx - train_end_idx} days\n"
            info_text += f"Test: {len(full_df) - val_end_idx} days"
        else:
            info_text += f"Test: {len(full_df) - train_end_idx} days"
        
        ax.text(0.02, 0.98, info_text, transform=ax.transAxes, 
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_trading_episode(
        self,
        episode_data: Dict[str, List],
        initial_balance: float = 10000,
        title: str = "Trading Episode Analysis",
        save_path: Optional[str] = None
    ) -> None:
        """
        Visualize a single trading episode with actions, rewards, and portfolio.
        
        Args:
            episode_data: Dictionary containing episode data
                - prices: List of stock prices
                - actions: List of actions taken
                - portfolio_values: List of portfolio values
                - rewards: List of rewards
                - positions: List of position sizes
                - dates: List of dates
            initial_balance: Starting balance
            title: Plot title
            save_path: Path to save the plot
        """
        # Extract data
        prices = episode_data['prices']
        actions = episode_data['actions']
        portfolio_values = episode_data['portfolio_values']
        rewards = episode_data['rewards']
        positions = episode_data['positions']
        dates = episode_data['dates']
        
        # Create figure with subplots
        fig, axes = plt.subplots(4, 1, figsize=(self.figsize[0], self.figsize[1] * 1.5), 
                                sharex=True)
        
        # 1. Stock price with actions
        ax1 = axes[0]
        ax1.plot(dates, prices, 'k-', label='Price', linewidth=1)
        
        # Mark buy/sell actions
        buy_mask = np.array(actions) == 2
        sell_mask = np.array(actions) == 0
        
        if any(buy_mask):
            ax1.scatter(np.array(dates)[buy_mask], np.array(prices)[buy_mask], 
                       color='green', marker='^', s=100, label='Buy', zorder=5)
        if any(sell_mask):
            ax1.scatter(np.array(dates)[sell_mask], np.array(prices)[sell_mask], 
                       color='red', marker='v', s=100, label='Sell', zorder=5)
        
        ax1.set_ylabel('Stock Price ($)')
        ax1.set_title('Trading Actions on Stock Price')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Portfolio value
        ax2 = axes[1]
        ax2.plot(dates, portfolio_values, 'b-', linewidth=2)
        ax2.axhline(y=initial_balance, color='gray', linestyle='--', 
                   alpha=0.5, label='Initial Balance')
        ax2.set_ylabel('Portfolio Value ($)')
        ax2.set_title('Portfolio Value Over Time')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. Position size
        ax3 = axes[2]
        ax3.fill_between(dates, 0, positions, alpha=0.5, color='purple')
        ax3.plot(dates, positions, 'purple', linewidth=1)
        ax3.set_ylabel('Shares Held')
        ax3.set_title('Position Size')
        ax3.grid(True, alpha=0.3)
        
        # 4. Rewards
        ax4 = axes[3]
        positive_rewards = [r if r > 0 else 0 for r in rewards]
        negative_rewards = [r if r < 0 else 0 for r in rewards]
        
        ax4.bar(dates, positive_rewards, color='green', alpha=0.6, label='Positive')
        ax4.bar(dates, negative_rewards, color='red', alpha=0.6, label='Negative')
        ax4.set_ylabel('Reward')
        ax4.set_xlabel('Date')
        ax4.set_title('Step Rewards')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        # Format x-axis
        for ax in axes:
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
            ax.xaxis.set_major_locator(mdates.MonthLocator())
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        
        fig.suptitle(title, fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_backtest_results(
        self,
        backtest_data: Dict[str, Any],
        test_df: pd.DataFrame,
        initial_balance: float = 10000,
        window_size: int = 10,
        title: str = "Backtesting Results",
        save_path: Optional[str] = None
    ) -> None:
        """
        Visualize backtesting results with trades on stock chart.
        
        Args:
            backtest_data: Dictionary with backtesting results
            test_df: Test data DataFrame
            initial_balance: Starting balance
            window_size: Window size used in environment
            title: Plot title
            save_path: Path to save the plot
        """
        # Create figure with subplots
        fig, axes = plt.subplots(3, 1, figsize=self.figsize, sharex=True)
        
        # Get data
        dates = backtest_data['dates']
        portfolio_values = backtest_data['portfolio_values']
        positions = backtest_data['positions']
        trades = backtest_data['trades']
        
        # Get stock prices - align with dates array
        prices = test_df['close'].iloc[window_size:window_size + len(dates)].values
        
        # 1. Stock price with trades
        ax1 = axes[0]
        ax1.plot(dates, prices, 'k-', label='Stock Price', linewidth=1)
        
        # Mark trades
        for trade in trades:
            trade_idx = trade['step'] - window_size
            if 0 <= trade_idx < len(dates):
                trade_date = dates[trade_idx]
                trade_price = trade['price']
                
                if trade['action'] == 'buy':
                    ax1.scatter(trade_date, trade_price, color='green', 
                               marker='^', s=100, zorder=5)
                    ax1.annotate(f"Buy\n{trade['shares']}@${trade_price:.2f}", 
                               (trade_date, trade_price), xytext=(10, 10),
                               textcoords='offset points', fontsize=8,
                               bbox=dict(boxstyle='round,pad=0.3', facecolor='green', alpha=0.3))
                else:  # sell
                    ax1.scatter(trade_date, trade_price, color='red', 
                               marker='v', s=100, zorder=5)
                    ax1.annotate(f"Sell\n{trade['shares']}@${trade_price:.2f}", 
                               (trade_date, trade_price), xytext=(10, -20),
                               textcoords='offset points', fontsize=8,
                               bbox=dict(boxstyle='round,pad=0.3', facecolor='red', alpha=0.3))
        
        ax1.set_ylabel('Stock Price ($)')
        ax1.set_title('Stock Price with Trading Signals')
        ax1.grid(True, alpha=0.3)
        
        # 2. Portfolio value vs Buy & Hold
        ax2 = axes[1]
        ax2.plot(dates, portfolio_values, 'b-', label='Agent Portfolio', linewidth=2)
        
        # Calculate buy & hold
        initial_shares = initial_balance / prices[0]
        buy_hold_values = initial_shares * prices
        ax2.plot(dates, buy_hold_values, 'gray', linestyle='--', 
                label='Buy & Hold', linewidth=2)
        
        ax2.axhline(y=initial_balance, color='black', 
                   linestyle=':', alpha=0.5, label='Initial Balance')
        
        ax2.set_ylabel('Portfolio Value ($)')
        ax2.set_title('Portfolio Performance Comparison')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. Position sizing
        ax3 = axes[2]
        ax3.fill_between(dates, 0, positions, alpha=0.5, color='purple')
        ax3.plot(dates, positions, 'purple', linewidth=1)
        ax3.set_ylabel('Shares Held')
        ax3.set_xlabel('Date')
        ax3.set_title('Position Size Over Time')
        ax3.grid(True, alpha=0.3)
        
        # Format x-axis
        for ax in axes:
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
            ax.xaxis.set_major_locator(mdates.MonthLocator())
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        
        # Add performance summary
        final_value = portfolio_values[-1]
        final_return = (final_value - initial_balance) / initial_balance * 100
        buy_hold_return = (buy_hold_values[-1] - initial_balance) / initial_balance * 100
        
        summary_text = f"Agent Return: {final_return:.2f}%\n"
        summary_text += f"Buy & Hold Return: {buy_hold_return:.2f}%\n"
        summary_text += f"Outperformance: {final_return - buy_hold_return:.2f}%\n"
        summary_text += f"Total Trades: {len(trades)}"
        
        ax1.text(0.02, 0.98, summary_text, transform=ax1.transAxes, 
                verticalalignment='top', 
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        fig.suptitle(title, fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()


def create_performance_report(
    results: Dict[str, Any],
    save_dir: Union[str, Path],
    agent_name: str = "RL_Agent"
) -> None:
    """
    Create a complete performance report with multiple visualizations.
    
    Args:
        results: Backtesting results dictionary
        save_dir: Directory to save report
        agent_name: Name of the agent
    """
    save_dir = Path(save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)
    
    visualizer = TradingVisualizer()
    
    # Extract data
    portfolio_values = results.get('results', {}).get('portfolio_values', [])
    actions = results.get('results', {}).get('actions', [])
    trades = results.get('results', {}).get('trades', [])
    dates = results.get('results', {}).get('dates', [])
    
    # 1. Portfolio performance
    if portfolio_values:
        visualizer.plot_portfolio_performance(
            portfolio_values=portfolio_values,
            dates=dates,
            title=f"{agent_name} - Portfolio Performance",
            save_path=save_dir / "portfolio_performance.png"
        )
    
    # 2. Returns distribution
    if len(portfolio_values) > 1:
        returns = list(np.diff(portfolio_values) / portfolio_values[:-1])
        visualizer.plot_returns_distribution(
            returns=returns,
            title=f"{agent_name} - Returns Analysis",
            save_path=save_dir / "returns_distribution.png"
        )
    
    # 3. Action distribution
    if actions:
        visualizer.plot_action_distribution(
            actions=actions,
            title=f"{agent_name} - Trading Behavior",
            save_path=save_dir / "action_distribution.png"
        )
    
    # 4. Risk metrics
    if portfolio_values:
        visualizer.plot_risk_metrics(
            portfolio_values=portfolio_values,
            title=f"{agent_name} - Risk Analysis",
            save_path=save_dir / "risk_metrics.png"
        )
    
    # 5. Interactive dashboard
    dashboard = visualizer.create_interactive_dashboard(
        results=results.get('results', {}),
        save_path=save_dir / "interactive_dashboard.html"
    )
    
    print(f"Performance report saved to: {save_dir}")