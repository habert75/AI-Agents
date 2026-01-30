import gymnasium as gym
from dotenv import load_dotenv
import time
import ale_py
import pygame
import sys
import os

# Load environment variables
load_dotenv()

# Set SDL environment variables for WSL2
os.environ['SDL_VIDEO_WINDOW_POS'] = '100,100'
# Try to set a smaller zoom factor for the Atari rendering
os.environ['ALE_DISPLAY_SCREEN_ZOOM'] = '2.0'  # Default is often 4.0, this makes it smaller

# Initialize pygame for keyboard input
pygame.init()
screen = pygame.display.set_mode((200, 100))
pygame.display.set_caption("Mario Bros - Use Arrow Keys and Space")

try:
    # Create the Atari Mario Bros environment
    env = gym.make("ALE/MarioBros-v5", render_mode="human")
    
    
    observation, info = env.reset()
    
    print("Starting Mario Bros (Atari version)!")
    print("\nControls:")
    print("← → Arrow Keys: Move left/right")
    print("↑ Arrow Key: Jump")
    print("Space: Action button")
    print("ESC: Quit")
    print("\nAction mapping for Mario Bros:")
    print("0: NOOP, 1: Fire, 2: Up, 3: Right, 4: Left, 5: Down")
    print("6: Up-Right, 7: Up-Left, 8: Down-Right, 9: Down-Left")
    print("10: Up-Fire, 11: Right-Fire, 12: Left-Fire, 13: Down-Fire")
    print("14: Up-Right-Fire, 15: Up-Left-Fire, 16: Down-Right-Fire, 17: Down-Left-Fire")
    
    total_reward = 0
    steps = 0
    
    while True:
        # Handle pygame events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                env.close()
                pygame.quit()
                sys.exit()
        
        # Update pygame display (required for event processing)
        pygame.display.flip()
        
        # Get keyboard state
        keys = pygame.key.get_pressed()
        
        # Map keys to actions
        action = 0  # NOOP by default
        
        if keys[pygame.K_ESCAPE]:
            break
        elif keys[pygame.K_UP] and keys[pygame.K_RIGHT] and keys[pygame.K_SPACE]:
            action = 14  # Up-Right-Fire
        elif keys[pygame.K_UP] and keys[pygame.K_LEFT] and keys[pygame.K_SPACE]:
            action = 15  # Up-Left-Fire
        elif keys[pygame.K_DOWN] and keys[pygame.K_RIGHT] and keys[pygame.K_SPACE]:
            action = 16  # Down-Right-Fire
        elif keys[pygame.K_DOWN] and keys[pygame.K_LEFT] and keys[pygame.K_SPACE]:
            action = 17  # Down-Left-Fire
        elif keys[pygame.K_UP] and keys[pygame.K_SPACE]:
            action = 10  # Up-Fire
        elif keys[pygame.K_RIGHT] and keys[pygame.K_SPACE]:
            action = 11  # Right-Fire
        elif keys[pygame.K_LEFT] and keys[pygame.K_SPACE]:
            action = 12  # Left-Fire
        elif keys[pygame.K_DOWN] and keys[pygame.K_SPACE]:
            action = 13  # Down-Fire
        elif keys[pygame.K_UP] and keys[pygame.K_RIGHT]:
            action = 6  # Up-Right
        elif keys[pygame.K_UP] and keys[pygame.K_LEFT]:
            action = 7  # Up-Left
        elif keys[pygame.K_DOWN] and keys[pygame.K_RIGHT]:
            action = 8  # Down-Right
        elif keys[pygame.K_DOWN] and keys[pygame.K_LEFT]:
            action = 9  # Down-Left
        elif keys[pygame.K_SPACE]:
            action = 1  # Fire
        elif keys[pygame.K_UP]:
            action = 2  # Up
        elif keys[pygame.K_RIGHT]:
            action = 3  # Right
        elif keys[pygame.K_LEFT]:
            action = 4  # Left
        elif keys[pygame.K_DOWN]:
            action = 5  # Down
        
        # Take action
        observation, reward, terminated, truncated, info = env.step(action)
        total_reward += reward
        steps += 1
        
        # Display info
        if reward != 0:
            print(f"Reward: {reward}, Total: {total_reward}")
        
        if terminated or truncated:
            print(f"\nGame Over! Total reward: {total_reward}, Steps: {steps}")
            observation, info = env.reset()
            total_reward = 0
            steps = 0
            print("\nNew game started!")
        
        # Small delay for smooth gameplay
        time.sleep(0.02)
    
    env.close()
    pygame.quit()
    
except Exception as e:
    print(f"Error: {e}")
    pygame.quit()