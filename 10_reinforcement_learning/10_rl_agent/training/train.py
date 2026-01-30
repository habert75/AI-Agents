"""
Training Script for RL Trading Agents

This script provides a complete training pipeline for RL trading agents.
It supports both PPO and DQN algorithms with various configuration options.
"""

import argparse
import json
import yaml
from pathlib import Path
from datetime import datetime
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional

from environment import TradingEnvironment, StockDataLoader, TechnicalIndicators
from agents import create_ppo_agent, create_dqn_agent
from .visualization import TrainingVisualizer, create_training_summary_report
from .callbacks import create_visualization_callback


def load_config(config_path: str) -> Dict[str, Any]:
    """Load configuration from YAML or JSON file."""
    path = Path(config_path)
    
    if path.suffix == '.yaml' or path.suffix == '.yml':
        with open(path, 'r') as f:
            return yaml.safe_load(f)
    elif path.suffix == '.json':
        with open(path, 'r') as f:
            return json.load(f)
    else:
        raise ValueError(f"Unsupported config format: {path.suffix}")


def prepare_data(config: Dict[str, Any]) -> pd.DataFrame:
    """
    Prepare data for training based on configuration.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        DataFrame with prepared data
    """
    data_config = config.get('data', {})
    loader = StockDataLoader()
    
    # Check data source
    if data_config.get('source') == 'synthetic':
        # Generate synthetic data
        print("Generating synthetic data...")
        df = loader.generate_synthetic_data(
            num_days=data_config.get('num_days', 1000),
            volatility=data_config.get('volatility', 0.02),
            drift=data_config.get('drift', 0.0001),
            seed=data_config.get('seed', 42)
        )
    else:
        # Download real data
        ticker = data_config.get('ticker', 'SPY')
        start_date = data_config.get('start_date', '2020-01-01')
        end_date = data_config.get('end_date', '2023-12-31')
        
        print(f"Downloading data for {ticker}...")
        try:
            df = loader.download_stock_data(
                ticker=ticker,
                start_date=start_date,
                end_date=end_date
            )
        except Exception as e:
            print(f"Failed to download data: {e}")
            print("Falling back to synthetic data...")
            df = loader.generate_synthetic_data(num_days=1000, seed=42)
    
    # Add technical indicators
    print("Adding technical indicators...")
    df = TechnicalIndicators.add_all_indicators(df)
    
    # Add market features
    df = loader.add_market_features(df)
    
    # Validate data
    loader.validate_data(df)
    
    return df


def create_environment(df: pd.DataFrame, config: Dict[str, Any]) -> TradingEnvironment:
    """
    Create trading environment with given data and configuration.
    
    Args:
        df: Prepared DataFrame
        config: Configuration dictionary
        
    Returns:
        Configured TradingEnvironment
    """
    env_config = config.get('environment', {})
    
    # Select features for observation
    default_features = [
        'open', 'high', 'low', 'close', 'volume',
        'returns', 'sma_20', 'sma_50', 'rsi', 
        'macd', 'bb_position', 'atr', 'volume_ratio'
    ]
    
    features = env_config.get('features', default_features)
    
    # Filter available features
    available_features = [f for f in features if f in df.columns]
    
    env = TradingEnvironment(
        df=df,
        initial_balance=env_config.get('initial_balance', 10000),
        commission=env_config.get('commission', 0.001),
        window_size=env_config.get('window_size', 20),
        features=available_features,
        max_position_size=env_config.get('max_position_size', 1.0)
    )
    
    print(f"Environment created with {len(available_features)} features")
    print(f"Observation space: {env.observation_space}")
    print(f"Action space: {env.action_space}")
    
    return env


def train_agent(
    env: TradingEnvironment,
    agent_type: str,
    config: Dict[str, Any],
    save_dir: Path
) -> None:
    """
    Train an RL agent.
    
    Args:
        env: Trading environment
        agent_type: Type of agent ('ppo' or 'dqn')
        config: Configuration dictionary
        save_dir: Directory to save models
    """
    agent_config = config.get('agent', {})
    training_config = config.get('training', {})
    
    # Create agent
    print(f"\nCreating {agent_type.upper()} agent...")
    if agent_type == 'ppo':
        agent = create_ppo_agent(env, agent_config)
    elif agent_type == 'dqn':
        agent = create_dqn_agent(env, agent_config)
    else:
        raise ValueError(f"Unknown agent type: {agent_type}")
    
    # Create visualization callback
    viz_callback = create_visualization_callback(
        save_dir=save_dir,
        agent_type=agent_type,
        save_freq=100,  # Save plots every 100 episodes
        verbose=1
    )
    
    # Training parameters
    total_timesteps = training_config.get('total_timesteps', 100000)
    eval_freq = training_config.get('eval_freq', 10000)
    save_freq = training_config.get('save_freq', 20000)
    
    print(f"\nStarting training for {total_timesteps} timesteps...")
    print(f"Evaluation frequency: {eval_freq}")
    print(f"Save frequency: {save_freq}")
    print(f"Visualization updates: Every 100 episodes")
    
    # Training loop with periodic evaluation and saving
    timesteps_done = 0
    best_mean_reward = -np.inf
    
    while timesteps_done < total_timesteps:
        # Determine chunk size
        chunk_size = min(eval_freq, total_timesteps - timesteps_done)
        
        # Train for chunk with visualization callback
        print(f"\nTraining steps {timesteps_done} to {timesteps_done + chunk_size}...")
        agent.learn(
            total_timesteps=chunk_size, 
            callback=viz_callback,
            progress_bar=True
        )
        timesteps_done += chunk_size
        
        # Evaluate
        print("\nEvaluating agent...")
        eval_results = agent.evaluate(
            n_episodes=training_config.get('eval_episodes', 5),
            deterministic=True
        )
        
        print(f"Evaluation results:")
        print(f"  Mean reward: {eval_results['mean_reward']:.2f}")
        print(f"  Mean return: {eval_results.get('mean_return_pct', 0):.2f}%")
        print(f"  Win rate: {eval_results.get('win_rate', 0):.2%}")
        
        # Save evaluation-specific visualizations
        eval_dir = save_dir / f"evaluation_{timesteps_done}"
        eval_dir.mkdir(exist_ok=True)
        
        # Update visualizer with evaluation results
        if hasattr(viz_callback, 'visualizer'):
            # Save full visualization summary for this evaluation
            viz_callback.visualizer.plot_training_summary(
                save_dir=eval_dir,
                evaluation_step=timesteps_done
            )
            print(f"  Saved visualization to {eval_dir}")
        
        # Save if it's time or if it's the best model
        if (timesteps_done % save_freq == 0) or \
           (eval_results['mean_reward'] > best_mean_reward):
            
            if eval_results['mean_reward'] > best_mean_reward:
                best_mean_reward = eval_results['mean_reward']
                save_path = save_dir / f"{agent.name}_best"
                print(f"\nNew best model! Saving to {save_path}")
            else:
                save_path = save_dir / f"{agent.name}_{timesteps_done}"
                print(f"\nSaving checkpoint to {save_path}")
            
            agent.save(save_path)
    
    # Final save
    final_path = save_dir / f"{agent.name}_final"
    print(f"\nTraining complete! Saving final model to {final_path}")
    agent.save(final_path)
    
    # Save training stats
    stats = agent.get_training_stats()
    stats['best_mean_reward'] = best_mean_reward
    stats['final_eval'] = eval_results
    
    stats_path = save_dir / "training_stats.json"
    with open(stats_path, 'w') as f:
        json.dump(stats, f, indent=2)
    
    print(f"\nTraining statistics saved to {stats_path}")


# Module exports for use by run_training.py
__all__ = ['load_config', 'prepare_data', 'create_environment', 'train_agent']