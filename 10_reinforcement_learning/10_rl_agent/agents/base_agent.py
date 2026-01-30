"""
Base Agent Class for RL Trading

This module defines the abstract base class for all RL trading agents.
It provides a common interface and shared functionality for different
RL algorithms (PPO, DQN, etc.).
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Tuple, Union, Any
import numpy as np
import pandas as pd
from pathlib import Path
import json
import gymnasium as gym
from datetime import datetime


class BaseAgent(ABC):
    """
    Abstract base class for RL trading agents.
    
    This class defines the interface that all agents must implement
    and provides common functionality like:
    - Model saving/loading
    - Performance tracking
    - Action selection framework
    - Training/evaluation modes
    """
    
    def __init__(
        self,
        env: gym.Env,
        name: str,
        seed: Optional[int] = None,
        device: str = "auto"
    ):
        """
        Initialize the base agent.
        
        Args:
            env: Trading environment (Gymnasium compatible)
            name: Name of the agent (used for saving/loading)
            seed: Random seed for reproducibility
            device: Device for computation ('auto', 'cpu', or 'cuda')
        """
        self.env = env
        self.name = name
        self.seed = seed
        self.device = self._get_device(device)
        
        # Set random seeds
        if seed is not None:
            self._set_seeds(seed)
        
        # Training state
        self.is_training = True
        self.total_timesteps = 0
        self.episode_count = 0
        
        # Performance tracking
        self.episode_rewards = []
        self.episode_lengths = []
        self.training_history = {
            'timesteps': [],
            'rewards': [],
            'lengths': [],
            'values': [],  # For value-based methods
            'losses': []   # For tracking training losses
        }
        
        # Initialize the agent-specific model
        self._build_model()
    
    @abstractmethod
    def _build_model(self) -> None:
        """
        Build the neural network model for the agent.
        
        This method must be implemented by subclasses to create
        their specific model architecture.
        """
        pass
    
    @abstractmethod
    def predict(
        self,
        observation: np.ndarray,
        deterministic: bool = False
    ) -> Tuple[int, Optional[Dict[str, Any]]]:
        """
        Predict action given observation.
        
        Args:
            observation: Current environment observation
            deterministic: Whether to use deterministic policy
            
        Returns:
            Tuple of (action, additional_info)
        """
        pass
    
    @abstractmethod
    def learn(
        self,
        total_timesteps: int,
        callback: Optional[Any] = None,
        progress_bar: bool = True
    ) -> 'BaseAgent':
        """
        Train the agent for a given number of timesteps.
        
        Args:
            total_timesteps: Total number of environment steps
            callback: Optional callback for monitoring training
            progress_bar: Whether to show progress bar
            
        Returns:
            Self (for chaining)
        """
        pass
    
    @abstractmethod
    def save(self, path: Union[str, Path]) -> None:
        """
        Save the agent's model and training state.
        
        Args:
            path: Path to save the model
        """
        pass
    
    @abstractmethod
    def load(self, path: Union[str, Path]) -> None:
        """
        Load a saved model and training state.
        
        Args:
            path: Path to the saved model
        """
        pass
    
    def set_training_mode(self, mode: bool) -> None:
        """
        Set training/evaluation mode.
        
        Args:
            mode: True for training, False for evaluation
        """
        self.is_training = mode
    
    def evaluate(
        self,
        n_episodes: int = 10,
        deterministic: bool = True,
        render: bool = False
    ) -> Dict[str, float]:
        """
        Evaluate the agent's performance.
        
        Args:
            n_episodes: Number of episodes to evaluate
            deterministic: Whether to use deterministic policy
            render: Whether to render the environment
            
        Returns:
            Dictionary with evaluation metrics
        """
        # Switch to evaluation mode
        was_training = self.is_training
        self.set_training_mode(False)
        
        episode_rewards = []
        episode_lengths = []
        episode_infos = []
        
        for episode in range(n_episodes):
            obs, _ = self.env.reset()
            done = False
            truncated = False
            episode_reward = 0
            episode_length = 0
            
            while not (done or truncated):
                # Get action from agent
                action, _ = self.predict(obs, deterministic=deterministic)
                
                # Take action in environment
                obs, reward, done, truncated, info = self.env.step(action)
                
                episode_reward += reward
                episode_length += 1
                
                if render:
                    self.env.render()
            
            episode_rewards.append(episode_reward)
            episode_lengths.append(episode_length)
            episode_infos.append(info)
        
        # Restore training mode
        self.set_training_mode(was_training)
        
        # Calculate metrics
        metrics = {
            'mean_reward': np.mean(episode_rewards),
            'std_reward': np.std(episode_rewards),
            'mean_length': np.mean(episode_lengths),
            'total_return': sum(episode_rewards),
            'episodes': n_episodes
        }
        
        # Add portfolio-specific metrics if available
        if episode_infos and 'portfolio_value' in episode_infos[-1]:
            initial_value = self.env.initial_balance
            final_values = [info['portfolio_value'] for info in episode_infos]
            
            metrics.update({
                'mean_final_portfolio': np.mean(final_values),
                'mean_return_pct': np.mean([(v - initial_value) / initial_value * 100 
                                           for v in final_values]),
                'win_rate': sum([v > initial_value for v in final_values]) / len(final_values)
            })
        
        return metrics
    
    def get_training_stats(self) -> Dict[str, Any]:
        """
        Get current training statistics.
        
        Returns:
            Dictionary with training metrics
        """
        if not self.episode_rewards:
            return {
                'total_timesteps': self.total_timesteps,
                'episode_count': self.episode_count,
                'mean_reward': 0,
                'mean_length': 0
            }
        
        recent_rewards = self.episode_rewards[-100:]  # Last 100 episodes
        recent_lengths = self.episode_lengths[-100:]
        
        return {
            'total_timesteps': self.total_timesteps,
            'episode_count': self.episode_count,
            'mean_reward': np.mean(recent_rewards),
            'std_reward': np.std(recent_rewards),
            'mean_length': np.mean(recent_lengths),
            'max_reward': max(self.episode_rewards),
            'min_reward': min(self.episode_rewards)
        }
    
    def save_training_history(self, path: Union[str, Path]) -> None:
        """
        Save training history to JSON file.
        
        Args:
            path: Path to save the history
        """
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # Prepare data for JSON serialization
        history = {
            'agent_name': self.name,
            'total_timesteps': self.total_timesteps,
            'episode_count': self.episode_count,
            'training_history': self.training_history,
            'episode_rewards': self.episode_rewards,
            'episode_lengths': self.episode_lengths,
            'timestamp': datetime.now().isoformat()
        }
        
        with open(path, 'w') as f:
            json.dump(history, f, indent=2)
    
    def load_training_history(self, path: Union[str, Path]) -> None:
        """
        Load training history from JSON file.
        
        Args:
            path: Path to the saved history
        """
        path = Path(path)
        
        with open(path, 'r') as f:
            history = json.load(f)
        
        self.total_timesteps = history['total_timesteps']
        self.episode_count = history['episode_count']
        self.training_history = history['training_history']
        self.episode_rewards = history['episode_rewards']
        self.episode_lengths = history['episode_lengths']
    
    def _get_device(self, device: str) -> str:
        """
        Get the appropriate device for computation.
        
        Args:
            device: Requested device ('auto', 'cpu', or 'cuda')
            
        Returns:
            Actual device to use
        """
        if device == "auto":
            try:
                import torch
                return "cuda" if torch.cuda.is_available() else "cpu"
            except ImportError:
                return "cpu"
        return device
    
    def _set_seeds(self, seed: int) -> None:
        """
        Set random seeds for reproducibility.
        
        Args:
            seed: Random seed value
        """
        np.random.seed(seed)
        
        # Set environment seed
        self.env.action_space.seed(seed)
        self.env.observation_space.seed(seed)
        
        # Set PyTorch seeds if available
        try:
            import torch
            torch.manual_seed(seed)
            if torch.cuda.is_available():
                torch.cuda.manual_seed(seed)
                torch.cuda.manual_seed_all(seed)
        except ImportError:
            pass
    
    def get_action_distribution(
        self,
        observations: np.ndarray
    ) -> Dict[str, np.ndarray]:
        """
        Get action probability distribution for observations.
        
        This is useful for understanding agent behavior and debugging.
        
        Args:
            observations: Batch of observations
            
        Returns:
            Dictionary with action probabilities and values
        """
        # Default implementation - should be overridden by subclasses
        return {
            'action_probs': np.ones(self.env.action_space.n) / self.env.action_space.n,
            'values': np.zeros(1)
        }
    
    def __repr__(self) -> str:
        """String representation of the agent."""
        return f"{self.__class__.__name__}(name='{self.name}', device='{self.device}')"