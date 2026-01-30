# Running Notebooks

## Option 1: Direct VSCode Integration (Recommended)

```bash
# From the project root directory (10_rl_agent)
uv venv --seed
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv sync

# Install Jupyter in the virtual environment
uv pip install jupyter ipykernel

# Register the kernel (make sure venv is activated!)
python -m ipykernel install --user --name=rl_trading --display-name="RL Trading"
```

Then in VSCode:

1. Open any notebook file
2. Click "Select Kernel" in the top right
3. Choose "RL Trading" from the list (you may need to refresh the kernel list)
4. Run cells directly in VSCode

**Note**: If you don't see "RL Trading" in the list:

- Click the refresh button (🔄) in the kernel picker
- Or select "Select Another Kernel" → "Python Environments" → choose the `.venv` Python interpreter
- Restart VSCode if needed

### Alternative: Use the venv directly (Simplest)

If the above doesn't work, you can simply:

1. Make sure the virtual environment is activated: `source .venv/bin/activate`
2. In VSCode, open a notebook
3. Click "Select Kernel" → "Python Environments"
4. Choose the Python interpreter from `.venv/bin/python` (it should show the full path)
5. This will use the project's virtual environment directly without creating a named kernel

## Option 2: Jupyter Lab Server

If you prefer using Jupyter Lab in browser or need to connect from VSCode to external server:

```bash
# From the project root directory
uv run --with jupyter jupyter lab --NotebookApp.token='' --NotebookApp.password=''
```

This disables authentication which resolves the 403 errors. For production use, set a password instead:

```bash
# Set a password (one-time setup)
uv run --with jupyter jupyter notebook password

# Then run with password authentication
uv run --with jupyter jupyter lab
```

## Option 3: VSCode with External Jupyter Server (Original Method)

If you need token authentication:

```bash
# Start Jupyter with explicit settings
uv run --with jupyter jupyter lab --NotebookApp.allow_origin='*' --NotebookApp.disable_check_xsrf=True
```

Then in VSCode:

1. Copy the full URL with token from terminal (e.g., `http://127.0.0.1:8888/lab?token=...`)
2. Open notebook → Select Kernel → Select Another Kernel → Existing Jupyter Server
3. Paste the FULL URL including the token
4. Press Enter

## Troubleshooting

If you see 403 errors:

- Make sure you're using the full URL with token
- Try Option 1 (direct VSCode integration) instead
- Check that no other Jupyter servers are running on port 8888
- Restart VSCode after setting up the kernel
