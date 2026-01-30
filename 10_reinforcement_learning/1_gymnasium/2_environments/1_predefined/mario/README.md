# Mario Game Environment

This project uses Gymnasium to run a retro-style game environment.

## Note on Super Mario Bros

The gym-super-mario-bros package has compatibility issues with Python 3.12 due to integer overflow errors in the nes-py dependency. 

To run Super Mario Bros, you have these options:

1. **Use Python 3.8 or 3.9** (recommended)
   ```bash
   uv python install 3.9
   uv venv --python 3.9
   ```

2. **Try specific package versions**
   ```bash
   uv add 'gym-super-mario-bros==7.3.0' 'nes-py==8.1.0'
   ```

3. **Use the alternative Atari Adventure game** (current implementation)

## Running the Game

```bash
# Activate the virtual environment
source .venv/bin/activate

# Run the game
python main.py
```

## Dependencies

- gymnasium
- pygame  
- python-dotenv
- ale-py (for Atari games)
- gym-super-mario-bros (currently has compatibility issues)

## Game Controls

The current implementation uses random actions for demonstration. To add manual controls, modify the action selection in main.py.