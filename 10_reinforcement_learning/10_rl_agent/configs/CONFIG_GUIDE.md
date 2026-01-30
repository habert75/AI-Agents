# Configuration Guide for RL Trading Bot

## Overview

Configuration files can be shared between PPO and DQN agents for most settings, but each agent has specific parameters that only apply to its algorithm.

## Configuration Structure

All configs have four main sections:

```yaml
data:          # Data source configuration (SAME for both agents)
environment:   # Trading environment settings (SAME for both agents)  
agent:         # Algorithm-specific parameters (DIFFERENT)
training:      # Training process settings (SAME for both agents)
```

## Common Sections (Same for PPO and DQN)

### Data Section
```yaml
data:
  # For synthetic data
  source: synthetic
  num_days: 1000
  volatility: 0.02
  drift: 0.0001
  seed: 42
  
  # For real data
  source: yahoo
  ticker: AAPL
  start_date: "2020-01-01"
  end_date: "2023-12-31"
```

### Environment Section
```yaml
environment:
  initial_balance: 10000      # Starting capital
  commission: 0.001           # Transaction cost (0.1%)
  window_size: 20             # Historical window for observations
  max_position_size: 1.0      # Maximum position as fraction of portfolio
```

### Training Section
```yaml
training:
  total_timesteps: 100000     # Total training steps
  eval_freq: 10000            # Evaluate every N steps
  save_freq: 20000            # Save model every N steps
  eval_episodes: 5            # Episodes for evaluation
```

## Agent-Specific Parameters

### PPO Agent Parameters
```yaml
agent:
  learning_rate: 0.0003       # Learning rate (3e-4)
  n_steps: 2048               # Steps before update
  batch_size: 64              # Minibatch size
  n_epochs: 10                # Epochs per update
  gamma: 0.99                 # Discount factor
  gae_lambda: 0.95            # GAE parameter
  clip_range: 0.2             # PPO clipping
  ent_coef: 0.01              # Entropy coefficient
```

### DQN Agent Parameters
```yaml
agent:
  learning_rate: 0.0001       # Learning rate (1e-4)
  buffer_size: 1000000        # Replay buffer size
  learning_starts: 50000      # Steps before learning
  batch_size: 32              # Batch size for learning
  tau: 1.0                    # Target network update
  gamma: 0.99                 # Discount factor
  exploration_fraction: 0.1   # Fraction of training for exploration
  exploration_initial_eps: 1.0 # Initial exploration
  exploration_final_eps: 0.05  # Final exploration
```

## Creating Universal Configs

You can create configs that work for both agents by including all parameters:

```yaml
# universal_config.yaml
data:
  source: synthetic
  num_days: 1000
  volatility: 0.02
  drift: 0.0001
  seed: 42

environment:
  initial_balance: 10000
  commission: 0.001
  window_size: 20
  max_position_size: 1.0

agent:
  # Common parameters
  learning_rate: 0.0003      # PPO will use this
  batch_size: 64             # Both can use this
  gamma: 0.99                # Both use this
  
  # PPO-specific (ignored by DQN)
  n_steps: 2048
  n_epochs: 10
  gae_lambda: 0.95
  clip_range: 0.2
  ent_coef: 0.01
  
  # DQN-specific (ignored by PPO)
  buffer_size: 1000000
  learning_starts: 50000
  tau: 1.0
  exploration_fraction: 0.1
  exploration_initial_eps: 1.0
  exploration_final_eps: 0.05

training:
  total_timesteps: 100000
  eval_freq: 10000
  save_freq: 20000
  eval_episodes: 5
```

## Best Practices

### 1. Separate Configs (Recommended)
Create separate configs for each agent type for clarity:
- `configs/ppo_default.yaml`
- `configs/dqn_default.yaml`

### 2. Shared Base Config
Create a base config with common settings:
```yaml
# configs/base.yaml
data:
  source: synthetic
  num_days: 1000

environment:
  initial_balance: 10000
  commission: 0.001
  window_size: 20

training:
  total_timesteps: 100000
  eval_freq: 10000
```

Then agent-specific configs that build on it:
```yaml
# configs/ppo_extends_base.yaml
# Include all from base.yaml plus:
agent:
  learning_rate: 0.0003
  # ... PPO specific params
```

### 3. Parameter Guidelines

#### Learning Rate
- PPO: 3e-4 (0.0003) is a good default
- DQN: 1e-4 (0.0001) is typically better

#### Batch Size
- PPO: 64-128 for stable learning
- DQN: 32 is standard

#### Exploration (DQN only)
- Start with high exploration (1.0)
- Decay to low exploration (0.05)
- Use 10-20% of training for decay

#### Buffer Size (DQN only)
- Larger is generally better (1M+)
- Limited by memory

## Examples

### Quick Test Config (Both Agents)
```yaml
# configs/quick_test.yaml
data:
  source: synthetic
  num_days: 500
  seed: 42

environment:
  initial_balance: 10000
  commission: 0.001
  window_size: 20

agent:
  learning_rate: 0.0003
  batch_size: 64
  gamma: 0.99

training:
  total_timesteps: 10000
  eval_freq: 5000
  save_freq: 10000
  eval_episodes: 3
```

### Production PPO Config
```yaml
# configs/ppo_production.yaml
data:
  source: yahoo
  ticker: SPY
  start_date: "2018-01-01"
  end_date: "2023-12-31"

environment:
  initial_balance: 100000
  commission: 0.0005
  window_size: 30

agent:
  learning_rate: 0.0001
  n_steps: 2048
  batch_size: 128
  n_epochs: 10
  gamma: 0.99
  gae_lambda: 0.95
  clip_range: 0.2
  ent_coef: 0.001

training:
  total_timesteps: 1000000
  eval_freq: 50000
  save_freq: 100000
  eval_episodes: 10
```

## Using Configs

### With Specific Agent
```bash
# PPO will use all common params + PPO-specific ones
uv run python run_training.py --agent ppo --config configs/universal_config.yaml

# DQN will use all common params + DQN-specific ones  
uv run python run_training.py --agent dqn --config configs/universal_config.yaml
```

### Override Config Values
Command-line arguments override config values:
```bash
# Use config but override learning rate
uv run python run_training.py --agent ppo --config configs/ppo_default.yaml --learning-rate 0.001
```

## Summary

- **Data, Environment, Training sections**: Same for both agents
- **Agent section**: Different parameters for each algorithm
- Unused parameters are safely ignored
- You CAN use the same config file for both agents
- For clarity, separate configs are recommended
- Command-line args override config values