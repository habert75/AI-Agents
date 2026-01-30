"""
Training Visualization Module

This module provides visualization tools specifically for the training process,
including real-time plots, training progress tracking, and post-training analysis.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
import json
from datetime import datetime
import matplotlib.dates as mdates
from matplotlib.animation import FuncAnimation
from IPython.display import clear_output
import warnings
warnings.filterwarnings('ignore')


class TrainingVisualizer:
    """
    Visualizer for training progress and results.
    
    Provides real-time and post-training visualization capabilities
    for RL trading agents.
    """
    
    def __init__(self, save_dir: Optional[Path] = None, style: str = "seaborn-v0_8"):
        """
        Initialize training visualizer.
        
        Args:
            save_dir: Directory to save plots
            style: Matplotlib style
        """
        self.save_dir = Path(save_dir) if save_dir else None
        self.style = style
        
        # Set style
        try:
            plt.style.use(style)
        except:
            plt.style.use('default')
        
        # Initialize tracking data
        self.episode_rewards = []
        self.episode_lengths = []
        self.learning_rates = []
        self.exploration_rates = []
        self.q_values = []
        self.losses = []
        self.timestamps = []
        
    def update_metrics(
        self, 
        episode_reward: float,
        episode_length: int,
        learning_rate: Optional[float] = None,
        exploration_rate: Optional[float] = None,
        q_value: Optional[float] = None,
        loss: Optional[float] = None
    ):
        """
        Update tracked metrics with new values.
        
        Args:
            episode_reward: Reward for the episode
            episode_length: Length of the episode
            learning_rate: Current learning rate
            exploration_rate: Current exploration rate (DQN)
            q_value: Average Q-value (DQN)
            loss: Training loss
        """
        self.episode_rewards.append(episode_reward)
        self.episode_lengths.append(episode_length)
        self.timestamps.append(datetime.now())
        
        if learning_rate is not None:
            self.learning_rates.append(learning_rate)
        if exploration_rate is not None:
            self.exploration_rates.append(exploration_rate)
        if q_value is not None:
            self.q_values.append(q_value)
        if loss is not None:
            self.losses.append(loss)
    
    def plot_training_progress(
        self,
        window_size: int = 100,
        save_path: Optional[str] = None,
        show: bool = True
    ) -> plt.Figure:
        """
        Plot comprehensive training progress.
        
        Args:
            window_size: Window for moving average
            save_path: Path to save figure
            show: Whether to display the plot
            
        Returns:
            Matplotlib figure
        """
        # Create figure with subplots
        fig = plt.figure(figsize=(15, 10))
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
        
        # 1. Episode Rewards
        ax1 = fig.add_subplot(gs[0, :])
        episodes = range(len(self.episode_rewards))
        ax1.plot(episodes, self.episode_rewards, alpha=0.3, color='blue', label='Raw Rewards')
        
        # Moving average
        if len(self.episode_rewards) >= window_size:
            moving_avg = pd.Series(self.episode_rewards).rolling(window_size).mean()
            ax1.plot(episodes, moving_avg, color='red', linewidth=2, 
                    label=f'{window_size}-Episode Moving Average')
        
        ax1.set_xlabel('Episode')
        ax1.set_ylabel('Reward')
        ax1.set_title('Training Rewards Over Time', fontsize=14)
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Episode Lengths
        ax2 = fig.add_subplot(gs[1, 0])
        ax2.plot(episodes, self.episode_lengths, alpha=0.5, color='green')
        if len(self.episode_lengths) >= window_size:
            length_ma = pd.Series(self.episode_lengths).rolling(window_size).mean()
            ax2.plot(episodes, length_ma, color='darkgreen', linewidth=2)
        ax2.set_xlabel('Episode')
        ax2.set_ylabel('Episode Length')
        ax2.set_title('Episode Lengths', fontsize=12)
        ax2.grid(True, alpha=0.3)
        
        # 3. Exploration Rate (if available)
        ax3 = fig.add_subplot(gs[1, 1])
        if self.exploration_rates:
            ax3.plot(range(len(self.exploration_rates)), self.exploration_rates, 
                    color='orange', linewidth=2)
            ax3.set_xlabel('Episode')
            ax3.set_ylabel('Exploration Rate (ε)')
            ax3.set_title('Exploration Rate Decay', fontsize=12)
            ax3.grid(True, alpha=0.3)
        else:
            ax3.text(0.5, 0.5, 'No exploration data\n(PPO agent)', 
                    ha='center', va='center', transform=ax3.transAxes)
            ax3.set_title('Exploration Rate', fontsize=12)
        
        # 4. Q-Values or Losses
        ax4 = fig.add_subplot(gs[2, :])
        if self.q_values:
            ax4.plot(range(len(self.q_values)), self.q_values, 
                    color='purple', linewidth=2, label='Average Q-Value')
            ax4.set_ylabel('Q-Value')
            ax4.set_title('Average Q-Values During Training', fontsize=12)
        elif self.losses:
            ax4.plot(range(len(self.losses)), self.losses, 
                    color='red', linewidth=2, label='Training Loss')
            ax4.set_ylabel('Loss')
            ax4.set_title('Training Loss Over Time', fontsize=12)
        else:
            ax4.text(0.5, 0.5, 'No loss/Q-value data available', 
                    ha='center', va='center', transform=ax4.transAxes)
            ax4.set_title('Training Metrics', fontsize=12)
        ax4.set_xlabel('Update Step')
        ax4.grid(True, alpha=0.3)
        
        plt.suptitle('Training Progress Overview', fontsize=16, fontweight='bold')
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close()
            
        return fig
    
    def plot_reward_distribution(
        self,
        save_path: Optional[str] = None,
        show: bool = True
    ) -> plt.Figure:
        """
        Plot distribution of episode rewards.
        
        Args:
            save_path: Path to save figure
            show: Whether to display the plot
            
        Returns:
            Matplotlib figure
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # Histogram
        ax1.hist(self.episode_rewards, bins=50, alpha=0.7, color='blue', edgecolor='black')
        ax1.axvline(np.mean(self.episode_rewards), color='red', linestyle='--', 
                   linewidth=2, label=f'Mean: {np.mean(self.episode_rewards):.2f}')
        ax1.axvline(np.median(self.episode_rewards), color='green', linestyle='--', 
                   linewidth=2, label=f'Median: {np.median(self.episode_rewards):.2f}')
        ax1.set_xlabel('Episode Reward')
        ax1.set_ylabel('Frequency')
        ax1.set_title('Episode Reward Distribution')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Box plot by quartiles
        quartiles = np.array_split(self.episode_rewards, 4)
        ax2.boxplot(quartiles, labels=['Q1', 'Q2', 'Q3', 'Q4'])
        ax2.set_xlabel('Training Progress (Quartiles)')
        ax2.set_ylabel('Episode Reward')
        ax2.set_title('Reward Distribution by Training Stage')
        ax2.grid(True, alpha=0.3)
        
        plt.suptitle('Reward Distribution Analysis', fontsize=14, fontweight='bold')
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close()
            
        return fig
    
    def plot_learning_curves(
        self,
        metrics: Dict[str, List[float]],
        save_path: Optional[str] = None,
        show: bool = True
    ) -> plt.Figure:
        """
        Plot multiple learning curves on the same figure.
        
        Args:
            metrics: Dictionary of metric name to values
            save_path: Path to save figure
            show: Whether to display the plot
            
        Returns:
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        for name, values in metrics.items():
            episodes = range(len(values))
            ax.plot(episodes, values, label=name, linewidth=2)
        
        ax.set_xlabel('Episode')
        ax.set_ylabel('Value')
        ax.set_title('Learning Curves', fontsize=14)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close()
            
        return fig
    
    def plot_training_summary(
        self,
        save_dir: Optional[Path] = None,
        evaluation_step: Optional[int] = None
    ):
        """
        Generate and save all training visualizations.
        
        Args:
            save_dir: Directory to save all plots
            evaluation_step: Current evaluation step number
        """
        if save_dir is None:
            save_dir = self.save_dir
        
        if save_dir:
            save_dir = Path(save_dir)
            save_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate all plots
            self.plot_training_progress(
                save_path=save_dir / 'training_progress.png',
                show=False
            )
            
            # Only plot reward distribution if we have enough data
            if len(self.episode_rewards) > 10:
                self.plot_reward_distribution(
                    save_path=save_dir / 'reward_distribution.png',
                    show=False
                )
            
            # Save evaluation-specific summary if step provided
            if evaluation_step is not None:
                self._save_evaluation_summary(save_dir, evaluation_step)
            
            # Save metrics to JSON for later analysis
            # Convert numpy types to Python native types for JSON serialization
            metrics_data = {
                'episode_rewards': [float(r) for r in self.episode_rewards],
                'episode_lengths': [int(l) for l in self.episode_lengths],
                'exploration_rates': [float(r) for r in self.exploration_rates],
                'q_values': [float(q) for q in self.q_values],
                'losses': [float(l) for l in self.losses],
                'timestamps': [ts.isoformat() for ts in self.timestamps],
                'evaluation_step': evaluation_step
            }
            
            with open(save_dir / 'training_metrics.json', 'w') as f:
                json.dump(metrics_data, f, indent=2)
            
            print(f"Training visualizations saved to {save_dir}")
    
    def _save_evaluation_summary(self, save_dir: Path, evaluation_step: int):
        """Save a summary specific to this evaluation checkpoint."""
        # Convert numpy values to Python native types
        summary = {
            'evaluation_step': int(evaluation_step),
            'total_episodes': int(len(self.episode_rewards)),
            'last_100_mean_reward': float(np.mean(self.episode_rewards[-100:])) if len(self.episode_rewards) >= 100 else float(np.mean(self.episode_rewards)) if self.episode_rewards else 0.0,
            'last_100_std_reward': float(np.std(self.episode_rewards[-100:])) if len(self.episode_rewards) >= 100 else float(np.std(self.episode_rewards)) if self.episode_rewards else 0.0,
            'best_episode_reward': float(max(self.episode_rewards)) if self.episode_rewards else 0.0,
            'worst_episode_reward': float(min(self.episode_rewards)) if self.episode_rewards else 0.0,
            'avg_episode_length': float(np.mean(self.episode_lengths)) if self.episode_lengths else 0.0,
            'timestamp': datetime.now().isoformat()
        }
        
        # Add agent-specific metrics with type conversion
        if self.exploration_rates:
            summary['current_exploration_rate'] = float(self.exploration_rates[-1])
        if self.q_values:
            summary['avg_q_value'] = float(np.mean(self.q_values[-100:])) if len(self.q_values) >= 100 else float(np.mean(self.q_values)) if self.q_values else 0.0
        
        with open(save_dir / 'evaluation_summary.json', 'w') as f:
            json.dump(summary, f, indent=2)
    
    @staticmethod
    def load_and_plot_training_stats(
        stats_path: Path,
        save_dir: Optional[Path] = None
    ):
        """
        Load training statistics from file and generate plots.
        
        Args:
            stats_path: Path to training_stats.json
            save_dir: Directory to save plots
        """
        with open(stats_path, 'r') as f:
            stats = json.load(f)
        
        # Create visualizer and populate with loaded data
        viz = TrainingVisualizer(save_dir)
        
        # Extract episode data
        if 'episodes' in stats:
            for episode in stats['episodes']:
                viz.episode_rewards.append(episode['reward'])
                viz.episode_lengths.append(episode['length'])
                if 'exploration_rate' in episode:
                    viz.exploration_rates.append(episode['exploration_rate'])
        
        # Generate plots
        viz.plot_training_summary(save_dir)
        
        return viz


class RealtimeTrainingPlotter:
    """
    Real-time plotting during training using matplotlib animation.
    """
    
    def __init__(self, update_interval: int = 10):
        """
        Initialize real-time plotter.
        
        Args:
            update_interval: Episodes between plot updates
        """
        self.update_interval = update_interval
        self.episode_rewards = []
        self.exploration_rates = []
        self.episodes = []
        
        # Setup plot
        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(10, 8))
        self.fig.suptitle('Real-time Training Progress', fontsize=14)
        
        # Reward plot
        self.line_rewards, = self.ax1.plot([], [], 'b-', alpha=0.5, label='Episode Rewards')
        self.line_ma, = self.ax1.plot([], [], 'r-', linewidth=2, label='Moving Average')
        self.ax1.set_xlabel('Episode')
        self.ax1.set_ylabel('Reward')
        self.ax1.set_title('Episode Rewards')
        self.ax1.legend()
        self.ax1.grid(True, alpha=0.3)
        
        # Exploration plot
        self.line_exploration, = self.ax2.plot([], [], 'g-', linewidth=2)
        self.ax2.set_xlabel('Episode')
        self.ax2.set_ylabel('Exploration Rate')
        self.ax2.set_title('Exploration Rate (ε)')
        self.ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
    def update(self, episode: int, reward: float, exploration_rate: Optional[float] = None):
        """
        Update the real-time plot with new data.
        
        Args:
            episode: Episode number
            reward: Episode reward
            exploration_rate: Current exploration rate
        """
        self.episodes.append(episode)
        self.episode_rewards.append(reward)
        if exploration_rate is not None:
            self.exploration_rates.append(exploration_rate)
        
        # Update every N episodes
        if episode % self.update_interval == 0:
            self._update_plot()
    
    def _update_plot(self):
        """Update the plot with current data."""
        # Clear output for Jupyter notebooks
        clear_output(wait=True)
        
        # Update reward plot
        self.line_rewards.set_data(self.episodes, self.episode_rewards)
        
        # Update moving average
        if len(self.episode_rewards) >= 100:
            ma = pd.Series(self.episode_rewards).rolling(100).mean()
            self.line_ma.set_data(self.episodes, ma)
        
        # Update exploration plot
        if self.exploration_rates:
            self.line_exploration.set_data(
                self.episodes[:len(self.exploration_rates)], 
                self.exploration_rates
            )
        
        # Adjust axes
        for ax in [self.ax1, self.ax2]:
            ax.relim()
            ax.autoscale_view()
        
        # Display
        plt.draw()
        plt.pause(0.01)
    
    def close(self):
        """Close the plot."""
        plt.close(self.fig)


def create_training_summary_report(
    training_dir: Path,
    output_path: Optional[Path] = None
) -> str:
    """
    Create a comprehensive training summary report.
    
    Args:
        training_dir: Directory containing training results
        output_path: Path to save the report
        
    Returns:
        Report as string
    """
    # Load training stats
    stats_path = training_dir / 'training_stats.json'
    with open(stats_path, 'r') as f:
        stats = json.load(f)
    
    # Create report
    report = []
    report.append("=" * 70)
    report.append("TRAINING SUMMARY REPORT")
    report.append("=" * 70)
    report.append(f"\nTraining Directory: {training_dir}")
    report.append(f"Agent Type: {stats.get('agent_type', 'Unknown')}")
    report.append(f"Total Episodes: {stats.get('total_episodes', 0)}")
    report.append(f"Total Timesteps: {stats.get('total_timesteps', 0)}")
    report.append(f"Training Duration: {stats.get('training_duration', 'Unknown')}")
    
    # Performance metrics
    report.append("\n" + "-" * 50)
    report.append("PERFORMANCE METRICS")
    report.append("-" * 50)
    
    episodes = stats.get('episodes', [])
    if episodes:
        rewards = [ep['reward'] for ep in episodes]
        report.append(f"Final Episode Reward: {rewards[-1]:.2f}")
        report.append(f"Best Episode Reward: {max(rewards):.2f}")
        report.append(f"Average Reward (last 100): {np.mean(rewards[-100:]):.2f}")
        report.append(f"Reward Std Dev (last 100): {np.std(rewards[-100:]):.2f}")
    
    # Configuration
    report.append("\n" + "-" * 50)
    report.append("CONFIGURATION")
    report.append("-" * 50)
    
    config = stats.get('config', {})
    report.append(f"Learning Rate: {config.get('learning_rate', 'N/A')}")
    report.append(f"Batch Size: {config.get('batch_size', 'N/A')}")
    report.append(f"Gamma: {config.get('gamma', 'N/A')}")
    
    if stats.get('agent_type') == 'dqn':
        report.append(f"Buffer Size: {config.get('buffer_size', 'N/A')}")
        report.append(f"Exploration Fraction: {config.get('exploration_fraction', 'N/A')}")
    elif stats.get('agent_type') == 'ppo':
        report.append(f"N Steps: {config.get('n_steps', 'N/A')}")
        report.append(f"Clip Range: {config.get('clip_range', 'N/A')}")
    
    # Save report
    report_text = '\n'.join(report)
    
    if output_path:
        with open(output_path, 'w') as f:
            f.write(report_text)
    
    return report_text