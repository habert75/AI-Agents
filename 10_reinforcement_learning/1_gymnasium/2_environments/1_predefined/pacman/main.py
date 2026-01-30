import gymnasium as gym
import pygame
from dotenv import load_dotenv
import time
import ale_py
import sys

# Load environment variables
load_dotenv()

# Create the MsPacman environment first
env = gym.make('ALE/MsPacman-v5', render_mode='human')

# Initialize pygame after creating the environment
pygame.init()

# Create a small control window for keyboard input
# Position it to the side of the game window
import os
os.environ['SDL_VIDEO_WINDOW_POS'] = '50,50'
control_window = pygame.display.set_mode((300, 100))
pygame.display.set_caption("Pacman Controls - Click here to control")

# Reset the environment
observation, info = env.reset()

# Run the game loop
done = False
truncated = False
total_reward = 0
steps = 0
lives = 3
episode = 1
running = True
mode = "manual"  # Start in manual mode

print("Ms. Pacman Control:")
print("↑ ↓ ← → Arrow Keys: Move Pacman")
print("A: Switch to automatic mode (AI plays)")
print("M: Switch to manual mode")
print("R: Reset the game")
print("ESC or close window: Quit")
print("\nPacman Actions:")
print("NOOP=0, UP=1, RIGHT=2, LEFT=3, DOWN=4")
print("UPRIGHT=5, UPLEFT=6, DOWNRIGHT=7, DOWNLEFT=8")

print(f"\nStarting Episode {episode} in MANUAL mode")

# Track current direction for smoother control
current_direction = 0  # NOOP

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
                current_direction = 0
                print(f"\nReset! Starting Episode {episode}")
    
    # Update control window
    control_window.fill((30, 30, 30))
    font = pygame.font.Font(None, 24)
    text = font.render(f"Mode: {mode.upper()} | Score: {total_reward:.0f}", True, (255, 255, 255))
    control_window.blit(text, (10, 40))
    pygame.display.flip()
    
    # Get action based on mode
    if mode == "manual":
        # Get keyboard state for continuous control
        keys = pygame.key.get_pressed()
        
        # Update direction based on keys pressed
        if keys[pygame.K_UP] and keys[pygame.K_RIGHT]:
            current_direction = 5  # UPRIGHT
        elif keys[pygame.K_UP] and keys[pygame.K_LEFT]:
            current_direction = 6  # UPLEFT
        elif keys[pygame.K_DOWN] and keys[pygame.K_RIGHT]:
            current_direction = 7  # DOWNRIGHT
        elif keys[pygame.K_DOWN] and keys[pygame.K_LEFT]:
            current_direction = 8  # DOWNLEFT
        elif keys[pygame.K_UP]:
            current_direction = 1  # UP
        elif keys[pygame.K_RIGHT]:
            current_direction = 2  # RIGHT
        elif keys[pygame.K_LEFT]:
            current_direction = 3  # LEFT
        elif keys[pygame.K_DOWN]:
            current_direction = 4  # DOWN
        # If no key pressed, keep current direction (Pacman continues moving)
        
        action = current_direction
    else:
        # Automatic mode - random actions
        action = env.action_space.sample()
    
    # Take the action
    observation, reward, done, truncated, info = env.step(action)
    total_reward += reward
    steps += 1
    
    # Display game info
    if steps % 100 == 0:  # Print every 100 steps
        print(f"Steps: {steps}, Score: {total_reward:.0f}, Mode: {mode}")
    
    if reward > 0:
        if reward >= 200:  # Ate a power pellet
            print(f"POWER PELLET! +{reward} points")
        elif reward >= 50:  # Ate a ghost
            print(f"Ghost eaten! +{reward} points")
        elif reward >= 10:  # Ate a regular pellet
            pass  # Don't print for regular pellets to avoid spam
    
    # Check lives (Ms. Pacman specific)
    if 'ale.lives' in info and info['ale.lives'] < lives:
        lives = info['ale.lives']
        print(f"Life lost! Lives remaining: {lives}")
    
    if done or truncated:
        print(f"\nEpisode {episode} ended!")
        print(f"Final score: {total_reward}")
        print(f"Total steps: {steps}")
        print("\nPress R to play again or ESC to quit")
    
    # Small delay for smooth gameplay
    time.sleep(0.01)

# Close the environment
env.close()
pygame.quit()
sys.exit()