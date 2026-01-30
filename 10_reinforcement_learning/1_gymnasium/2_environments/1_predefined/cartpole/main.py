import gymnasium as gym
import pygame
import sys
import time
import numpy as np

# Initialize pygame for keyboard input
pygame.init()
screen = pygame.display.set_mode((400, 100))
pygame.display.set_caption("CartPole Control - Use Left/Right Arrow Keys")

# Create CartPole with custom parameters for more lenient termination
env = gym.make("CartPole-v1", render_mode="human")

# Modify the environment's termination thresholds
# Default values: x_threshold=2.4, theta_threshold=12 degrees (0.209 radians)
# We'll make them more lenient
env.unwrapped.x_threshold = 4.8  # Double the position limit (was 2.4)
env.unwrapped.theta_threshold_radians = 45 * (np.pi / 180)  # 45 degrees instead of 12

observation, info = env.reset()

print("CartPole Control (Extended Limits):")
print("← Left Arrow: Push cart left")
print("→ Right Arrow: Push cart right")
print("A: Switch to automatic mode (random actions)")
print("M: Switch to manual mode")
print("R: Reset the game")
print("ESC or close window: Quit")
print("\nExtended limits:")
print(f"- Position limit: ±{env.unwrapped.x_threshold:.1f} (default was ±2.4)")
print(f"- Angle limit: ±{env.unwrapped.theta_threshold_radians * 180 / np.pi:.0f}° (default was ±12°)")

mode = "manual"  # Start in manual mode
total_reward = 0
episode = 1
steps = 0
running = True

print(f"\nStarting Episode {episode} in MANUAL mode")

while running:
    # Handle pygame events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_a:
                mode = "auto"
                print("\nSwitched to AUTOMATIC mode")
            elif event.key == pygame.K_m:
                mode = "manual"
                print("\nSwitched to MANUAL mode")
            elif event.key == pygame.K_r:
                observation, info = env.reset()
                total_reward = 0
                steps = 0
                episode += 1
                print(f"\nReset! Starting Episode {episode}")
    
    # Update pygame display
    pygame.display.flip()
    
    # Get action based on mode
    if mode == "manual":
        # Get keyboard state
        keys = pygame.key.get_pressed()
        
        # CartPole has discrete actions: 0 (left) or 1 (right)
        if keys[pygame.K_LEFT]:
            action = 0  # Push cart left
        elif keys[pygame.K_RIGHT]:
            action = 1  # Push cart right
        else:
            # No key pressed - try to balance based on pole angle
            # If pole is tilting right (positive angle), push right to catch it
            pole_angle = observation[2]
            action = 1 if pole_angle > 0 else 0
    else:
        # Automatic mode - random actions
        action = env.action_space.sample()
    
    # Take the action
    observation, reward, terminated, truncated, info = env.step(action)
    total_reward += reward
    steps += 1
    
    # Display info every 50 steps
    if steps % 50 == 0:
        cart_pos = observation[0]
        pole_angle = observation[2] * 180 / np.pi  # Convert to degrees
        print(f"Steps: {steps}, Reward: {total_reward:.0f}, Mode: {mode}, "
              f"Pos: {cart_pos:+.2f}/{env.unwrapped.x_threshold:.1f}, "
              f"Angle: {pole_angle:+.1f}°/{env.unwrapped.theta_threshold_radians * 180 / np.pi:.0f}°")
    
    if terminated or truncated:
        print(f"\nEpisode {episode} ended! Total reward: {total_reward}, Steps: {steps}")
        observation, info = env.reset()
        total_reward = 0
        steps = 0
        episode += 1
        print(f"\nStarting Episode {episode}")
    
    # Small delay for smoother visualization
    time.sleep(0.02)

env.close()
pygame.quit()
sys.exit()
