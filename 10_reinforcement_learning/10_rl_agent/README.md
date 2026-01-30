# RL Trading Bot - Lesson 10: AI Agents Course

A complete reinforcement learning trading bot implementation for educational purposes. This project demonstrates how to apply RL algorithms (PPO and DQN) to algorithmic trading with a unified interface for training and evaluation.

## 📋 System Requirements

### Hardware
- **CPU**: 4+ cores recommended for faster training
- **RAM**: 8 GB minimum, 16 GB recommended
- **Storage**: 2 GB free space for models and data
- **GPU**: Optional but speeds up training (CUDA 11.8+ for GPU support)

### Software
- **Python**: 3.9, 3.10, or 3.11
- **Operating System**: Linux, macOS, or Windows
- **Package Manager**: uv (https://github.com/astral-sh/uv)
- **Internet**: Required for downloading market data

### Python Dependencies
- `stable-baselines3`: RL algorithms (PPO, DQN)
- `gymnasium`: RL environment framework
- `yfinance`: Market data downloader
- `pandas`, `numpy`: Data processing
- `matplotlib`: Visualization
- `ta`: Technical indicators

## 🎯 Learning Objectives

- Understand how to frame trading as an RL problem
- Implement custom Gymnasium environments for finance
- Apply state-of-the-art RL algorithms (PPO, DQN)
- Evaluate trading strategies with proper backtesting
- Visualize agent behavior and performance
- Learn about the challenges of RL in financial markets

## 🏗️ Project Structure

```
10_rl_agent/
├── run_training.py      # Unified training interface
├── run_evaluation.py    # Unified evaluation interface
├── environment/         # Trading environment implementation
│   ├── trading_env.py   # Gymnasium-compatible trading environment
│   ├── data_loader.py   # Data loading and preprocessing
│   └── indicators.py    # Technical indicators
├── agents/             # RL agent implementations
│   ├── base_agent.py   # Abstract base class
│   ├── ppo_agent.py    # PPO implementation
│   └── dqn_agent.py    # DQN implementation
├── training/           # Training utilities
│   ├── train.py        # Core training functions
│   └── hyperparams.py  # Hyperparameter configurations
├── evaluation/         # Evaluation and analysis
│   ├── metrics.py      # Performance metrics
│   ├── backtest.py     # Backtesting framework
│   └── visualization.py # Enhanced plotting utilities
├── configs/            # Training configuration files
├── notebooks/          # Educational Jupyter notebooks
├── results/            # All output files
│   ├── training/       # Training results (models, logs)
│   └── evaluation/     # Evaluation results (reports, plots)
├── data/              # Data cache directory
```

## 🚀 Quick Start

### 1. Installation

This project uses `uv` for dependency management. If you don't have `uv` installed, get it from https://github.com/astral-sh/uv

```bash
# Clone the repository
git clone <your-repo-url>
cd 10_rl_agent

# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment and install dependencies
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv sync
```

### 2. Train Your First Model

```bash
# Quick training with PPO on synthetic data
uv run python run_training.py --agent ppo --synthetic --timesteps 50000

# Train DQN on Apple stock
uv run python run_training.py --agent dqn --ticker AAPL --timesteps 100000
```

### 3. Evaluate and Visualize

```bash
# List all your trained models
uv run python run_evaluation.py --list

# Evaluate the latest PPO model with visualizations
uv run python run_evaluation.py --agent ppo

# Show data splits and comprehensive analysis
uv run python run_evaluation.py --agent ppo --show-splits
```

## 📊 Unified Interface

### Results Organization

All outputs are organized in the `results/` directory:

- `results/training/` - Training outputs (models, configs, stats)
  - `results/training/ppo/[timestamp]/` - PPO training runs
  - `results/training/dqn/[timestamp]/` - DQN training runs
- `results/evaluation/` - Evaluation outputs (visualizations, reports)
  - `results/evaluation/ppo_best_[timestamp]/` - Evaluation results

This keeps your project organized and makes it easy to compare different runs.

### Training Models (`run_training.py`)

The unified training script provides a clean interface for all training operations:

```bash
# Basic usage
uv run python run_training.py --agent <ppo|dqn> [options]

# Examples
uv run python run_training.py --agent ppo --synthetic --timesteps 100000
uv run python run_training.py --agent dqn --ticker MSFT --timesteps 200000
uv run python run_training.py --agent ppo --config configs/ppo_synthetic_quick.yaml
```

#### Key Options:

- `--synthetic` - Use synthetic data instead of real stock data
- `--ticker` - Stock ticker for real data (default: AAPL)
- `--timesteps` - Total training timesteps
- `--learning-rate` - Learning rate (auto-set based on agent type)
- `--config` - Use a YAML/JSON configuration file
- `--name` - Custom name for this training run

### Evaluating Models (`run_evaluation.py`)

The unified evaluation script provides comprehensive analysis and visualization:

```bash
# Basic usage
uv run python run_evaluation.py --agent <ppo|dqn> [options]

# Examples
uv run python run_evaluation.py --agent ppo
uv run python run_evaluation.py --agent dqn --model 100000
uv run python run_evaluation.py --model-path results/training/ppo/20250729_150737/ppo_trader_best

uv run python run_evaluation.py --model-path xxxx --ticker AAPL --start --end
```

#### Generated Visualizations:

- **trading_episode.png** - Single episode with actions, rewards, portfolio value
- **backtest_results.png** - Full backtest with trades marked on chart
- **portfolio_performance.png** - Portfolio value over time
- **action_distribution.png** - Distribution of buy/sell/hold actions
- **risk_metrics.png** - Drawdown, VaR, and risk analysis
- **data_splits.png** - Training/validation/test splits

## 🎨 Visualization Examples

### 1. Training Episode Visualization

Shows a single trading episode with:

- Stock price with buy/sell signals
- Portfolio value evolution
- Position sizes
- Step-by-step rewards

### 2. Backtesting Results

Complete backtesting analysis with:

- Stock price chart with all trades marked
- Portfolio value vs buy-and-hold benchmark
- Position sizing over time
- Performance summary

### 3. Risk Analysis

Comprehensive risk metrics including:

- Maximum drawdown periods
- Value at Risk (VaR)
- Volatility analysis
- Rolling Sharpe ratio

## 📈 Complete Workflow Example

### Step 1: Train a Model

```bash
# Train PPO on synthetic data with custom name
uv run python run_training.py --agent ppo --synthetic --timesteps 200000 --name experiment_1
```

Output shows:

- Data configuration and splits
- Environment setup
- Training progress with evaluations
- Model save location in `results/training/`

### Step 2: Monitor Training

The script shows real-time:

- Training steps progress with progress bar
- Episode rewards and moving averages
- Evaluation results (mean reward, return %, win rate)
- Best model updates
- Automatic visualization generation every 100 episodes
- Final save location

Training visualizations are automatically saved:

- `training_progress.png`: Complete training overview with rewards, episode lengths, and metrics
- `reward_distribution.png`: Statistical analysis of episode rewards
- `training_metrics.json`: Raw data for custom analysis
- `training_report.txt`: Comprehensive text summary

### Step 3: Evaluate Performance

```bash
# Evaluate the trained model
uv run python run_evaluation.py --agent ppo --show-splits
```

This generates:

- Complete visualization suite
- Detailed performance report
- Comparison with buy-and-hold
- Risk metrics analysis

### Step 4: Compare Different Checkpoints

```bash
# Compare different training checkpoints
uv run python run_evaluation.py --agent ppo --model 50000
uv run python run_evaluation.py --agent ppo --model 100000
uv run python run_evaluation.py --agent ppo --model best
```

## 🔧 Configuration Files

Create custom training configurations in `configs/`:

```yaml
# configs/my_config.yaml
data:
  source: yahoo
  ticker: TSLA
  start_date: "2020-01-01"
  end_date: "2023-12-31"

environment:
  initial_balance: 50000
  commission: 0.0005
  window_size: 30

agent:
  learning_rate: 0.0001
  # Agent-specific parameters

training:
  total_timesteps: 300000
  eval_freq: 15000
  save_freq: 30000
  eval_episodes: 10
```

Use it with:

```bash
uv run python run_training.py --agent ppo --config configs/my_config.yaml
```

## 📊 Key Components

### Trading Environment

The `TradingEnvironment` implements a Gymnasium-compatible environment:

```python
from environment import TradingEnvironment, StockDataLoader, TechnicalIndicators

# Create environment
env = TradingEnvironment(
    df=df,
    initial_balance=10000,
    commission=0.001,
    window_size=20,
    features=['open', 'high', 'low', 'close', 'volume', 'rsi', 'macd']
)
```

**Features:**

- Observation space: Historical prices + technical indicators + portfolio state
- Action space: Discrete (Sell, Hold, Buy)
- Reward function: Risk-adjusted returns with transaction costs

### RL Agents

#### PPO (Proximal Policy Optimization)

- On-policy algorithm
- Stable training
- Good for beginners

#### DQN (Deep Q-Network)

- Off-policy algorithm
- Experience replay
- Sample efficient

### Technical Indicators

Automatically calculated indicators:

- Moving averages (SMA, EMA)
- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)
- Bollinger Bands
- ATR (Average True Range)
- Volume indicators

## 📈 Performance Metrics

### Portfolio Metrics

- Total return
- Annualized return
- Sharpe ratio
- Sortino ratio
- Maximum drawdown
- Calmar ratio

### Trading Metrics

- Win rate
- Profit factor
- Average win/loss
- Total trades
- Trade frequency

### Risk Metrics

- Value at Risk (VaR)
- Conditional VaR
- Volatility
- Downside deviation

## 🚨 Important Notes

1. **Educational Purpose**: This is for learning RL concepts, not real trading
2. **No Financial Advice**: Do not use for actual investment decisions
3. **Backtesting Limitations**: Past performance doesn't predict future results
4. **Market Complexity**: Real markets have many more factors

## 🐛 Troubleshooting

### Common Issues

1. **Memory Issues**: Reduce batch size or training timesteps
2. **Poor Performance**: Try different hyperparameters or more training
3. **Import Errors**: Make sure you're using `uv run` or activated venv
4. **Slow Training**: Use synthetic data for faster experiments

### Tips for Better Results

- Start with synthetic data to test your setup
- Use appropriate learning rates (PPO: 3e-4, DQN: 1e-4)
- Monitor action distribution (avoid always holding)
- Train for sufficient timesteps (100k+ for real learning)
- Evaluate on different time periods

## 🎓 Educational Resources

### Jupyter Notebooks

1. **01_environment_demo.ipynb** - Understanding the trading environment
2. **02_training_process.ipynb** - Step-by-step training walkthrough
3. **03_results_analysis.ipynb** - Analyzing agent performance

### Key Concepts Covered

- Observation space design
- Reward engineering
- Handling non-stationary data
- Dealing with transaction costs
- Risk-adjusted returns

## 🚀 Advanced Usage

### Multi-Stock Training

```bash
# Train on multiple stocks sequentially
for ticker in AAPL MSFT GOOGL; do
    uv run python run_training.py --agent ppo --ticker $ticker --name ${ticker}_experiment
done
```

### Hyperparameter Search

```bash
# Test different learning rates
for lr in 0.0001 0.0003 0.001; do
    uv run python run_training.py --agent ppo --synthetic --learning-rate $lr --name lr_${lr}
done
```

### Custom Features

Modify `environment/trading_env.py` to add custom features:

- Sentiment indicators
- Market microstructure
- Cross-asset correlations
- Economic indicators
