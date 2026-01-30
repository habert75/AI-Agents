"""
Enhanced Training Callbacks with Visualization

This module provides callbacks that integrate with the training visualizer
to track and plot training progress in real-time.
"""

import numpy as np
from typing import Optional
from stable_baselines3.common.callbacks import BaseCallback
from pathlib import Path

from .visualization import TrainingVisualizer


class VisualizationCallback(BaseCallback):
    """
    Enhanced callback that integrates with TrainingVisualizer.
    
    This callback:
    - Tracks training metrics
    - Updates visualizer with episode data
    - Generates plots during training
    - Saves training progress
    """
    
    def __init__(
        self,
        visualizer: TrainingVisualizer,
        save_freq: int = 100,
        verbose: int = 1,
        agent_type: str = 'ppo'
    ):
        """
        Initialize visualization callback.
        
        Args:
            visualizer: TrainingVisualizer instance
            save_freq: Frequency of saving plots (in episodes)
            verbose: Verbosity level
            agent_type: Type of agent ('ppo' or 'dqn')
        """
        super().__init__(verbose)
        self.visualizer = visualizer
        self.save_freq = save_freq
        self.agent_type = agent_type
        
        # Tracking variables
        self.episode_count = 0
        self.episode_rewards = []
        self.episode_lengths = []
        self.current_episode_reward = 0
        self.current_episode_length = 0
        
    def _on_step(self) -> bool:
        """
        Called at each environment step.
        
        Returns:
            True to continue training, False to stop
        """
        # Accumulate reward for current episode
        self.current_episode_reward += self.locals.get('rewards', [0])[0]
        self.current_episode_length += 1
        
        # Check if episode ended
        if self.locals.get('dones', [False])[0]:
            # Get episode info
            info = self.locals.get('infos', [{}])[0]
            
            # Get actual episode metrics from env info
            episode_reward = info.get('episode', {}).get('r', self.current_episode_reward)
            episode_length = info.get('episode', {}).get('l', self.current_episode_length)
            
            if episode_reward != 0:  # Valid episode
                self.episode_count += 1
                self.episode_rewards.append(episode_reward)
                self.episode_lengths.append(episode_length)
                
                # Get agent-specific metrics
                exploration_rate = None
                q_value = None
                learning_rate = None
                
                if self.agent_type == 'dqn' and hasattr(self.model, 'exploration_rate'):
                    exploration_rate = self.model.exploration_rate
                    # Try to get Q-values if available
                    if hasattr(self, 'locals') and 'q_values' in self.locals:
                        q_value = np.mean(self.locals['q_values'])
                
                if hasattr(self.model, 'learning_rate'):
                    if callable(self.model.learning_rate):
                        learning_rate = self.model.learning_rate(1)
                    else:
                        learning_rate = self.model.learning_rate
                
                # Update visualizer
                self.visualizer.update_metrics(
                    episode_reward=episode_reward,
                    episode_length=episode_length,
                    learning_rate=learning_rate,
                    exploration_rate=exploration_rate,
                    q_value=q_value
                )
                
                # Log progress
                if self.verbose > 0 and self.episode_count % 10 == 0:
                    recent_rewards = self.episode_rewards[-10:]
                    mean_reward = np.mean(recent_rewards)
                    
                    log_msg = f"Episode {self.episode_count} | Mean Reward: {mean_reward:.2f}"
                    
                    if exploration_rate is not None:
                        log_msg += f" | ε: {exploration_rate:.3f}"
                    
                    if q_value is not None:
                        log_msg += f" | Q: {q_value:.2f}"
                    
                    portfolio_value = info.get('portfolio_value', 0)
                    if portfolio_value > 0:
                        log_msg += f" | Portfolio: ${portfolio_value:.2f}"
                    
                    print(log_msg)
                
                # Save plots periodically
                if self.episode_count % self.save_freq == 0:
                    if self.verbose > 0:
                        print(f"\nSaving training visualizations (Episode {self.episode_count})...")
                    self.visualizer.plot_training_summary()
            
            # Reset episode tracking
            self.current_episode_reward = 0
            self.current_episode_length = 0
        
        return True  # Continue training
    
    def _on_training_end(self) -> None:
        """Called at the end of training."""
        if self.verbose > 0:
            print(f"\nTraining completed!")
            print(f"Total episodes: {self.episode_count}")
            if self.episode_rewards:
                print(f"Mean reward (last 100): {np.mean(self.episode_rewards[-100:]):.2f}")
                print(f"Best episode reward: {max(self.episode_rewards):.2f}")
        
        # Generate final visualizations
        print("\nGenerating final training visualizations...")
        self.visualizer.plot_training_summary()
        
        # Generate training report
        if self.visualizer.save_dir:
            report_path = self.visualizer.save_dir / 'training_report.txt'
            report = self._generate_training_report()
            with open(report_path, 'w') as f:
                f.write(report)
            print(f"Training report saved to {report_path}")
    
    def _generate_training_report(self) -> str:
        """Generate a comprehensive training report."""
        report = []
        report.append("=" * 70)
        report.append("TRAINING REPORT")
        report.append("=" * 70)
        report.append(f"\nAgent Type: {self.agent_type.upper()}")
        report.append(f"Total Episodes: {self.episode_count}")
        
        if self.episode_rewards:
            report.append(f"\nPerformance Metrics:")
            report.append(f"  Final Episode Reward: {self.episode_rewards[-1]:.2f}")
            report.append(f"  Best Episode Reward: {max(self.episode_rewards):.2f}")
            report.append(f"  Average Reward (last 100): {np.mean(self.episode_rewards[-100:]):.2f}")
            report.append(f"  Std Dev (last 100): {np.std(self.episode_rewards[-100:]):.2f}")
            
            # Performance improvement
            if len(self.episode_rewards) >= 100:
                first_100_mean = np.mean(self.episode_rewards[:100])
                last_100_mean = np.mean(self.episode_rewards[-100:])
                improvement = ((last_100_mean - first_100_mean) / abs(first_100_mean)) * 100
                report.append(f"  Performance Improvement: {improvement:.1f}%")
        
        return '\n'.join(report)


def create_visualization_callback(
    save_dir: Path,
    agent_type: str = 'ppo',
    save_freq: int = 100,
    verbose: int = 1
) -> VisualizationCallback:
    """
    Factory function to create visualization callback.
    
    Args:
        save_dir: Directory to save visualizations
        agent_type: Type of agent
        save_freq: Frequency of saving plots
        verbose: Verbosity level
        
    Returns:
        VisualizationCallback instance
    """
    visualizer = TrainingVisualizer(save_dir=save_dir)
    return VisualizationCallback(
        visualizer=visualizer,
        save_freq=save_freq,
        verbose=verbose,
        agent_type=agent_type
    )