# PyAutoGUI MCP Server

A Model Context Protocol (MCP) server that provides remote computer control capabilities using PyAutoGUI. This server enables AI agents and Claude Desktop to control a computer via keyboard and mouse automation, take screenshots, and perform various GUI interactions.

## Features

### Keyboard Control

- **keyboard_hotkey**: Execute keyboard shortcuts (e.g., Ctrl+C, Alt+Tab)
- **keyboard_type**: Type text strings with configurable intervals
- **keyboard_press**: Press and hold a key
- **keyboard_release**: Release a held key

### Mouse Control

- **mouse_click**: Perform left/right/middle mouse clicks
- **mouse_double_click**: Perform double clicks
- **mouse_right_click**: Perform right mouse clicks
- **mouse_move**: Move mouse cursor with animation
- **mouse_scroll**: Scroll mouse wheel
- **mouse_drag**: Drag from one point to another

### Screen Operations

- **take_screenshot**: Capture full screen or region screenshots
- **get_screen_size**: Get screen resolution
- **locate_image**: Find images on screen using template matching

## Safety Features

- **Coordinate Validation**: Ensures mouse coordinates are within screen bounds
- **Rate Limiting**: Prevents rapid-fire commands (100 actions per minute by default)
- **Failsafe**: PyAutoGUI's failsafe feature (move mouse to corner to stop)
- **Command Logging**: All commands are logged for debugging and security
- **Error Handling**: Graceful handling of PyAutoGUI exceptions

## Installation

### Prerequisites

- Python 3.12 or higher
- uv package manager
- Operating system support:
  - **Linux**: X11 display server required
  - **macOS**: Accessibility permissions may be needed
  - **Windows**: No additional requirements

### Install Dependencies

```bash
cd mcp_cu_server
uv sync
```

## Usage

### Starting the Server

```bash
cd mcp_cu_server
uv run python -m pyautogui_mcp_server.server
```

### With Configuration

```bash
uv run python -m pyautogui_mcp_server.server --config config.json
```

## Configuration

Example configuration (config.example.json):

```json
{
  "failsafe": true,
  "pause": 0.1,
  "rate_limit": {
    "max_actions_per_window": 100,
    "window_seconds": 60
  }
}
```

## API Reference

### Keyboard Tools

#### keyboard_hotkey

Execute keyboard shortcuts.

**Parameters:**

- `keys` (array): List of keys to press simultaneously

**Example:**

```json
{
  "name": "keyboard_hotkey",
  "arguments": {
    "keys": ["ctrl", "c"]
  }
}
```

#### keyboard_type

Type text strings.

**Parameters:**

- `text` (string): Text to type
- `interval` (number, optional): Delay between keystrokes

### Mouse Tools

#### mouse_click

Perform mouse click.

**Parameters:**

- `x` (integer): X coordinate
- `y` (integer): Y coordinate
- `clicks` (integer, optional): Number of clicks (default: 1)
- `button` (string, optional): Mouse button ("left", "right", "middle")

### Screen Tools

#### take_screenshot

Capture screen screenshot.

**Parameters:**

- `region` (array, optional): Region [x, y, width, height]

**Response:**

```json
{
  "success": true,
  "action": "take_screenshot",
  "image_data": "base64-encoded-image-data",
  "format": "PNG",
  "size": [1920, 1080],
  "timestamp": 1640995200.0
}
```

## Security Best Practices

### Network Security

- Run server on localhost (127.0.0.1) for local use
- Use VPN or SSH tunneling for remote access
- Consider implementing authentication for production use

### System Security

- Run with minimal required permissions
- Monitor server logs for suspicious activity
- Use rate limiting to prevent abuse
- Enable failsafe to allow emergency stops

## Troubleshooting

### Common Issues

#### Permission Denied (Linux)

```bash
sudo usermod -a -G input $USER
newgrp input
```

#### Display Not Found (Linux)

```bash
export DISPLAY=:0
```

#### Accessibility Permissions (macOS)

1. Open System Preferences -> Security & Privacy -> Privacy
2. Select "Accessibility" from the left panel
3. Add Terminal or your Python executable
4. Restart the application

## Development

### Project Structure

```
mcp_cu_server/
├── src/
│   └── pyautogui_mcp_server/
│       ├── __init__.py
│       ├── server.py          # Main MCP server
│       └── tools.py           # PyAutoGUI tools wrapper
├── pyproject.toml             # Project configuration
├── config.example.json        # Example configuration
└── README.md                  # This file
```

## License

This project is licensed under the MIT License.

## Changelog

### v0.1.0

- Initial implementation
- All basic PyAutoGUI tools
- Safety features and rate limiting
- Configuration system
- Comprehensive documentation
