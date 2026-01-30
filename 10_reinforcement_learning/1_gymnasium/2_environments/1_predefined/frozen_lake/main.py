import gymnasium as gym
import pygame
from dotenv import load_dotenv
import time
import sys

# Load environment variables
load_dotenv()

# Initialize pygame for keyboard input
pygame.init()
screen = pygame.display.set_mode((400, 150))
pygame.display.set_caption("Frozen Lake - Use Arrow Keys to Move")

# Create the FrozenLake environment
# is_slippery=False gives you perfect control (deterministic movement)
# is_slippery=True is the default (stochastic movement - realistic ice physics)
is_slippery = True  # Change to False for perfect control
env = gym.make('FrozenLake-v1', render_mode='human', is_slippery=is_slippery)

# Reset the environment
observation, info = env.reset()

# Run the game loop
done = False
truncated = False
total_reward = 0
steps = 0
episode = 1
running = True
last_action = None
mode = "manual"  # Start in manual mode

print("Frozen Lake Control:")
print("↑ ↓ ← → Arrow Keys: Move in that direction")
print("A: Switch to automatic mode (random actions)")
print("M: Switch to manual mode")
print("R: Reset the game")
print("S: Toggle slippery mode")
print("ESC or close window: Quit")
print("\nMap Legend:")
print("S = Start (blue)")
print("F = Frozen/Safe (white)")  
print("H = Hole/Danger (black)")
print("G = Goal (yellow)")
if is_slippery:
    print("\n⚠️  SLIPPERY MODE ON: Ice physics active! You have only 33% chance to move where intended.")
    print("The other 66% you'll slip perpendicular to your intended direction.")
    print("Press 'S' to toggle slippery mode off for perfect control.")
else:
    print("\n✓ SLIPPERY MODE OFF: You have perfect control over movement.")
    print("Press 'S' to toggle slippery mode on for realistic ice physics.")

print(f"\nStarting Episode {episode} in MANUAL mode")

# Map size (4x4 grid)
MAP_SIZE = 4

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
                done = False
                truncated = False
                total_reward = 0
                steps = 0
                episode += 1
                last_action = None
                print(f"\nReset! Starting Episode {episode}")
            elif event.key == pygame.K_s:
                # Toggle slippery mode
                is_slippery = not is_slippery
                env.close()
                env = gym.make('FrozenLake-v1', render_mode='human', is_slippery=is_slippery)
                observation, info = env.reset()
                done = False
                truncated = False
                total_reward = 0
                steps = 0
                episode += 1
                last_action = None
                if is_slippery:
                    print("\n⚠️  SLIPPERY MODE ON: Ice physics active! Movement is now stochastic.")
                else:
                    print("\n✓ SLIPPERY MODE OFF: You now have perfect control!")
                print(f"Starting Episode {episode}")
            elif mode == "manual" and not (done or truncated):
                # Handle movement keys in manual mode
                if event.key == pygame.K_LEFT:
                    last_action = 0  # Left
                elif event.key == pygame.K_DOWN:
                    last_action = 1  # Down
                elif event.key == pygame.K_RIGHT:
                    last_action = 2  # Right
                elif event.key == pygame.K_UP:
                    last_action = 3  # Up
    
    # Update pygame display
    pygame.display.flip()
    
    # Take action if one was selected
    if last_action is not None and not (done or truncated):
        # Convert position to row/col
        row = observation // MAP_SIZE
        col = observation % MAP_SIZE
        
        action_names = {0: "LEFT", 1: "DOWN", 2: "RIGHT", 3: "UP"}
        print(f"\nPosition: ({row},{col}), Intended action: {action_names[last_action]}")
        
        # Take the action
        observation, reward, done, truncated, info = env.step(last_action)
        total_reward += reward
        steps += 1
        
        # Show new position and check if we slipped
        new_row = observation // MAP_SIZE
        new_col = observation % MAP_SIZE
        
        # Calculate expected position without slipping
        expected_row, expected_col = row, col
        if last_action == 0:  # LEFT
            expected_col = max(0, col - 1)
        elif last_action == 1:  # DOWN
            expected_row = min(MAP_SIZE - 1, row + 1)
        elif last_action == 2:  # RIGHT
            expected_col = min(MAP_SIZE - 1, col + 1)
        elif last_action == 3:  # UP
            expected_row = max(0, row - 1)
        
        # Check if we slipped
        if is_slippery and (new_row != expected_row or new_col != expected_col):
            print(f"New position: ({new_row},{new_col}) - You SLIPPED on the ice!")
        else:
            print(f"New position: ({new_row},{new_col})")
        
        if reward > 0:
            print(f"SUCCESS! Reached the goal! Reward: {reward}")
        elif done and reward == 0:
            print("FAIL! Fell into a hole!")
        
        last_action = None  # Reset action
        
        # Small delay for rendering
        time.sleep(0.3)
    
    # Automatic mode
    if mode == "auto" and not (done or truncated):
        action = env.action_space.sample()
        observation, reward, done, truncated, info = env.step(action)
        total_reward += reward
        steps += 1
        
        if steps % 10 == 0:
            print(f"Auto mode - Steps: {steps}")
        
        time.sleep(0.1)
    
    # Check if episode ended
    if done or truncated:
        if last_action is None:  # Only print once
            print(f"\nEpisode {episode} ended!")
            print(f"Total reward: {total_reward}")
            print(f"Total steps: {steps}")
            print(f"Success: {'Yes' if total_reward > 0 else 'No'}")
            print("\nPress R to play again or ESC to quit")

# Close the environment
env.close()
pygame.quit()
sys.exit()