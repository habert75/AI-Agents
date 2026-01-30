#!/usr/bin/env python
"""
Unified script for training RL trading models.
This script provides a clean interface for training PPO and DQN agents.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

import argparse
import json
import yaml
from datetime import datetime
import warnings

warnings.filterwarnings("ignore")

from training.train import prepare_data, create_environment, train_agent, load_config


def list_training_configs():
    """List available training configurations."""
    configs_dir = Path("configs")

    print("\n" + "=" * 70)
    print("AVAILABLE TRAINING CONFIGURATIONS")
    print("=" * 70)

    if configs_dir.exists():
        config_files = (
            list(configs_dir.glob("*.yaml"))
            + list(configs_dir.glob("*.yml"))
            + list(configs_dir.glob("*.json"))
        )

        if config_files:
            print("\nFound configuration files:")
            for config_file in sorted(config_files):
                print(f"  - {config_file}")

                # Try to load and show basic info
                try:
                    with open(config_file, "r") as f:
                        if config_file.suffix in [".yaml", ".yml"]:
                            config = yaml.safe_load(f)
                        else:
                            config = json.load(f)

                    data_info = config.get("data", {})
                    if data_info.get("source") == "synthetic":
                        print(
                            f"    Data: Synthetic ({data_info.get('num_days', 1000)} days)"
                        )
                    else:
                        print(
                            f"    Data: {data_info.get('ticker', 'Unknown')} "
                            f"({data_info.get('start_date', 'N/A')} to {data_info.get('end_date', 'N/A')})"
                        )

                    training_info = config.get("training", {})
                    print(
                        f"    Timesteps: {training_info.get('total_timesteps', 'N/A')}"
                    )
                except Exception as e:
                    print(f"    (Could not read config: {e})")
        else:
            print("\nNo configuration files found in configs/")
    else:
        print("\nNo configs/ directory found")

    print("\nYou can create a new config file or use command-line parameters.")
    print("=" * 70)


def create_default_config(args):
    """Create default configuration from command-line arguments."""
    return {
        "data": {
            "source": "synthetic" if args.synthetic else "yahoo",
            "ticker": args.ticker,
            "start_date": args.start_date,
            "end_date": args.end_date,
            "num_days": args.num_days if args.synthetic else None,
            "volatility": args.volatility if args.synthetic else None,
            "drift": args.drift if args.synthetic else None,
            "seed": args.seed,
        },
        "environment": {
            "initial_balance": args.initial_balance,
            "commission": args.commission,
            "window_size": args.window_size,
            "max_position_size": 1.0,
        },
        "agent": {"learning_rate": args.learning_rate},
        "training": {
            "total_timesteps": args.timesteps,
            "eval_freq": args.eval_freq,
            "save_freq": args.save_freq,
            "eval_episodes": args.eval_episodes,
        },
    }


def print_training_summary(config, save_dir):
    """Print a summary of the training configuration."""
    print("\n" + "=" * 70)
    print("TRAINING CONFIGURATION SUMMARY")
    print("=" * 70)

    # Data configuration
    data_config = config.get("data", {})
    print("\nData Configuration:")
    if data_config.get("source") == "synthetic":
        print(f"  Source: Synthetic")
        print(f"  Days: {data_config.get('num_days', 1000)}")
        print(f"  Volatility: {data_config.get('volatility', 0.02)}")
        print(f"  Drift: {data_config.get('drift', 0.0001)}")
    else:
        print(f"  Source: Yahoo Finance")
        print(f"  Ticker: {data_config.get('ticker', 'SPY')}")
        print(
            f"  Full Date Range: {data_config.get('start_date')} to {data_config.get('end_date')}"
        )
        print(f"  ⚠️  Training will use only 70% of this data (exact dates shown below)")

    # Environment configuration
    env_config = config.get("environment", {})
    print("\nEnvironment Configuration:")
    print(f"  Initial Balance: ${env_config.get('initial_balance', 10000):,}")
    print(f"  Commission: {env_config.get('commission', 0.001)*100:.1f}%")
    print(f"  Window Size: {env_config.get('window_size', 20)}")

    # Agent configuration
    agent_config = config.get("agent", {})
    print("\nAgent Configuration:")
    print(f"  Learning Rate: {agent_config.get('learning_rate', 3e-4)}")

    # Training configuration
    training_config = config.get("training", {})
    print("\nTraining Configuration:")
    print(f"  Total Timesteps: {training_config.get('total_timesteps', 100000):,}")
    print(f"  Evaluation Frequency: {training_config.get('eval_freq', 10000):,}")
    print(f"  Save Frequency: {training_config.get('save_freq', 20000):,}")
    print(f"  Evaluation Episodes: {training_config.get('eval_episodes', 5)}")

    print(f"\nModel Save Directory: {save_dir}")
    print("=" * 70)


def main():
    parser = argparse.ArgumentParser(
        description="Train RL agents for stock trading",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List available configurations
  python run_training.py --list-configs

  # Train PPO on synthetic data
  python run_training.py --agent ppo --synthetic
  
  # Train DQN on Apple stock
  python run_training.py --agent dqn --ticker AAPL
  
  # Train with more timesteps
  python run_training.py --agent ppo --timesteps 500000
  
  # Train with custom configuration file
  python run_training.py --agent ppo --config configs/my_config.yaml
  
  # Quick test with minimal timesteps
  python run_training.py --agent ppo --synthetic --timesteps 10000
        """,
    )

    # Mode selection
    parser.add_argument(
        "--list-configs",
        action="store_true",
        help="List available training configurations",
    )

    # Agent selection
    parser.add_argument(
        "--agent", type=str, choices=["ppo", "dqn"], help="Agent type to train"
    )

    # Configuration
    parser.add_argument(
        "--config", type=str, help="Path to configuration file (YAML or JSON)"
    )

    # Data parameters
    data_group = parser.add_argument_group("Data Parameters")
    data_group.add_argument(
        "--synthetic",
        action="store_true",
        help="Use synthetic data instead of real stock data",
    )
    data_group.add_argument(
        "--ticker",
        type=str,
        default="AAPL",
        help="Stock ticker for real data (default: AAPL)",
    )
    data_group.add_argument(
        "--start-date",
        type=str,
        default="2020-01-01",
        help="Start date for real data (YYYY-MM-DD)",
    )
    data_group.add_argument(
        "--end-date",
        type=str,
        default="2023-12-31",
        help="End date for real data (YYYY-MM-DD)",
    )
    data_group.add_argument(
        "--num-days", type=int, default=1000, help="Number of days for synthetic data"
    )
    data_group.add_argument(
        "--volatility", type=float, default=0.02, help="Volatility for synthetic data"
    )
    data_group.add_argument(
        "--drift", type=float, default=0.0001, help="Drift for synthetic data"
    )
    data_group.add_argument(
        "--seed", type=int, default=42, help="Random seed for reproducibility"
    )

    # Environment parameters
    env_group = parser.add_argument_group("Environment Parameters")
    env_group.add_argument(
        "--initial-balance", type=float, default=10000, help="Initial trading balance"
    )
    env_group.add_argument(
        "--commission",
        type=float,
        default=0.001,
        help="Trading commission (as fraction)",
    )
    env_group.add_argument(
        "--window-size", type=int, default=20, help="Observation window size"
    )

    # Training parameters
    train_group = parser.add_argument_group("Training Parameters")
    train_group.add_argument(
        "--timesteps", type=int, default=100000, help="Total training timesteps"
    )
    train_group.add_argument(
        "--learning-rate",
        type=float,
        help="Learning rate (default: 3e-4 for PPO, 1e-4 for DQN)",
    )
    train_group.add_argument(
        "--eval-freq", type=int, default=10000, help="Evaluation frequency"
    )
    train_group.add_argument(
        "--save-freq", type=int, default=20000, help="Model save frequency"
    )
    train_group.add_argument(
        "--eval-episodes", type=int, default=5, help="Number of evaluation episodes"
    )

    # Output parameters
    parser.add_argument(
        "--save-dir",
        type=str,
        default="results/training",
        help="Directory to save training results",
    )
    parser.add_argument("--name", type=str, help="Custom name for this training run")

    args = parser.parse_args()

    # List configs if requested
    if args.list_configs:
        list_training_configs()
        return

    # Check if agent is specified
    if not args.agent:
        print("Error: --agent must be specified for training")
        parser.print_help()
        return

    # Load or create configuration
    if args.config:
        print(f"Loading configuration from {args.config}")
        config = load_config(args.config)
    else:
        # Set default learning rate based on agent type
        if args.learning_rate is None:
            args.learning_rate = 3e-4 if args.agent == "ppo" else 1e-4

        config = create_default_config(args)

    # Create save directory
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if args.name:
        dir_name = f"{timestamp}_{args.name}"
    else:
        dir_name = timestamp

    save_dir = Path(args.save_dir) / args.agent / dir_name
    save_dir.mkdir(parents=True, exist_ok=True)

    # Save initial configuration (will update with date info later)
    config_path = save_dir / "config.json"
    with open(config_path, "w") as f:
        json.dump(config, f, indent=2)

    # Print training summary
    print_training_summary(config, save_dir)

    # Prepare data
    print("\nPreparing data...")
    df = prepare_data(config)
    print(f"Data shape: {df.shape}")
    print(f"Date range: {df.index[0]} to {df.index[-1]}")

    # Split data
    from environment import StockDataLoader

    loader = StockDataLoader()
    train_df, val_df, test_df = loader.prepare_data_for_training(df)

    print(f"\nData splits:")
    print(f"  Training: {len(train_df)} days ({len(train_df)/len(df)*100:.1f}%)")
    print(
        f"    Date range: {train_df.index[0].strftime('%Y-%m-%d')} to {train_df.index[-1].strftime('%Y-%m-%d')}"
    )
    print(f"  Validation: {len(val_df)} days ({len(val_df)/len(df)*100:.1f}%)")
    print(
        f"    Date range: {val_df.index[0].strftime('%Y-%m-%d')} to {val_df.index[-1].strftime('%Y-%m-%d')}"
    )
    print(f"  Test: {len(test_df)} days ({len(test_df)/len(df)*100:.1f}%)")
    print(
        f"    Date range: {test_df.index[0].strftime('%Y-%m-%d')} to {test_df.index[-1].strftime('%Y-%m-%d')}"
    )
    print(
        f"\n⚠️  NOTE: Only TRAINING data ({train_df.index[0].strftime('%Y-%m-%d')} to {train_df.index[-1].strftime('%Y-%m-%d')}) will be used for training!"
    )

    # Update config with actual date splits and save
    config["data_splits"] = {
        "full_data": {
            "start": df.index[0].strftime("%Y-%m-%d"),
            "end": df.index[-1].strftime("%Y-%m-%d"),
            "days": len(df),
        },
        "train": {
            "start": train_df.index[0].strftime("%Y-%m-%d"),
            "end": train_df.index[-1].strftime("%Y-%m-%d"),
            "days": len(train_df),
            "percentage": round(len(train_df) / len(df) * 100, 1),
        },
        "validation": {
            "start": val_df.index[0].strftime("%Y-%m-%d"),
            "end": val_df.index[-1].strftime("%Y-%m-%d"),
            "days": len(val_df),
            "percentage": round(len(val_df) / len(df) * 100, 1),
        },
        "test": {
            "start": test_df.index[0].strftime("%Y-%m-%d"),
            "end": test_df.index[-1].strftime("%Y-%m-%d"),
            "days": len(test_df),
            "percentage": round(len(test_df) / len(df) * 100, 1),
        },
    }

    # Save updated configuration with date splits
    with open(config_path, "w") as f:
        json.dump(config, f, indent=2)

    # Create environment
    print("\nCreating environment...")
    env = create_environment(train_df, config)

    # Train agent
    print(f"\nStarting {args.agent.upper()} training...")
    print("Press Ctrl+C to stop training early (progress will be saved)")

    try:
        train_agent(env, args.agent, config, save_dir)

        print("\n" + "=" * 70)
        print("TRAINING COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        print(f"\nTraining results saved in: {save_dir}")
        print("\nNext steps:")
        print(
            f"1. Evaluate your model: python run_evaluation.py --model-path {save_dir}/{args.agent}_trader_best"
        )
        print(f"2. View training stats: cat {save_dir}/training_stats.json")
        print(f"3. List all models: python run_evaluation.py --list")
        print("=" * 70)

    except KeyboardInterrupt:
        print("\n\nTraining interrupted by user!")
        print(f"Progress saved in: {save_dir}")
        print("You can resume training by running the same command again.")
    except Exception as e:
        print(f"\n\nError during training: {e}")
        print(f"Partial results may be saved in: {save_dir}")
        raise


if __name__ == "__main__":
    main()
