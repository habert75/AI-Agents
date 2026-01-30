# LangGraph Plan-Execute Agent

A sophisticated Windows automation agent that uses a plan-execute pattern to break down complex tasks into manageable steps. The agent creates a plan, executes each step, and dynamically replans based on results.

## Features

- **Plan-Execute Architecture**: Separates planning from execution for better task management
- **Dynamic Replanning**: Adapts plan based on execution results and screen state
- **Visual Understanding**: Uses OmniParser for UI element detection and interaction
- **Multi-step Tasks**: Handles complex workflows requiring multiple actions
- **Smart Recovery**: Replans when steps fail or unexpected states occur
- **Comprehensive Logging**: Detailed logs with screenshots for each step

## How It Works

1. **Planning Phase**: Analyzes the task and current screen to create a step-by-step plan
2. **Execution Phase**: Executes each step using computer control tools
3. **Replanning Phase**: Evaluates results and decides to continue, replan, or complete
4. **Iteration**: Continues until task is complete or max iterations reached

## Installation

1. **Prerequisites**:

   - Python 3.10+
   - Windows OS
   - OmniParser API running on `http://127.0.0.1:8500`
   - MCP server running on `http://127.0.0.1:3000`

2. **Setup**:

   ```bash
   # Clone the repository
   git clone <repository-url>
   cd langraph_agent_planexecute

   # Install uv if not already installed
   pip install uv

   # Create virtual environment and install dependencies
   uv venv
   uv sync
   ```

3. **Configure API Keys**:

   ```bash
   # Set your OpenAI API key
   export OPENAI_API_KEY="your-api-key"

   # Or for Azure OpenAI
   export AZURE_OPENAI_API_KEY="your-api-key"
   export AZURE_OPENAI_ENDPOINT="your-endpoint"
   ```

## Usage

Basic command structure:

```bash
uv run main.py --task "Your task description" [options]
```

### Options

- `--task`: The task to perform (required)
- `--max-replans`: Maximum number of replanning attempts (default: 3)
- `--max-execution-iterations`: Max iterations per execution step (default: 10)
- `--verbose`: Enable verbose logging

## Examples

### Example 1: Create and Save a Text File

Open notepad, write a message, and save it to a specific location.

```bash
uv run main.py --task "Open notepad and write message 'Hello world'. Save it into disk C:\Users\Lukas\Documents\aaa.txt. Validate that the file was created." --max-replans 15 --max-execution-iterations 5
```

Expected behavior:

1. Opens Notepad using Win+R
2. Types the message
3. Saves using Ctrl+S
4. Navigates to the correct folder
5. Enters filename and saves
6. Validates file creation

### Example 2: Multi-Application Workflow

Create a shopping list in Notepad and calculate the total price in Calculator.

```bash
uv run main.py --task "Create a shopping list in Notepad with: Apples $3, Bananas $2, Milk $4. Save it as shopping.txt. Then open Calculator and calculate the total cost."
```

Expected behavior:

1. Opens Notepad
2. Creates formatted shopping list
3. Saves the file
4. Opens Calculator
5. Adds up all prices
6. Shows the total

### Example 3: File Organization

Organize files in a folder by creating subfolders.

```bash
uv run main.py --task "Open File Explorer, navigate to Documents, create a new folder called 'Project_2024', then create three subfolders inside it: 'Documents', 'Images', and 'Code'." --max-replans 15 --max-execution-iterations 5
```

Expected behavior:

1. Opens File Explorer
2. Navigates to Documents
3. Creates main project folder
4. Creates three subfolders with proper names

### Example 4: System Information Gathering

Collect system information and save it to a file.

```bash
uv run main.py --task "Open System Information app, take a screenshot of the system summary, then open Paint and paste the screenshot. Save it as system_info.png in Pictures folder."
```

Expected behavior:

1. Opens System Information (Win+R → msinfo32)
2. Takes screenshot of summary
3. Opens Paint
4. Pastes screenshot
5. Saves to Pictures folder

### Example 5: Drawing Task

Create a simple drawing in Paint.

```bash
uv run main.py --task "Open Paint, draw a red circle in the center, add a blue square on the left, and a green triangle on the right. Save as shapes.png." --max-replans 10
```

Expected behavior:

1. Opens Paint
2. Selects circle tool and red color
3. Draws circle in center
4. Draws blue square on left
5. Draws green triangle on right
6. Saves the artwork

### Example 6: Web Browser Task

Open a browser and perform a search.

```bash
uv run main.py --task "Open Microsoft Edge browser, navigate to google.com, search for 'weather today', and take a screenshot of the results."
```

Expected behavior:

1. Opens Edge browser
2. Types google.com in address bar
3. Searches for weather
4. Takes screenshot of results

### Example 7: Complex Data Entry

Fill out a form-like structure in Notepad.

```bash
uv run main.py --task "Open Notepad and create a contact form with the following fields filled: Name: John Doe, Email: john@example.com, Phone: 555-1234, Message: Looking forward to the meeting. Save as contact_form.txt"
```

Expected behavior:

1. Opens Notepad
2. Creates structured form layout
3. Fills in all fields
4. Formats properly
5. Saves with specified filename

## Architecture

### State Management

The agent uses `PlanExecuteState` to track:

- Original task
- Current plan and step index
- Execution results
- Screen state (screenshot, parsed elements)
- Replan count and continuation flags

### Node Types

1. **Plan Node**: Creates initial step-by-step plan
2. **Execute Node**: Executes current step using tools
3. **Replanner Node**: Analyzes results and decides next action

### Tools Available

- **click_tool**: Click on UI elements
- **type_tool**: Type text
- **key_tool**: Press keyboard shortcuts
- **wait_tool**: Wait for conditions
- **scroll_tool**: Scroll in windows
- **take_screenshot**: Capture screen state

## Logging

Logs are saved in `agent_logs_planexecute/` with:

- Session metadata
- Step-by-step summaries
- Screenshots (original and annotated)
- Parsed UI elements
- LLM interactions

Structure:

```
agent_logs_planexecute/
└── YYYYMMDD_HHMMSS/
    ├── session_metadata.json
    ├── session_report.md
    └── steps/
        └── step_XXXX/
            ├── step_summary.json
            ├── screenshot_original.png
            ├── screenshot_annotated.png
            └── parsed_elements.json
```

## Troubleshooting

### Common Issues

1. **"OmniParser API error"**

   - Ensure OmniParser is running on port 8500
   - Check if the API is accessible

2. **"MCP connection failed"**

   - Verify MCP server is running on port 3000
   - Check firewall settings

3. **"Plan execution stuck"**

   - Increase `--max-replans` for complex tasks
   - Check if UI elements are being detected correctly

4. **"Coordinates out of bounds"**
   - Agent now handles normalized coordinates correctly
   - Ensure screen resolution is detected properly

### Debug Tips

1. **Enable verbose logging**:

   ```bash
   uv run main.py --task "your task" --verbose
   ```

2. **Check step logs**:

   - Look in `agent_logs_planexecute/[session]/steps/`
   - Review `parsed_elements.json` for UI detection
   - Check annotated screenshots for element IDs

3. **Adjust parameters**:
   - Increase `--max-replans` for tasks requiring more attempts
   - Increase `--max-execution-iterations` for complex individual steps

## Best Practices

1. **Task Description**:

   - Be specific about applications to use
   - Include validation requirements
   - Specify exact file paths and names

2. **Performance**:

   - The agent prioritizes keyboard shortcuts over mouse clicks
   - Complex tasks may require higher replan limits
   - Image resizing reduces API costs by ~72%

3. **Reliability**:
   - Agent validates action success before proceeding
   - Dynamic replanning handles unexpected states
   - Comprehensive error handling throughout

## Differences from ReAct Agent

| Feature     | Plan-Execute                             | ReAct                      |
| ----------- | ---------------------------------------- | -------------------------- |
| Planning    | Upfront planning with dynamic replanning | Continuous reasoning       |
| Execution   | Executes predefined steps                | Decides actions on-the-fly |
| Flexibility | Structured approach                      | More adaptive              |
| Best for    | Multi-step workflows                     | Exploratory tasks          |
| Replanning  | Explicit replanning phase                | Implicit in reasoning      |

## Contributing

When contributing:

1. Follow existing code patterns
2. Add tests for new features
3. Update documentation
4. Ensure proper error handling
5. Test with various screen resolutions

## License

[Your License Here]
