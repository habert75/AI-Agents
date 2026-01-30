"""
PPO (Proximal Policy Optimization) Agent for Trading

This module implements a PPO agent specifically designed for trading.
PPO is a popular policy gradient method that strikes a balance between
sample efficiency and simplicity, making it ideal for educational purposes.
"""

from typing import Dict, Optional, Tuple, Any, Union
import numpy as np
from pathlib import Path
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.vec_env import DummyVecEnv
import gymnasium as gym

from .base_agent import BaseAgent


class PPOTradingAgent(BaseAgent):
    """
    PPO agent for trading using Stable-Baselines3.
    
    PPO (Proximal Policy Optimization) is an on-policy algorithm that:
    - Uses a clipped surrogate objective to prevent large policy updates
    - Maintains a good balance between exploration and exploitation
    - Is relatively stable and easy to tune
    - Works well with continuous and discrete action spaces
    
    Key hyperparameters:
    - learning_rate: How fast the agent learns
    - n_steps: Number of steps before updating the policy
    - batch_size: Minibatch size for gradient updates
    - n_epochs: Number of epochs for each update
    - clip_range: PPO clipping parameter
    - ent_coef: Entropy coefficient for exploration
    """
    
    def __init__(
        self,
        env: gym.Env,
        name: str = "ppo_trader",
        learning_rate: float = 3e-4,
        n_steps: int = 2048,
        batch_size: int = 64,
        n_epochs: int = 10,
        gamma: float = 0.99,
        gae_lambda: float = 0.95,
        clip_range: float = 0.2,
        ent_coef: float = 0.01,
        vf_coef: float = 0.5,
        max_grad_norm: float = 0.5,
        seed: Optional[int] = None,
        device: str = "auto",
        tensorboard_log: Optional[str] = None,
        verbose: int = 0
    ):
        """
        Initialize PPO trading agent.
        
        Args:
            env: Trading environment
            name: Agent name
            learning_rate: Learning rate for optimizer
            n_steps: Number of steps to collect before update
            batch_size: Minibatch size
            n_epochs: Number of epochs when optimizing
            gamma: Discount factor
            gae_lambda: GAE lambda for advantage estimation
            clip_range: Clipping parameter for PPO
            ent_coef: Entropy coefficient for exploration
            vf_coef: Value function coefficient
            max_grad_norm: Maximum gradient norm
            seed: Random seed
            device: Device to use ('auto', 'cpu', 'cuda')
            tensorboard_log: Path for tensorboard logs
            verbose: Verbosity level
        """
        # Store hyperparameters first (needed by _build_model)
        self.learning_rate = learning_rate
        self.n_steps = n_steps
        self.batch_size = batch_size
        self.n_epochs = n_epochs
        self.gamma = gamma
        self.gae_lambda = gae_lambda
        self.clip_range = clip_range
        self.ent_coef = ent_coef
        self.vf_coef = vf_coef
        self.max_grad_norm = max_grad_norm
        self.tensorboard_log = tensorboard_log
        self.verbose = verbose
        
        # Model will be built in _build_model
        self.model = None
        
        # Initialize base class (this will call _build_model)
        super().__init__(env, name, seed, device)
        
    def _build_model(self) -> None:
        """Build the PPO model using Stable-Baselines3."""
        # Wrap environment in vectorized environment for SB3
        vec_env = DummyVecEnv([lambda: self.env])
        
        # Define policy network architecture
        policy_kwargs = dict(
            net_arch=dict(pi=[256, 256], vf=[256, 256])  # Separate networks for policy and value
        )
        
        # Create PPO model
        self.model = PPO(
            policy="MlpPolicy",
            env=vec_env,
            learning_rate=self.learning_rate,
            n_steps=self.n_steps,
            batch_size=self.batch_size,
            n_epochs=self.n_epochs,
            gamma=self.gamma,
            gae_lambda=self.gae_lambda,
            clip_range=self.clip_range,
            ent_coef=self.ent_coef,
            vf_coef=self.vf_coef,
            max_grad_norm=self.max_grad_norm,
            policy_kwargs=policy_kwargs,
            tensorboard_log=self.tensorboard_log,
            seed=self.seed,
            device=self.device,
            verbose=self.verbose
        )
        
        print(f"PPO model built with architecture: {policy_kwargs}")
    
    def predict(
        self,
        observation: np.ndarray,
        deterministic: bool = False
    ) -> Tuple[int, Optional[Dict[str, Any]]]:
        """
        Predict action given observation.
        
        Args:
            observation: Current market observation
            deterministic: Whether to use deterministic policy
            
        Returns:
            Tuple of (action, additional_info)
        """
        if self.model is None:
            raise ValueError("Model not built. Call _build_model() first.")
        
        # Get action from model
        action, _states = self.model.predict(
            observation,
            deterministic=deterministic
        )
        
        # Get additional info if in training mode
        info = None
        if self.is_training and hasattr(self.model, 'policy'):
            try:
                # Get action probabilities and value estimate
                obs_tensor = self.model.policy.obs_to_tensor(observation)[0]
                dist = self.model.policy.get_distribution(obs_tensor)
                value = self.model.policy.predict_values(obs_tensor)
                
                info = {
                    'action_probs': dist.distribution.probs.cpu().numpy(),
                    'value': value.cpu().numpy().item(),
                    'entropy': dist.entropy().cpu().numpy().item()
                }
            except Exception:
                # If any error, just skip the additional info
                pass
        
        return int(action), info
    
    def learn(
        self,
        total_timesteps: int,
        callback: Optional[BaseCallback] = None,
        progress_bar: bool = True
    ) -> 'PPOTradingAgent':
        """
        Train the PPO agent.
        
        Args:
            total_timesteps: Total timesteps to train
            callback: Optional callback for monitoring
            progress_bar: Whether to show progress
            
        Returns:
            Self (for chaining)
        """
        if self.model is None:
            raise ValueError("Model not built. Call _build_model() first.")
        
        # Set training mode
        self.set_training_mode(True)
        
        # Create custom callback to track metrics
        training_callback = TradingCallback(self) if callback is None else callback
        
        # Train the model
        self.model.learn(
            total_timesteps=total_timesteps,
            callback=training_callback,
            progress_bar=progress_bar
        )
        
        # Update training stats
        self.total_timesteps += total_timesteps
        
        return self
    
    def save(self, path: Union[str, Path]) -> None:
        """
        Save the PPO model and training state.
        
        Args:
            path: Path to save the model
        """
        if self.model is None:
            raise ValueError("No model to save.")
        
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save the SB3 model
        model_path = str(path.with_suffix('.zip'))
        self.model.save(model_path)
        
        # Save training history
        history_path = path.with_suffix('.json')
        self.save_training_history(history_path)
        
        print(f"Model saved to {model_path}")
        print(f"Training history saved to {history_path}")
    
    def load(self, path: Union[str, Path]) -> None:
        """
        Load a saved PPO model.
        
        Args:
            path: Path to the saved model
        """
        path = Path(path)
        
        # Ensure we have a vectorized environment
        vec_env = DummyVecEnv([lambda: self.env])
        
        # Load the SB3 model
        model_path = str(path.with_suffix('.zip'))
        self.model = PPO.load(model_path, env=vec_env, device=self.device)
        
        # Load training history if exists
        history_path = path.with_suffix('.json')
        if history_path.exists():
            self.load_training_history(history_path)
        
        print(f"Model loaded from {model_path}")
    
    def get_action_distribution(
        self,
        observations: np.ndarray
    ) -> Dict[str, np.ndarray]:
        """
        Get action probability distribution for observations.
        
        Args:
            observations: Batch of observations
            
        Returns:
            Dictionary with action probabilities and values
        """
        if self.model is None or not hasattr(self.model, 'policy'):
            return super().get_action_distribution(observations)
        
        with self.model.policy.eval():
            obs_tensor = self.model.policy.obs_to_tensor(observations)[0]
            dist = self.model.policy.get_distribution(obs_tensor)
            values = self.model.policy.predict_values(obs_tensor)
            
            return {
                'action_probs': dist.distribution.probs.cpu().numpy(),
                'values': values.cpu().numpy(),
                'entropy': dist.entropy().cpu().numpy()
            }
    
    def set_hyperparameters(self, **kwargs) -> None:
        """
        Update hyperparameters of the model.
        
        This is useful for:
        - Learning rate scheduling
        - Exploration decay
        - Fine-tuning during training
        
        Args:
            **kwargs: Hyperparameters to update
        """
        if self.model is None:
            raise ValueError("Model not built.")
        
        # Update learning rate
        if 'learning_rate' in kwargs:
            self.learning_rate = kwargs['learning_rate']
            self.model.learning_rate = self.learning_rate
        
        # Update clip range (for exploration)
        if 'clip_range' in kwargs:
            self.clip_range = kwargs['clip_range']
            self.model.clip_range = self.clip_range
        
        # Update entropy coefficient
        if 'ent_coef' in kwargs:
            self.ent_coef = kwargs['ent_coef']
            self.model.ent_coef = self.ent_coef


class TradingCallback(BaseCallback):
    """
    Custom callback for tracking trading-specific metrics during training.
    
    This callback:
    - Tracks portfolio performance
    - Records trading actions
    - Monitors learning progress
    - Can implement early stopping based on performance
    """
    
    def __init__(self, agent: PPOTradingAgent, verbose: int = 0):
        super().__init__(verbose)
        self.agent = agent
        self.episode_rewards = []
        self.episode_lengths = []
        self.episode_values = []
        
    def _on_step(self) -> bool:
        """
        Called at each environment step.
        
        Returns:
            True to continue training, False to stop
        """
        # Check if episode ended
        if self.locals.get('dones', [False])[0]:
            # Get episode info
            info = self.locals.get('infos', [{}])[0]
            
            # Track episode metrics
            episode_reward = info.get('episode', {}).get('r', 0)
            episode_length = info.get('episode', {}).get('l', 0)
            
            if episode_reward != 0:  # Valid episode
                self.episode_rewards.append(episode_reward)
                self.episode_lengths.append(episode_length)
                
                # Update agent's tracking
                self.agent.episode_rewards.append(episode_reward)
                self.agent.episode_lengths.append(episode_length)
                self.agent.episode_count += 1
                
                # Log every 10 episodes
                if self.agent.episode_count % 10 == 0:
                    recent_rewards = self.episode_rewards[-10:]
                    mean_reward = np.mean(recent_rewards)
                    
                    if self.verbose > 0:
                        print(f"Episode {self.agent.episode_count} | "
                              f"Mean Reward: {mean_reward:.2f} | "
                              f"Portfolio Value: ${info.get('portfolio_value', 0):.2f}")
        
        return True  # Continue training
    
    def _on_training_end(self) -> None:
        """Called at the end of training."""
        if self.verbose > 0:
            print(f"\nTraining completed!")
            print(f"Total episodes: {self.agent.episode_count}")
            print(f"Mean reward (last 100): {np.mean(self.agent.episode_rewards[-100:]):.2f}")


def create_ppo_agent(
    env: gym.Env,
    config: Optional[Dict[str, Any]] = None
) -> PPOTradingAgent:
    """
    Factory function to create a PPO agent with default or custom config.
    
    Args:
        env: Trading environment
        config: Optional configuration dictionary
        
    Returns:
        Configured PPOTradingAgent
    """
    default_config = {
        'name': 'ppo_trader',
        'learning_rate': 3e-4,
        'n_steps': 2048,
        'batch_size': 64,
        'n_epochs': 10,
        'gamma': 0.99,
        'gae_lambda': 0.95,
        'clip_range': 0.2,
        'ent_coef': 0.01,
        'verbose': 1
    }
    
    # Valid PPO parameters
    valid_params = {
        'name', 'learning_rate', 'n_steps', 'batch_size', 'n_epochs',
        'gamma', 'gae_lambda', 'clip_range', 'ent_coef', 'vf_coef',
        'max_grad_norm', 'seed', 'device', 'tensorboard_log', 'verbose'
    }
    
    if config:
        # Only update with valid PPO parameters
        filtered_config = {k: v for k, v in config.items() if k in valid_params}
        default_config.update(filtered_config)
    
    return PPOTradingAgent(env=env, **default_config)