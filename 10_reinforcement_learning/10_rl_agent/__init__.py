"""
RL Trading Bot - Reinforcement Learning for Financial Trading

This package provides a complete implementation of RL agents for algorithmic trading,
designed for educational purposes in the AI Agents course.
"""

__version__ = "0.1.0"

# Import main components for easier access
from environment import TradingEnvironment, StockDataLoader, TechnicalIndicators
from agents import create_ppo_agent, create_dqn_agent, BaseAgent
from evaluation import Backtester, TradingMetrics, run_backtest

__all__ = [
    "TradingEnvironment",
    "StockDataLoader", 
    "TechnicalIndicators",
    "create_ppo_agent",
    "create_dqn_agent",
    "BaseAgent",
    "Backtester",
    "TradingMetrics",
    "run_backtest"
]