#!/usr/bin/env python
"""
Unified script for evaluating and visualizing trained RL trading models.
This script leverages the existing evaluation package functionality.
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

import argparse
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')
import numpy as np
import pandas as pd

from environment import StockDataLoader, TechnicalIndicators, TradingEnvironment
from agents import PPOTradingAgent, DQNTradingAgent
from evaluation import Backtester, TradingVisualizer, run_backtest
from evaluation.metrics import TradingMetrics


def find_latest_model(agent_type: str = 'ppo', model_name: str = 'best'):
    """Find the latest trained model of given type."""
    # Check both old and new locations
    models_dirs = [
        Path(f'results/training/{agent_type}'),  # New location
        Path(f'models/{agent_type}')  # Old location for backward compatibility
    ]
    
    for models_dir in models_dirs:
        if not models_dir.exists():
            continue
        
        # Get all model directories (sorted by timestamp)
        model_dirs = sorted([d for d in models_dir.iterdir() if d.is_dir()])
        
        if model_dirs:
            # Get latest directory
            latest_dir = model_dirs[-1]
            
            # Find specific model file
            if model_name == 'best':
                model_path = latest_dir / f"{agent_type}_trader_best"
            elif model_name == 'final':
                model_path = latest_dir / f"{agent_type}_trader_final"
            else:
                model_path = latest_dir / f"{agent_type}_trader_{model_name}"
            
            # Check if .zip file exists
            if model_path.with_suffix('.zip').exists():
                return model_path
            
            # Try to find any model in the directory
            zip_files = list(latest_dir.glob("*.zip"))
            if zip_files:
                model_path = zip_files[0].with_suffix('')
                print(f"Using alternative model: {model_path}")
                return model_path
    
    
    print(f"No {agent_type.upper()} models found in searched directories")
    return None


def list_available_models():
    """List all available trained models."""
    print("\n" + "="*70)
    print("AVAILABLE TRAINED MODELS")
    print("="*70)
    
    # Check both old and new locations
    locations = [
        ('results/training', 'Training Results'),
        ('models', 'Legacy Models')
    ]
    
    for base_dir, location_name in locations:
        base_path = Path(base_dir)
        if not base_path.exists():
            continue
            
        found_models = False
        for agent_type in ['ppo', 'dqn']:
            models_dir = base_path / agent_type
            
            if not models_dir.exists():
                continue
            
            if not found_models:
                print(f"\n[{location_name}]")
                found_models = True
            
            print(f"\n{agent_type.upper()} Models:")
            print("-" * 50)
            
            for model_dir in sorted(models_dir.iterdir()):
                if not model_dir.is_dir():
                    continue
                
                print(f"\nDirectory: {model_dir.name}")
                
                # List all model files
                model_files = sorted(model_dir.glob('*.zip'))
                for model_file in model_files:
                    # Check if corresponding json exists
                    json_file = model_file.with_suffix('.json')
                    if json_file.exists():
                        with open(json_file, 'r') as f:
                            data = json.load(f)
                        timestamp = data.get('timestamp', 'N/A')
                        print(f"  - {model_file.stem}: saved at {timestamp}")
                    else:
                        print(f"  - {model_file.stem}")
                
                # Check for config
                config_file = model_dir / 'config.json'
                if config_file.exists():
                    with open(config_file, 'r') as f:
                        config = json.load(f)
                    ticker = config.get('data', {}).get('ticker', 'synthetic')
                    print(f"  Training config: {ticker} data")


def run_comprehensive_evaluation(
    model_path: Path,
    test_data: pd.DataFrame,
    save_dir: Path,
    window_size: int = 20
):
    """Run comprehensive evaluation with all visualizations."""
    
    # Create visualizer
    visualizer = TradingVisualizer()
    
    # Default features (same as training)
    features = [
        'open', 'high', 'low', 'close', 'volume',
        'returns', 'sma_20', 'sma_50', 'rsi', 
        'macd', 'bb_position', 'atr', 'volume_ratio'
    ]
    
    # Create environment for agent initialization
    env = TradingEnvironment(
        df=test_data,
        initial_balance=10000,
        commission=0.001,
        window_size=window_size,
        features=features
    )
    
    # Create agent based on model path
    if 'ppo' in str(model_path).lower():
        agent = PPOTradingAgent(env=env, name="eval_agent")
    else:
        agent = DQNTradingAgent(env=env, name="eval_agent")
    
    # Load model
    print(f"Loading model from: {model_path}")
    agent.load(model_path)
    
    # 1. Run trading episode visualization
    print("\n1. Generating trading episode visualization...")
    
    # Reset environment and collect episode data
    obs, info = env.reset()
    episode_data = {
        'prices': [],
        'actions': [],
        'portfolio_values': [],
        'rewards': [],
        'positions': [],
        'dates': []
    }
    
    # Run episode
    done = False
    truncated = False
    steps = 0
    max_steps = min(200, len(test_data) - window_size - 1)
    
    while not (done or truncated) and steps < max_steps:
        action, _ = agent.predict(obs, deterministic=True)
        obs, reward, done, truncated, info = env.step(action)
        
        episode_data['prices'].append(info['current_price'])
        episode_data['actions'].append(action)
        episode_data['portfolio_values'].append(info['portfolio_value'])
        episode_data['rewards'].append(reward)
        episode_data['positions'].append(info['shares_held'])
        episode_data['dates'].append(info['date'])
        
        steps += 1
    
    # Visualize episode
    visualizer.plot_trading_episode(
        episode_data=episode_data,
        initial_balance=env.initial_balance,
        title=f"Trading Episode - {model_path.parent.name}",
        save_path=save_dir / "trading_episode.png"
    )
    
    # Calculate episode stats
    final_return = (episode_data['portfolio_values'][-1] - env.initial_balance) / env.initial_balance * 100
    print(f"Episode return: {final_return:.2f}%")
    
    # 2. Run full backtest
    print("\n2. Running full backtest...")
    backtester = Backtester(
        agent=agent,
        test_data=test_data,
        initial_balance=10000,
        commission=0.001,
        window_size=window_size,
        features=features
    )
    
    results = backtester.run(episodes=1, deterministic=True, verbose=True)
    
    # 3. Visualize backtest results
    print("\n3. Generating backtest visualization...")
    visualizer.plot_backtest_results(
        backtest_data=backtester.results,
        test_df=test_data,
        initial_balance=backtester.initial_balance,
        window_size=window_size,
        title=f"Backtesting Results - {model_path.parent.name}",
        save_path=save_dir / "backtest_results.png"
    )
    
    # 4. Generate performance plots
    print("\n4. Generating performance analysis plots...")
    
    # Portfolio performance
    visualizer.plot_portfolio_performance(
        portfolio_values=backtester.results['portfolio_values'],
        dates=backtester.results['dates'],
        title="Portfolio Value Over Time",
        save_path=save_dir / "portfolio_performance.png"
    )
    
    # Action distribution
    visualizer.plot_action_distribution(
        actions=backtester.results['actions'],
        title="Action Distribution",
        save_path=save_dir / "action_distribution.png"
    )
    
    # Risk metrics
    if len(backtester.results['portfolio_values']) > 1:
        visualizer.plot_risk_metrics(
            portfolio_values=backtester.results['portfolio_values'],
            title="Risk Analysis",
            save_path=save_dir / "risk_metrics.png"
        )
    
    # 5. Save detailed report
    print("\n5. Saving evaluation report...")
    report_path = save_dir / "evaluation_report.txt"
    with open(report_path, 'w') as f:
        f.write(backtester.generate_report())
    
    # Save metrics as JSON
    metrics_path = save_dir / "evaluation_metrics.json"
    with open(metrics_path, 'w') as f:
        json.dump({
            'model_path': str(model_path),
            'test_data_size': len(test_data),
            'episode_return': final_return,
            'backtest_results': {
                'final_return': results['metrics']['total_return_pct'],
                'benchmark_return': results['benchmark']['total_return_pct'],
                'outperformance': results['summary']['outperformance'],
                'sharpe_ratio': results['summary']['agent_sharpe'],
                'max_drawdown': results['summary']['agent_max_drawdown'],
                'total_trades': results['summary']['total_trades'],
                'win_rate': results['summary']['win_rate']
            },
            'timestamp': datetime.now().isoformat()
        }, f, indent=2)
    
    # Print summary
    print("\n" + "="*70)
    print("EVALUATION SUMMARY")
    print("="*70)
    print(f"Model: {model_path}")
    print(f"Test data size: {len(test_data)} days")
    print(f"Episode return: {final_return:.2f}%")
    print(f"Backtest return: {results['metrics']['total_return_pct']:.2f}%")
    print(f"Benchmark return: {results['benchmark']['total_return_pct']:.2f}%")
    print(f"Outperformance: {results['summary']['outperformance']:.2f}%")
    print(f"\nResults saved to: {save_dir}")
    print("="*70)
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description='Evaluate and visualize trained RL trading models',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List all available models
  python run_evaluation.py --list

  # Evaluate latest PPO model
  python run_evaluation.py --agent ppo
  
  # Evaluate specific DQN model
  python run_evaluation.py --agent dqn --model 100000
  
  # Evaluate on specific stock
  python run_evaluation.py --agent ppo --ticker MSFT --start 2023-01-01 --end 2023-12-31
  
  # Show data splits
  python run_evaluation.py --agent ppo --show-splits
        """
    )
    
    parser.add_argument('--list', action='store_true', 
                       help='List all available trained models')
    parser.add_argument('--agent', type=str, choices=['ppo', 'dqn'],
                       help='Agent type to evaluate')
    parser.add_argument('--model', type=str, default='best',
                       help='Model checkpoint to use (best, final, or timestep)')
    parser.add_argument('--model-path', type=str,
                       help='Direct path to model file')
    parser.add_argument('--ticker', type=str, default='synthetic',
                       help='Stock ticker for testing (use "synthetic" for synthetic data)')
    parser.add_argument('--start', type=str, default='2023-01-01',
                       help='Start date for test data')
    parser.add_argument('--end', type=str, default='2023-12-31',
                       help='End date for test data')
    parser.add_argument('--show-splits', action='store_true',
                       help='Show data splits visualization')
    parser.add_argument('--save-dir', type=str, default='results/evaluation',
                       help='Directory to save evaluation results')
    
    args = parser.parse_args()
    
    # List models if requested
    if args.list:
        list_available_models()
        return
    
    # Determine model path and agent type
    if args.model_path:
        model_path = Path(args.model_path)
        if not model_path.with_suffix('.zip').exists():
            print(f"Error: Model not found at {model_path}.zip")
            return
        
        # Determine agent type from path if not specified
        if args.agent is None:
            # Check if path contains agent type
            path_str = str(model_path).lower()
            if 'ppo' in path_str:
                args.agent = 'ppo'
            elif 'dqn' in path_str:
                args.agent = 'dqn'
            else:
                # Try to load config from parent directory
                config_path = model_path.parent / 'config.json'
                if config_path.exists():
                    with open(config_path, 'r') as f:
                        config = json.load(f)
                    # Try to infer from config
                    agent_config = config.get('agent', {})
                    if 'n_steps' in agent_config or 'clip_range' in agent_config:
                        args.agent = 'ppo'
                    elif 'buffer_size' in agent_config or 'exploration_fraction' in agent_config:
                        args.agent = 'dqn'
                    else:
                        args.agent = 'unknown'
                else:
                    args.agent = 'unknown'
                    
    elif args.agent:
        model_path = find_latest_model(args.agent, args.model)
        if not model_path:
            return
    else:
        print("Error: Either --agent or --model-path must be specified")
        parser.print_help()
        return
    
    # Create save directory with proper agent name
    model_name = args.model if args.model else model_path.stem
    save_dir = Path(args.save_dir) / f"{args.agent}_{model_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    save_dir.mkdir(parents=True, exist_ok=True)
    
    # Print evaluation header
    print("\n" + "="*70)
    print("EVALUATION CONFIGURATION")
    print("="*70)
    print(f"\nModel Path: {model_path}")
    print(f"Agent Type: {args.agent.upper()}")
    print(f"Output Directory: {save_dir}")
    
    # Try to load training config if available
    training_dir = model_path.parent
    config_path = training_dir / "config.json"
    if config_path.exists():
        with open(config_path, 'r') as f:
            training_config = json.load(f)
        
        if 'data_splits' in training_config:
            print("\nTraining Data Information:")
            train_info = training_config['data_splits']['train']
            print(f"  Model was trained on: {train_info['start']} to {train_info['end']} ({train_info['days']} days)")
            test_info = training_config['data_splits']['test']
            print(f"  Reserved test period: {test_info['start']} to {test_info['end']} ({test_info['days']} days)")
    
    # Load data
    print("\nLoading test data...")
    loader = StockDataLoader()
    
    if args.ticker == 'synthetic':
        # Generate synthetic data
        full_df = loader.generate_synthetic_data(
            num_days=1000,
            volatility=0.02,
            drift=0.0001,
            seed=42
        )
    else:
        # Load real stock data
        full_df = loader.load_data(
            ticker=args.ticker,
            start_date='2020-01-01',  # Load more data for splits visualization
            end_date=args.end
        )
    
    # Add indicators and features
    full_df = TechnicalIndicators.add_all_indicators(full_df)
    full_df = loader.add_market_features(full_df)
    
    # Split data
    train_size = int(0.7 * len(full_df))
    val_size = int(0.15 * len(full_df))
    test_df = full_df.iloc[train_size + val_size:]
    
    print(f"Full data: {len(full_df)} days ({full_df.index[0].strftime('%Y-%m-%d')} to {full_df.index[-1].strftime('%Y-%m-%d')})")
    print(f"\nData splits (using same split as training):")
    print(f"  Training: {train_size} days ({full_df.index[0].strftime('%Y-%m-%d')} to {full_df.index[train_size-1].strftime('%Y-%m-%d')})")
    print(f"  Validation: {val_size} days ({full_df.index[train_size].strftime('%Y-%m-%d')} to {full_df.index[train_size+val_size-1].strftime('%Y-%m-%d')})")
    print(f"  Test: {len(test_df)} days ({test_df.index[0].strftime('%Y-%m-%d')} to {test_df.index[-1].strftime('%Y-%m-%d')})")
    print(f"\n⚠️  EVALUATION WILL USE ONLY TEST DATA: {test_df.index[0].strftime('%Y-%m-%d')} to {test_df.index[-1].strftime('%Y-%m-%d')}")
    
    # Show data splits if requested
    if args.show_splits:
        visualizer = TradingVisualizer()
        visualizer.plot_data_splits(
            full_df=full_df,
            train_end_idx=train_size,
            val_end_idx=train_size + val_size,
            title=f"Data Splits - {args.ticker}",
            save_path=save_dir / "data_splits.png"
        )
    
    # Run comprehensive evaluation
    results = run_comprehensive_evaluation(
        model_path=model_path,
        test_data=test_df,
        save_dir=save_dir,
        window_size=20  # Default from training
    )


if __name__ == "__main__":
    main()