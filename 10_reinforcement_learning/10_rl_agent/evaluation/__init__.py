"""
Evaluation Package for RL Trading Agents

This package provides tools for evaluating and backtesting RL trading agents:
- metrics.py: Comprehensive performance metrics
- backtest.py: Backtesting framework
- visualization.py: Visualization tools
"""

from .metrics import (
    TradingMetrics,
    PortfolioMetrics,
    TradeMetrics
)

from .backtest import (
    Backtester,
    run_backtest
)

from .visualization import (
    TradingVisualizer,
    create_performance_report
)

__all__ = [
    'TradingMetrics',
    'PortfolioMetrics',
    'TradeMetrics',
    'Backtester',
    'run_backtest',
    'TradingVisualizer',
    'create_performance_report'
]