import gymnasium as gym
import pygame
from dotenv import load_dotenv
import time
import ale_py
import sys
import os

# Load environment variables
load_dotenv()

# Create the Tetris environment first
env = gym.make('ALE/Tetris-v5', render_mode='human')

# Initialize pygame after creating the environment
pygame.init()

# Create a small control window for keyboard input
os.environ['SDL_VIDEO_WINDOW_POS'] = '50,50'
control_window = pygame.display.set_mode((350, 150))
pygame.display.set_caption("Tetris Controls - Click here to control")

# Reset the environment
observation, info = env.reset()

# Run the game loop
done = False
truncated = False
total_reward = 0
steps = 0
lines_cleared = 0
level = 0
episode = 1
running = True
mode = "manual"  # Start in manual mode

print("Tetris Control:")
print("← → Arrow Keys: Move left/right")
print("↑ Arrow Key: Rotate piece")
print("↓ Arrow Key: Soft drop (faster fall)")
print("Space: Hard drop (instant drop)")
print("A: Switch to automatic mode (AI plays)")
print("M: Switch to manual mode")
print("R: Reset the game")
print("ESC or close window: Quit")

print(f"\nStarting Episode {episode} in MANUAL mode")

# For Tetris, these are the main actions:
# 0 = NOOP (do nothing)
# 1 = FIRE (rotate in Tetris)
# 2 = UP (not used in Tetris)
# 3 = RIGHT
# 4 = LEFT
# 5 = DOWN (soft drop)

last_action_time = 0
action_delay = 0.05  # Delay between actions for smoother control

while running:
    current_time = time.time()
    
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
                lines_cleared = 0
                level = 0
                episode += 1
                print(f"\nReset! Starting Episode {episode}")
    
    # Update control window
    control_window.fill((30, 30, 30))
    font = pygame.font.Font(None, 20)
    
    # Display info
    texts = [
        f"Mode: {mode.upper()}",
        f"Score: {total_reward:.0f}",
        f"Lines: {lines_cleared}",
        f"Level: {level}",
        f"Steps: {steps}"
    ]
    
    y_offset = 10
    for text in texts:
        text_surface = font.render(text, True, (255, 255, 255))
        control_window.blit(text_surface, (10, y_offset))
        y_offset += 25
    
    pygame.display.flip()
    
    # Get action based on mode
    action = 0  # Default to NOOP
    
    if mode == "manual" and current_time - last_action_time > action_delay:
        # Get keyboard state for continuous control
        keys = pygame.key.get_pressed()
        
        # Handle movement and rotation
        if keys[pygame.K_LEFT]:
            action = 4  # LEFT
            last_action_time = current_time
        elif keys[pygame.K_RIGHT]:
            action = 3  # RIGHT
            last_action_time = current_time
        elif keys[pygame.K_UP]:
            action = 1  # FIRE (rotate)
            last_action_time = current_time
        elif keys[pygame.K_DOWN]:
            action = 5  # DOWN (soft drop)
            last_action_time = current_time - action_delay * 0.5  # Faster repeat for down
        elif keys[pygame.K_SPACE]:
            # Hard drop - keep pressing down
            action = 5  # DOWN
            last_action_time = current_time - action_delay * 0.9  # Very fast repeat
    elif mode == "auto":
        # Automatic mode - random actions with some intelligence
        if steps % 3 == 0:  # Don't act every frame
            # Prefer moving and rotating over doing nothing
            action_weights = [0.1, 0.3, 0.1, 0.2, 0.2, 0.1]  # NOOP, FIRE, UP, RIGHT, LEFT, DOWN
            action = env.action_space.sample()
    
    # Take the action
    observation, reward, done, truncated, info = env.step(action)
    total_reward += reward
    steps += 1
    
    # Track lines cleared (reward is usually based on lines)
    if reward > 0:
        if reward >= 40:  # Tetris (4 lines)
            print(f"TETRIS! +{reward} points")
            lines_cleared += 4
        elif reward >= 12:  # 3 lines
            print(f"Triple! +{reward} points")
            lines_cleared += 3
        elif reward >= 3:  # 2 lines
            print(f"Double! +{reward} points")
            lines_cleared += 2
        elif reward >= 1:  # 1 line
            lines_cleared += 1
        
        # Update level (every 10 lines)
        level = lines_cleared // 10
    
    # Display periodic updates
    if steps % 300 == 0:  # Every 300 steps
        print(f"Progress - Score: {total_reward:.0f}, Lines: {lines_cleared}, Level: {level}")
    
    if done or truncated:
        print(f"\nGame Over!")
        print(f"Final score: {total_reward:.0f}")
        print(f"Lines cleared: {lines_cleared}")
        print(f"Level reached: {level}")
        print(f"Total steps: {steps}")
        print("\nPress R to play again or ESC to quit")
    
    # Small delay for smooth gameplay
    time.sleep(0.01)

# Close the environment
env.close()
pygame.quit()
sys.exit()