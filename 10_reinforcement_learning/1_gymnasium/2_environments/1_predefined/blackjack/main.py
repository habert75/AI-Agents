import gymnasium as gym
import pygame
from dotenv import load_dotenv
import sys
import signal

# Load environment variables
load_dotenv()


# Set up signal handler for clean exit
def signal_handler(sig, frame):
    print("\nClosing game...")
    env.close()
    pygame.quit()
    sys.exit(0)


signal.signal(signal.SIGINT, signal_handler)

try:
    # Initialize pygame
    pygame.init()

    # Create the Blackjack environment
    env = gym.make("Blackjack-v1", render_mode="human")

    # Reset the environment
    observation, info = env.reset()

    # Run the game loop
    done = False
    truncated = False
    total_reward = 0

    print("Starting Blackjack game...")
    print("Actions: 0 = Stand, 1 = Hit")
    print("Press Ctrl+C to quit at any time")

    while not (done or truncated):
        # Check for pygame events to handle window close
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                raise KeyboardInterrupt

        # Display current state
        print(f"\nCurrent observation: {observation}")
        print(
            f"Player sum: {observation[0]}, Dealer showing: {observation[1]}, Usable ace: {observation[2]}"
        )

        # Get action from user
        try:
            action = int(input("Enter action (0=Stand, 1=Hit): "))
            if action not in [0, 1]:
                print("Invalid action! Please enter 0 or 1.")
                continue
        except ValueError:
            print("Invalid input! Please enter 0 or 1.")
            continue
        except (KeyboardInterrupt, EOFError):
            raise KeyboardInterrupt

        # Take the action
        observation, reward, terminated, truncated, info = env.step(action)
        total_reward += reward

        if reward != 0:
            print(f"Reward: {reward}")

    print(f"\nGame over! Total reward: {total_reward}")
    print(f"Final observation: {observation}")
    print(f"Info: {info}")

except KeyboardInterrupt:
    print("\nGame interrupted by user")
except Exception as e:
    print(f"Error: {e}")
finally:
    # Always ensure cleanup
    try:
        env.close()
    except:
        pass
    pygame.quit()
