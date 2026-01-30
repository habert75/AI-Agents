"""
DQN (Deep Q-Network) Agent for Trading

This module implements a DQN agent for trading. DQN is a value-based
reinforcement learning algorithm that uses a neural network to approximate
the Q-function (action-value function).
"""

from typing import Dict, Optional, Tuple, Any, Union
import numpy as np
from pathlib import Path
from stable_baselines3 import DQN
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.vec_env import DummyVecEnv
import gymnasium as gym

from .base_agent import BaseAgent


class DQNTradingAgent(BaseAgent):
    """
    DQN agent for trading using Stable-Baselines3.
    
    DQN (Deep Q-Network) key concepts:
    - Value-based method that learns Q(s,a) - the value of taking action a in state s
    - Uses experience replay to break correlation between samples
    - Employs target network for stable learning
    - Works only with discrete action spaces
    
    Key hyperparameters:
    - learning_rate: How fast the agent learns
    - buffer_size: Size of replay buffer
    - learning_starts: Steps before starting to learn
    - batch_size: Batch size for training
    - tau: Soft update coefficient for target network
    - gamma: Discount factor
    - exploration_fraction: Fraction of training for exploration
    - exploration_initial_eps: Initial exploration rate
    - exploration_final_eps: Final exploration rate
    """
    
    def __init__(
        self,
        env: gym.Env,
        name: str = "dqn_trader",
        learning_rate: float = 1e-4,
        buffer_size: int = 100000,
        learning_starts: int = 1000,
        batch_size: int = 32,
        tau: float = 1.0,
        gamma: float = 0.99,
        train_freq: Union[int, Tuple[int, str]] = 4,
        gradient_steps: int = 1,
        exploration_fraction: float = 0.1,
        exploration_initial_eps: float = 1.0,
        exploration_final_eps: float = 0.05,
        max_grad_norm: float = 10,
        seed: Optional[int] = None,
        device: str = "auto",
        tensorboard_log: Optional[str] = None,
        verbose: int = 0
    ):
        """
        Initialize DQN trading agent.
        
        Args:
            env: Trading environment
            name: Agent name
            learning_rate: Learning rate
            buffer_size: Size of the replay buffer
            learning_starts: How many steps before learning starts
            batch_size: Minibatch size
            tau: Soft update coefficient (1.0 for hard update)
            gamma: Discount factor
            train_freq: Update the model every train_freq steps
            gradient_steps: How many gradient steps after each rollout
            exploration_fraction: Fraction of training for exploration decay
            exploration_initial_eps: Initial exploration rate
            exploration_final_eps: Final exploration rate
            max_grad_norm: Maximum norm for gradient clipping
            seed: Random seed
            device: Device to use
            tensorboard_log: Tensorboard log directory
            verbose: Verbosity level
        """
        # Store hyperparameters first (needed by _build_model)
        self.learning_rate = learning_rate
        self.buffer_size = buffer_size
        self.learning_starts = learning_starts
        self.batch_size = batch_size
        self.tau = tau
        self.gamma = gamma
        self.train_freq = train_freq
        self.gradient_steps = gradient_steps
        self.exploration_fraction = exploration_fraction
        self.exploration_initial_eps = exploration_initial_eps
        self.exploration_final_eps = exploration_final_eps
        self.max_grad_norm = max_grad_norm
        self.tensorboard_log = tensorboard_log
        self.verbose = verbose
        
        # Model will be built in _build_model
        self.model = None
        
        # Initialize base class (this will call _build_model)
        super().__init__(env, name, seed, device)
        
    def _build_model(self) -> None:
        """Build the DQN model using Stable-Baselines3."""
        # Wrap environment in vectorized environment for SB3
        vec_env = DummyVecEnv([lambda: self.env])
        
        # Define Q-network architecture
        policy_kwargs = dict(
            net_arch=[256, 256]  # Two hidden layers with 256 units each
        )
        
        # Create DQN model
        self.model = DQN(
            policy="MlpPolicy",
            env=vec_env,
            learning_rate=self.learning_rate,
            buffer_size=self.buffer_size,
            learning_starts=self.learning_starts,
            batch_size=self.batch_size,
            tau=self.tau,
            gamma=self.gamma,
            train_freq=self.train_freq,
            gradient_steps=self.gradient_steps,
            exploration_fraction=self.exploration_fraction,
            exploration_initial_eps=self.exploration_initial_eps,
            exploration_final_eps=self.exploration_final_eps,
            max_grad_norm=self.max_grad_norm,
            policy_kwargs=policy_kwargs,
            tensorboard_log=self.tensorboard_log,
            seed=self.seed,
            device=self.device,
            verbose=self.verbose
        )
        
        print(f"DQN model built with architecture: {policy_kwargs}")
        print(f"Replay buffer size: {self.buffer_size}")
        print(f"Exploration schedule: {self.exploration_initial_eps} -> {self.exploration_final_eps}")
    
    def predict(
        self,
        observation: np.ndarray,
        deterministic: bool = False
    ) -> Tuple[int, Optional[Dict[str, Any]]]:
        """
        Predict action given observation.
        
        For DQN:
        - During training: Uses epsilon-greedy exploration
        - During evaluation: Can be deterministic (greedy) or stochastic
        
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
        
        # Get additional info if requested
        info = None
        if self.is_training:
            # Get Q-values for all actions
            q_values = self._get_q_values(observation)
            
            # Get current exploration rate
            current_eps = self.model.exploration_rate
            
            info = {
                'q_values': q_values,
                'max_q_value': np.max(q_values),
                'selected_q_value': q_values[action],
                'exploration_rate': current_eps
            }
        
        return int(action), info
    
    def _get_q_values(self, observation: np.ndarray) -> np.ndarray:
        """
        Get Q-values for all actions given an observation.
        
        Args:
            observation: Current state
            
        Returns:
            Array of Q-values for each action
        """
        import torch
        
        # Ensure observation is properly shaped
        if len(observation.shape) == 1:
            observation = observation.reshape(1, -1)
        
        # Convert to tensor
        obs_tensor = torch.FloatTensor(observation).to(self.model.device)
        
        # Get Q-values from the Q-network
        with torch.no_grad():
            q_values = self.model.q_net(obs_tensor)
        
        return q_values.cpu().numpy().squeeze()
    
    def learn(
        self,
        total_timesteps: int,
        callback: Optional[BaseCallback] = None,
        progress_bar: bool = True
    ) -> 'DQNTradingAgent':
        """
        Train the DQN agent.
        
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
        training_callback = DQNTradingCallback(self) if callback is None else callback
        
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
        Save the DQN model and training state.
        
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
        
        # Save replay buffer separately (optional, for resuming training)
        buffer_path = path.with_suffix('.pkl')
        self.model.save_replay_buffer(buffer_path)
        
        print(f"Model saved to {model_path}")
        print(f"Training history saved to {history_path}")
        print(f"Replay buffer saved to {buffer_path}")
    
    def load(self, path: Union[str, Path], load_buffer: bool = False) -> None:
        """
        Load a saved DQN model.
        
        Args:
            path: Path to the saved model
            load_buffer: Whether to load the replay buffer
        """
        path = Path(path)
        
        # Ensure we have a vectorized environment
        vec_env = DummyVecEnv([lambda: self.env])
        
        # Load the SB3 model
        model_path = str(path.with_suffix('.zip'))
        self.model = DQN.load(model_path, env=vec_env, device=self.device)
        
        # Load training history if exists
        history_path = path.with_suffix('.json')
        if history_path.exists():
            self.load_training_history(history_path)
        
        # Load replay buffer if requested and exists
        if load_buffer:
            buffer_path = path.with_suffix('.pkl')
            if buffer_path.exists():
                self.model.load_replay_buffer(buffer_path)
                print(f"Replay buffer loaded from {buffer_path}")
        
        print(f"Model loaded from {model_path}")
    
    def get_action_distribution(
        self,
        observations: np.ndarray
    ) -> Dict[str, np.ndarray]:
        """
        Get action values (Q-values) for observations.
        
        For DQN, this returns Q-values instead of probabilities.
        
        Args:
            observations: Batch of observations
            
        Returns:
            Dictionary with Q-values
        """
        if self.model is None:
            return super().get_action_distribution(observations)
        
        # Get Q-values
        q_values = self._get_q_values(observations)
        
        # Convert Q-values to action probabilities using softmax
        # (for visualization purposes)
        exp_q = np.exp(q_values - np.max(q_values))
        action_probs = exp_q / np.sum(exp_q)
        
        return {
            'q_values': q_values,
            'action_probs': action_probs,
            'best_action': np.argmax(q_values),
            'exploration_rate': self.model.exploration_rate
        }
    
    def set_exploration_rate(self, epsilon: float) -> None:
        """
        Manually set the exploration rate.
        
        Useful for:
        - Testing with specific exploration levels
        - Fine-tuning exploration during training
        
        Args:
            epsilon: Exploration rate (0 to 1)
        """
        if self.model is None:
            raise ValueError("Model not built.")
        
        self.model.exploration_rate = np.clip(epsilon, 0.0, 1.0)


class DQNTradingCallback(BaseCallback):
    """
    Custom callback for tracking DQN-specific metrics during training.
    
    Tracks:
    - Q-value statistics
    - Exploration rate
    - Replay buffer usage
    - Trading performance
    """
    
    def __init__(self, agent: DQNTradingAgent, verbose: int = 0):
        super().__init__(verbose)
        self.agent = agent
        self.episode_rewards = []
        self.episode_lengths = []
        self.q_value_history = []
        
    def _on_step(self) -> bool:
        """
        Called at each environment step.
        
        Returns:
            True to continue training, False to stop
        """
        # Track Q-values periodically
        if self.num_timesteps % 100 == 0:
            # Get a sample observation
            obs = self.locals.get('obs_tensor', None)
            if obs is not None:
                q_values = self.agent._get_q_values(obs[0].cpu().numpy())
                self.q_value_history.append({
                    'timestep': self.num_timesteps,
                    'mean_q': np.mean(q_values),
                    'max_q': np.max(q_values),
                    'exploration_rate': self.model.exploration_rate
                })
        
        # Check if episode ended
        if self.locals.get('dones', [False])[0]:
            info = self.locals.get('infos', [{}])[0]
            
            # Track episode metrics
            episode_reward = info.get('episode', {}).get('r', 0)
            episode_length = info.get('episode', {}).get('l', 0)
            
            if episode_reward != 0:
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
                    
                    # Get recent Q-value stats
                    if self.q_value_history:
                        recent_q = self.q_value_history[-1]
                        q_info = f"Max Q: {recent_q['max_q']:.2f}"
                    else:
                        q_info = ""
                    
                    if self.verbose > 0:
                        print(f"Episode {self.agent.episode_count} | "
                              f"Mean Reward: {mean_reward:.2f} | "
                              f"Epsilon: {self.model.exploration_rate:.3f} | "
                              f"{q_info}")
        
        return True
    
    def _on_training_end(self) -> None:
        """Called at the end of training."""
        if self.verbose > 0:
            print(f"\nDQN Training completed!")
            print(f"Total episodes: {self.agent.episode_count}")
            print(f"Mean reward (last 100): {np.mean(self.agent.episode_rewards[-100:]):.2f}")
            print(f"Final exploration rate: {self.model.exploration_rate:.3f}")


def create_dqn_agent(
    env: gym.Env,
    config: Optional[Dict[str, Any]] = None
) -> DQNTradingAgent:
    """
    Factory function to create a DQN agent with default or custom config.
    
    Args:
        env: Trading environment
        config: Optional configuration dictionary
        
    Returns:
        Configured DQNTradingAgent
    """
    default_config = {
        'name': 'dqn_trader',
        'learning_rate': 1e-4,
        'buffer_size': 100000,
        'learning_starts': 1000,
        'batch_size': 32,
        'tau': 1.0,
        'gamma': 0.99,
        'exploration_fraction': 0.1,
        'exploration_initial_eps': 1.0,
        'exploration_final_eps': 0.05,
        'verbose': 1
    }
    
    # Valid DQN parameters
    valid_params = {
        'name', 'learning_rate', 'buffer_size', 'learning_starts',
        'batch_size', 'tau', 'gamma', 'train_freq', 'gradient_steps',
        'exploration_fraction', 'exploration_initial_eps', 
        'exploration_final_eps', 'max_grad_norm', 'seed', 'device',
        'tensorboard_log', 'verbose'
    }
    
    if config:
        # Only update with valid DQN parameters
        filtered_config = {k: v for k, v in config.items() if k in valid_params}
        default_config.update(filtered_config)
    
    return DQNTradingAgent(env=env, **default_config)