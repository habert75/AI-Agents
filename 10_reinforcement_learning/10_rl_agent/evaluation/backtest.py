"""
Backtesting Framework for RL Trading Agents

This module provides a comprehensive backtesting framework for evaluating
trained RL agents on historical data. It simulates realistic trading
conditions and generates detailed performance reports.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Union, Any
from pathlib import Path
import json
from datetime import datetime
from tqdm import tqdm

try:
    from ..environment import TradingEnvironment, StockDataLoader, TechnicalIndicators
    from ..agents import BaseAgent
except ImportError:
    # Fallback for direct script execution
    import sys
    from pathlib import Path
    sys.path.append(str(Path(__file__).parent.parent))
    from environment import TradingEnvironment, StockDataLoader, TechnicalIndicators
    from agents import BaseAgent
from .metrics import TradingMetrics, PortfolioMetrics, TradeMetrics


class Backtester:
    """
    Backtesting engine for RL trading agents.

    Features:
    - Realistic trading simulation
    - Multiple evaluation modes
    - Detailed performance tracking
    - Comparison with benchmarks
    - Transaction cost modeling
    """

    def __init__(
        self,
        agent: BaseAgent,
        test_data: pd.DataFrame,
        initial_balance: float = 10000,
        commission: float = 0.001,
        slippage: float = 0.0005,
        features: Optional[List[str]] = None,
        window_size: int = 10,
    ):
        """
        Initialize backtester.

        Args:
            agent: Trained RL agent
            test_data: DataFrame with test data
            initial_balance: Starting capital
            commission: Transaction cost percentage
            slippage: Slippage percentage
            features: List of features to use
            window_size: Window size for observations
        """
        self.agent = agent
        self.test_data = test_data
        self.initial_balance = initial_balance
        self.commission = commission
        self.slippage = slippage

        # Create environment for backtesting
        self.env = TradingEnvironment(
            df=test_data,
            initial_balance=initial_balance,
            commission=commission,
            features=features or self._get_default_features(),
            window_size=window_size,
            render_mode=None,
        )

        # Results storage
        self.results = {
            "portfolio_values": [],
            "positions": [],
            "trades": [],
            "actions": [],
            "rewards": [],
            "dates": [],
        }

    def _get_default_features(self) -> List[str]:
        """Get default features based on available columns."""
        all_features = [
            "open",
            "high",
            "low",
            "close",
            "volume",
            "returns",
            "sma_20",
            "sma_50",
            "rsi",
            "macd",
            "bb_position",
            "atr",
            "volume_ratio",
        ]
        return [f for f in all_features if f in self.test_data.columns]

    def run(
        self, episodes: int = 1, deterministic: bool = True, verbose: bool = True
    ) -> Dict[str, Any]:
        """
        Run backtesting simulation.

        Args:
            episodes: Number of episodes to run
            deterministic: Use deterministic policy
            verbose: Show progress

        Returns:
            Dictionary with backtesting results
        """
        # Set agent to evaluation mode
        self.agent.set_training_mode(False)

        all_results = []

        # Progress bar
        iterator = (
            tqdm(range(episodes), desc="Backtesting") if verbose else range(episodes)
        )

        for episode in iterator:
            # Reset environment
            obs, info = self.env.reset()

            # Episode tracking
            episode_data = {
                "portfolio_values": [self.initial_balance],
                "positions": [0],
                "trades": [],
                "actions": [],
                "rewards": [],
                "dates": [info["date"]],
            }

            done = False
            truncated = False

            while not (done or truncated):
                # Get action from agent
                action, action_info = self.agent.predict(
                    obs, deterministic=deterministic
                )

                # Apply slippage to simulate realistic execution
                if action != 1 and self.slippage > 0:  # Not hold
                    self._apply_slippage()

                # Step environment
                obs, reward, done, truncated, info = self.env.step(action)

                # Record data
                episode_data["portfolio_values"].append(info["portfolio_value"])
                episode_data["positions"].append(info["shares_held"])
                episode_data["actions"].append(action)
                episode_data["rewards"].append(reward)
                episode_data["dates"].append(info["date"])

                # Record trades
                if (
                    self.env.trades
                    and self.env.trades[-1]["step"] == info["current_step"]
                ):
                    episode_data["trades"].append(self.env.trades[-1])

            all_results.append(episode_data)

        # Aggregate results
        self.results = self._aggregate_results(all_results)

        # Calculate metrics
        metrics = self._calculate_metrics()

        # Add benchmark comparison
        benchmark_metrics = self._calculate_benchmark_metrics()

        return {
            "metrics": metrics,
            "benchmark": benchmark_metrics,
            "results": self.results,
            "summary": self._generate_summary(metrics, benchmark_metrics),
        }

    def _apply_slippage(self) -> None:
        """Apply slippage to current price."""
        # Slippage is already handled in the environment
        # This is a placeholder for more sophisticated slippage models
        pass

    def _aggregate_results(self, all_results: List[Dict]) -> Dict[str, Any]:
        """Aggregate results from multiple episodes."""
        if len(all_results) == 1:
            return all_results[0]

        # For multiple episodes, average the results
        aggregated = {
            "portfolio_values": [],
            "positions": [],
            "trades": [],
            "actions": [],
            "rewards": [],
            "dates": all_results[0]["dates"],  # Same for all episodes
        }

        # Average numerical values
        num_steps = len(all_results[0]["portfolio_values"])
        for i in range(num_steps):
            portfolio_values = [r["portfolio_values"][i] for r in all_results]
            positions = [
                r["positions"][i] for r in all_results if i < len(r["positions"])
            ]

            aggregated["portfolio_values"].append(np.mean(portfolio_values))
            aggregated["positions"].append(np.mean(positions) if positions else 0)

        # Combine trades from all episodes
        for result in all_results:
            aggregated["trades"].extend(result["trades"])

        # Most common action at each step
        for i in range(len(all_results[0]["actions"])):
            actions = [r["actions"][i] for r in all_results if i < len(r["actions"])]
            if actions:
                aggregated["actions"].append(int(np.median(actions)))

        # Average rewards
        for i in range(len(all_results[0]["rewards"])):
            rewards = [r["rewards"][i] for r in all_results if i < len(r["rewards"])]
            if rewards:
                aggregated["rewards"].append(np.mean(rewards))

        return aggregated

    def _calculate_metrics(self) -> Dict[str, Any]:
        """Calculate comprehensive performance metrics."""
        # Portfolio metrics
        portfolio_metrics = TradingMetrics.calculate_portfolio_metrics(
            portfolio_values=self.results["portfolio_values"],
            initial_value=self.initial_balance,
            trading_days=252,
        )

        # Trade metrics
        trade_metrics = TradingMetrics.calculate_trade_metrics(self.results["trades"])

        # Additional metrics
        final_value = self.results["portfolio_values"][-1]
        total_return_pct = (
            (final_value - self.initial_balance) / self.initial_balance
        ) * 100

        # Action distribution
        actions = np.array(self.results["actions"])
        action_counts = np.bincount(actions, minlength=3)
        action_distribution = action_counts / len(actions)

        return {
            "portfolio": portfolio_metrics,
            "trades": trade_metrics,
            "final_value": final_value,
            "total_return_pct": total_return_pct,
            "action_distribution": {
                "sell": action_distribution[0],
                "hold": action_distribution[1],
                "buy": action_distribution[2],
            },
            "total_reward": sum(self.results["rewards"]),
        }

    def _calculate_benchmark_metrics(self) -> Dict[str, Any]:
        """Calculate buy-and-hold benchmark metrics."""
        # Buy and hold strategy
        initial_price = self.test_data["close"].iloc[self.env.window_size]
        final_price = self.test_data["close"].iloc[-1]

        # Calculate shares that could be bought initially
        shares = (self.initial_balance * (1 - self.commission)) / initial_price

        # Final value
        final_value = shares * final_price

        # Portfolio values for buy and hold
        prices = self.test_data["close"].iloc[self.env.window_size :].values
        portfolio_values = shares * prices

        # Calculate metrics
        benchmark_metrics = TradingMetrics.calculate_portfolio_metrics(
            portfolio_values=portfolio_values,
            initial_value=self.initial_balance,
            trading_days=252,
        )

        return {
            "portfolio": benchmark_metrics,
            "final_value": final_value,
            "total_return_pct": (
                (final_value - self.initial_balance) / self.initial_balance
            )
            * 100,
        }

    def _generate_summary(
        self, agent_metrics: Dict[str, Any], benchmark_metrics: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate performance summary."""
        # Compare agent vs benchmark
        agent_return = agent_metrics["total_return_pct"]
        benchmark_return = benchmark_metrics["total_return_pct"]

        outperformance = agent_return - benchmark_return

        summary = {
            "agent_return": agent_return,
            "benchmark_return": benchmark_return,
            "outperformance": outperformance,
            "agent_sharpe": agent_metrics["portfolio"].sharpe_ratio,
            "benchmark_sharpe": benchmark_metrics["portfolio"].sharpe_ratio,
            "agent_max_drawdown": agent_metrics["portfolio"].max_drawdown,
            "benchmark_max_drawdown": benchmark_metrics["portfolio"].max_drawdown,
            "total_trades": agent_metrics["trades"].total_trades,
            "win_rate": agent_metrics["trades"].win_rate,
            "profit_factor": agent_metrics["trades"].profit_factor,
        }

        return summary

    def save_results(self, save_path: Union[str, Path]) -> None:
        """
        Save backtesting results to file.

        Args:
            save_path: Path to save results
        """
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)

        # Prepare data for JSON serialization
        results_data = {
            "config": {
                "initial_balance": self.initial_balance,
                "commission": self.commission,
                "slippage": self.slippage,
                "test_period": {
                    "start": str(self.test_data.index[0]),
                    "end": str(self.test_data.index[-1]),
                    "days": len(self.test_data),
                },
            },
            "results": {
                "portfolio_values": self.results["portfolio_values"],
                "final_value": self.results["portfolio_values"][-1],
                "total_trades": len(self.results["trades"]),
                "dates": [str(d) for d in self.results["dates"]],
            },
            "timestamp": datetime.now().isoformat(),
        }

        with open(save_path, "w") as f:
            json.dump(results_data, f, indent=2)

    def generate_report(self) -> str:
        """
        Generate a detailed backtesting report.

        Returns:
            Formatted report string
        """
        if not self.results["portfolio_values"]:
            return "No backtesting results available. Run backtest first."

        # Calculate metrics
        metrics = self._calculate_metrics()
        benchmark = self._calculate_benchmark_metrics()
        summary = self._generate_summary(metrics, benchmark)

        # Format report
        report = []
        report.append("=" * 70)
        report.append("BACKTESTING REPORT")
        report.append("=" * 70)

        # Test period
        report.append(
            f"\nTest Period: {self.results['dates'][0]} to {self.results['dates'][-1]}"
        )
        report.append(f"Trading Days: {len(self.results['dates'])}")
        report.append(f"Initial Balance: ${self.initial_balance:,.2f}")

        # Performance comparison
        report.append("\n" + "-" * 50)
        report.append("PERFORMANCE COMPARISON")
        report.append("-" * 50)

        report.append("\n{:<20} {:>15} {:>15}".format("Metric", "Agent", "Buy & Hold"))
        report.append("-" * 50)

        # Returns
        report.append(
            "{:<20} {:>15.2f}% {:>15.2f}%".format(
                "Total Return", summary["agent_return"], summary["benchmark_return"]
            )
        )

        report.append(
            "{:<20} {:>15.2f}% {:>15}".format(
                "Outperformance", summary["outperformance"], "-"
            )
        )

        # Risk metrics
        report.append(
            "{:<20} {:>15.3f} {:>15.3f}".format(
                "Sharpe Ratio", summary["agent_sharpe"], summary["benchmark_sharpe"]
            )
        )

        report.append(
            "{:<20} {:>15.2f}% {:>15.2f}%".format(
                "Max Drawdown",
                summary["agent_max_drawdown"],
                summary["benchmark_max_drawdown"],
            )
        )

        # Trading statistics
        report.append("\n" + "-" * 50)
        report.append("TRADING STATISTICS")
        report.append("-" * 50)

        report.append(f"Total Trades: {summary['total_trades']}")
        report.append(f"Win Rate: {summary['win_rate']:.1%}")
        report.append(f"Profit Factor: {summary['profit_factor']:.2f}")

        # Action distribution
        action_dist = metrics["action_distribution"]
        report.append(f"\nAction Distribution:")
        report.append(f"  Buy:  {action_dist['buy']:.1%}")
        report.append(f"  Hold: {action_dist['hold']:.1%}")
        report.append(f"  Sell: {action_dist['sell']:.1%}")

        # Portfolio metrics
        report.append(
            "\n" + TradingMetrics.print_metrics(metrics["portfolio"], metrics["trades"])
        )

        report.append("\n" + "=" * 70)

        return "\n".join(report)


def run_backtest(
    agent_path: Union[str, Path],
    test_data: pd.DataFrame,
    config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Convenience function to run a backtest.

    Args:
        agent_path: Path to saved agent
        test_data: Test data DataFrame
        config: Optional configuration

    Returns:
        Backtesting results
    """
    try:
        from ..agents import PPOTradingAgent, DQNTradingAgent
    except ImportError:
        # Fallback for direct script execution
        import sys
        from pathlib import Path
        sys.path.append(str(Path(__file__).parent.parent))
        from agents import PPOTradingAgent, DQNTradingAgent

    # Default config
    default_config = {
        "initial_balance": 10000,
        "commission": 0.001,
        "slippage": 0.0005,
        "episodes": 1,
        "deterministic": True,
    }

    if config:
        default_config.update(config)

    # Determine agent type from path
    agent_path = Path(agent_path)
    if "ppo" in str(agent_path).lower():
        agent = PPOTradingAgent(env=None, name="backtest_agent")
    else:
        agent = DQNTradingAgent(env=None, name="backtest_agent")

    # Load agent
    agent.load(agent_path)

    # Create backtester
    backtester = Backtester(
        agent=agent,
        test_data=test_data,
        initial_balance=default_config["initial_balance"],
        commission=default_config["commission"],
        slippage=default_config["slippage"],
    )

    # Run backtest
    results = backtester.run(
        episodes=default_config["episodes"],
        deterministic=default_config["deterministic"],
    )

    # Print report
    print(backtester.generate_report())

    return results
