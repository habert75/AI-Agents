"""
Performance Metrics for Trading Evaluation

This module provides comprehensive metrics for evaluating trading strategies
and RL agents. It includes both financial metrics and RL-specific metrics.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Union, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class TradeMetrics:
    """Container for trade-level metrics."""
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    average_win: float
    average_loss: float
    profit_factor: float
    largest_win: float
    largest_loss: float
    average_trade_duration: float
    

@dataclass
class PortfolioMetrics:
    """Container for portfolio-level metrics."""
    total_return: float
    annualized_return: float
    volatility: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown: float
    calmar_ratio: float
    beta: float
    alpha: float
    information_ratio: float


class TradingMetrics:
    """
    Calculate comprehensive trading performance metrics.
    
    This class provides methods to calculate various financial metrics
    used to evaluate trading strategies, including:
    - Return metrics
    - Risk metrics
    - Risk-adjusted returns
    - Trade statistics
    """
    
    @staticmethod
    def calculate_returns(
        portfolio_values: Union[List[float], np.ndarray, pd.Series],
        period: str = "daily"
    ) -> np.ndarray:
        """
        Calculate returns from portfolio values.
        
        Args:
            portfolio_values: Time series of portfolio values
            period: Return period ('daily', 'hourly', etc.)
            
        Returns:
            Array of returns
        """
        values = np.array(portfolio_values)
        returns = np.diff(values) / values[:-1]
        return returns
    
    @staticmethod
    def total_return(
        initial_value: float,
        final_value: float
    ) -> float:
        """
        Calculate total return as a percentage.
        
        Args:
            initial_value: Starting portfolio value
            final_value: Ending portfolio value
            
        Returns:
            Total return percentage
        """
        return ((final_value - initial_value) / initial_value) * 100
    
    @staticmethod
    def annualized_return(
        total_return: float,
        num_days: int,
        trading_days_per_year: int = 252
    ) -> float:
        """
        Calculate annualized return.
        
        Args:
            total_return: Total return (as decimal, not percentage)
            num_days: Number of trading days
            trading_days_per_year: Trading days in a year
            
        Returns:
            Annualized return percentage
        """
        if num_days == 0:
            return 0.0
        
        years = num_days / trading_days_per_year
        annualized = ((1 + total_return / 100) ** (1 / years) - 1) * 100
        return annualized
    
    @staticmethod
    def volatility(
        returns: Union[List[float], np.ndarray],
        periods_per_year: int = 252
    ) -> float:
        """
        Calculate annualized volatility (standard deviation).
        
        Args:
            returns: Array of returns
            periods_per_year: Number of periods in a year
            
        Returns:
            Annualized volatility
        """
        if len(returns) < 2:
            return 0.0
        
        return np.std(returns) * np.sqrt(periods_per_year)
    
    @staticmethod
    def sharpe_ratio(
        returns: Union[List[float], np.ndarray],
        risk_free_rate: float = 0.02,
        periods_per_year: int = 252
    ) -> float:
        """
        Calculate Sharpe ratio.
        
        Sharpe ratio = (Mean return - Risk-free rate) / Volatility
        
        Args:
            returns: Array of returns
            risk_free_rate: Annual risk-free rate
            periods_per_year: Number of periods in a year
            
        Returns:
            Sharpe ratio
        """
        if len(returns) < 2:
            return 0.0
        
        mean_return = np.mean(returns) * periods_per_year
        volatility = np.std(returns) * np.sqrt(periods_per_year)
        
        if volatility == 0:
            return 0.0
        
        return (mean_return - risk_free_rate) / volatility
    
    @staticmethod
    def sortino_ratio(
        returns: Union[List[float], np.ndarray],
        risk_free_rate: float = 0.02,
        periods_per_year: int = 252
    ) -> float:
        """
        Calculate Sortino ratio (uses downside deviation).
        
        Args:
            returns: Array of returns
            risk_free_rate: Annual risk-free rate
            periods_per_year: Number of periods in a year
            
        Returns:
            Sortino ratio
        """
        if len(returns) < 2:
            return 0.0
        
        mean_return = np.mean(returns) * periods_per_year
        downside_returns = returns[returns < 0]
        
        if len(downside_returns) == 0:
            return float('inf')  # No downside risk
        
        downside_deviation = np.std(downside_returns) * np.sqrt(periods_per_year)
        
        if downside_deviation == 0:
            return 0.0
        
        return (mean_return - risk_free_rate) / downside_deviation
    
    @staticmethod
    def max_drawdown(
        portfolio_values: Union[List[float], np.ndarray, pd.Series]
    ) -> Tuple[float, int, int]:
        """
        Calculate maximum drawdown and when it occurred.
        
        Args:
            portfolio_values: Time series of portfolio values
            
        Returns:
            Tuple of (max_drawdown_percentage, peak_idx, trough_idx)
        """
        values = np.array(portfolio_values)
        if len(values) < 2:
            return 0.0, 0, 0
        
        # Calculate running maximum
        running_max = np.maximum.accumulate(values)
        
        # Calculate drawdown
        drawdown = (values - running_max) / running_max
        
        # Find maximum drawdown
        max_dd_idx = np.argmin(drawdown)
        max_dd = drawdown[max_dd_idx]
        
        # Find the peak before the maximum drawdown
        peak_idx = np.argmax(values[:max_dd_idx + 1])
        
        return abs(max_dd) * 100, peak_idx, max_dd_idx
    
    @staticmethod
    def calmar_ratio(
        annualized_return: float,
        max_drawdown: float
    ) -> float:
        """
        Calculate Calmar ratio (return / max drawdown).
        
        Args:
            annualized_return: Annualized return percentage
            max_drawdown: Maximum drawdown percentage
            
        Returns:
            Calmar ratio
        """
        if max_drawdown == 0:
            return float('inf') if annualized_return > 0 else 0.0
        
        return annualized_return / max_drawdown
    
    @staticmethod
    def calculate_trade_metrics(trades: List[Dict]) -> TradeMetrics:
        """
        Calculate metrics from trade history.
        
        Args:
            trades: List of trade dictionaries
            
        Returns:
            TradeMetrics object
        """
        if not trades:
            return TradeMetrics(
                total_trades=0, winning_trades=0, losing_trades=0,
                win_rate=0, average_win=0, average_loss=0,
                profit_factor=0, largest_win=0, largest_loss=0,
                average_trade_duration=0
            )
        
        # Separate buys and sells
        buy_trades = [t for t in trades if t['type'] == 'buy']
        sell_trades = [t for t in trades if t['type'] == 'sell']
        
        # Calculate profits for completed trades
        profits = []
        for sell in sell_trades:
            if 'profit' in sell:
                profits.append(sell['profit'])
        
        if not profits:
            return TradeMetrics(
                total_trades=len(trades), winning_trades=0, losing_trades=0,
                win_rate=0, average_win=0, average_loss=0,
                profit_factor=0, largest_win=0, largest_loss=0,
                average_trade_duration=0
            )
        
        profits = np.array(profits)
        winning_trades = profits[profits > 0]
        losing_trades = profits[profits < 0]
        
        # Calculate metrics
        total_trades = len(profits)
        num_winning = len(winning_trades)
        num_losing = len(losing_trades)
        win_rate = num_winning / total_trades if total_trades > 0 else 0
        
        avg_win = np.mean(winning_trades) if num_winning > 0 else 0
        avg_loss = abs(np.mean(losing_trades)) if num_losing > 0 else 0
        
        total_wins = np.sum(winning_trades) if num_winning > 0 else 0
        total_losses = abs(np.sum(losing_trades)) if num_losing > 0 else 0
        profit_factor = total_wins / total_losses if total_losses > 0 else float('inf')
        
        largest_win = np.max(winning_trades) if num_winning > 0 else 0
        largest_loss = abs(np.min(losing_trades)) if num_losing > 0 else 0
        
        return TradeMetrics(
            total_trades=total_trades,
            winning_trades=num_winning,
            losing_trades=num_losing,
            win_rate=win_rate,
            average_win=avg_win,
            average_loss=avg_loss,
            profit_factor=profit_factor,
            largest_win=largest_win,
            largest_loss=largest_loss,
            average_trade_duration=0  # TODO: Calculate from timestamps
        )
    
    @staticmethod
    def calculate_portfolio_metrics(
        portfolio_values: Union[List[float], np.ndarray],
        initial_value: float,
        benchmark_returns: Optional[np.ndarray] = None,
        risk_free_rate: float = 0.02,
        trading_days: int = 252
    ) -> PortfolioMetrics:
        """
        Calculate comprehensive portfolio metrics.
        
        Args:
            portfolio_values: Time series of portfolio values
            initial_value: Starting portfolio value
            benchmark_returns: Benchmark returns for beta/alpha calculation
            risk_free_rate: Annual risk-free rate
            trading_days: Trading days per year
            
        Returns:
            PortfolioMetrics object
        """
        values = np.array(portfolio_values)
        final_value = values[-1]
        num_periods = len(values) - 1
        
        # Calculate returns
        returns = TradingMetrics.calculate_returns(values)
        
        # Basic return metrics
        total_ret = TradingMetrics.total_return(initial_value, final_value)
        annual_ret = TradingMetrics.annualized_return(
            total_ret, num_periods, trading_days
        )
        
        # Risk metrics
        vol = TradingMetrics.volatility(returns, trading_days)
        sharpe = TradingMetrics.sharpe_ratio(returns, risk_free_rate, trading_days)
        sortino = TradingMetrics.sortino_ratio(returns, risk_free_rate, trading_days)
        max_dd, _, _ = TradingMetrics.max_drawdown(values)
        calmar = TradingMetrics.calmar_ratio(annual_ret, max_dd)
        
        # Market-relative metrics (if benchmark provided)
        beta = 0.0
        alpha = 0.0
        info_ratio = 0.0
        
        if benchmark_returns is not None and len(benchmark_returns) == len(returns):
            # Calculate beta
            covariance = np.cov(returns, benchmark_returns)[0, 1]
            benchmark_variance = np.var(benchmark_returns)
            beta = covariance / benchmark_variance if benchmark_variance > 0 else 0
            
            # Calculate alpha (Jensen's alpha)
            benchmark_annual = np.mean(benchmark_returns) * trading_days
            expected_return = risk_free_rate + beta * (benchmark_annual - risk_free_rate)
            alpha = annual_ret / 100 - expected_return
            
            # Information ratio
            tracking_error = np.std(returns - benchmark_returns) * np.sqrt(trading_days)
            excess_return = annual_ret / 100 - benchmark_annual
            info_ratio = excess_return / tracking_error if tracking_error > 0 else 0
        
        return PortfolioMetrics(
            total_return=total_ret,
            annualized_return=annual_ret,
            volatility=vol,
            sharpe_ratio=sharpe,
            sortino_ratio=sortino,
            max_drawdown=max_dd,
            calmar_ratio=calmar,
            beta=beta,
            alpha=alpha,
            information_ratio=info_ratio
        )
    
    @staticmethod
    def print_metrics(
        portfolio_metrics: PortfolioMetrics,
        trade_metrics: Optional[TradeMetrics] = None
    ) -> str:
        """
        Format metrics for display.
        
        Args:
            portfolio_metrics: Portfolio-level metrics
            trade_metrics: Trade-level metrics (optional)
            
        Returns:
            Formatted string
        """
        output = []
        output.append("=" * 50)
        output.append("PORTFOLIO PERFORMANCE METRICS")
        output.append("=" * 50)
        
        output.append("\nReturn Metrics:")
        output.append(f"  Total Return: {portfolio_metrics.total_return:.2f}%")
        output.append(f"  Annualized Return: {portfolio_metrics.annualized_return:.2f}%")
        
        output.append("\nRisk Metrics:")
        output.append(f"  Volatility: {portfolio_metrics.volatility:.2f}%")
        output.append(f"  Max Drawdown: {portfolio_metrics.max_drawdown:.2f}%")
        
        output.append("\nRisk-Adjusted Returns:")
        output.append(f"  Sharpe Ratio: {portfolio_metrics.sharpe_ratio:.3f}")
        output.append(f"  Sortino Ratio: {portfolio_metrics.sortino_ratio:.3f}")
        output.append(f"  Calmar Ratio: {portfolio_metrics.calmar_ratio:.3f}")
        
        if portfolio_metrics.beta != 0 or portfolio_metrics.alpha != 0:
            output.append("\nMarket-Relative Metrics:")
            output.append(f"  Beta: {portfolio_metrics.beta:.3f}")
            output.append(f"  Alpha: {portfolio_metrics.alpha:.3f}%")
            output.append(f"  Information Ratio: {portfolio_metrics.information_ratio:.3f}")
        
        if trade_metrics:
            output.append("\n" + "=" * 50)
            output.append("TRADE STATISTICS")
            output.append("=" * 50)
            
            output.append(f"\nTotal Trades: {trade_metrics.total_trades}")
            output.append(f"Winning Trades: {trade_metrics.winning_trades}")
            output.append(f"Losing Trades: {trade_metrics.losing_trades}")
            output.append(f"Win Rate: {trade_metrics.win_rate:.1%}")
            
            output.append(f"\nAverage Win: ${trade_metrics.average_win:.2f}")
            output.append(f"Average Loss: ${trade_metrics.average_loss:.2f}")
            output.append(f"Profit Factor: {trade_metrics.profit_factor:.2f}")
            
            output.append(f"\nLargest Win: ${trade_metrics.largest_win:.2f}")
            output.append(f"Largest Loss: ${trade_metrics.largest_loss:.2f}")
        
        output.append("\n" + "=" * 50)
        
        return "\n".join(output)