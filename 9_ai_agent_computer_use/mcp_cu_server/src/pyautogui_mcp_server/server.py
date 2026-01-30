"""PyAutoGUI MCP Server - Main server implementation."""

import contextlib
import json
import logging
import os
from collections.abc import AsyncIterator
from typing import Any, Dict, List

import uvicorn
from pydantic import AnyUrl
from starlette.applications import Starlette
from starlette.routing import Mount
from starlette.types import Receive, Scope, Send

# MCP
import mcp.types as types
from mcp.server.lowlevel import Server
from mcp.server.lowlevel.helper_types import ReadResourceContents
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager

from .tools import PyAutoGUITools

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PyAutoGUIServer:
    """PyAutoGUI MCP Server."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize the server with configuration."""
        self.config = config or {}
        self.tools = PyAutoGUITools(config)
        self.server = Server("pyautogui-mcp-server")
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup MCP handlers."""
        
        @self.server.list_tools()
        async def list_tools() -> List[types.Tool]:
            """List all available PyAutoGUI tools."""
            return [
                # Keyboard tools
                types.Tool(
                    name="keyboard_hotkey",
                    description="Execute keyboard shortcuts (e.g., Ctrl+C, Alt+Tab)",
                    inputSchema={
                        "type": "object",
                        "required": ["keys"],
                        "properties": {
                            "keys": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of keys to press simultaneously (e.g., ['ctrl', 'c'])"
                            }
                        }
                    }
                ),
                types.Tool(
                    name="keyboard_type",
                    description="Type text strings",
                    inputSchema={
                        "type": "object",
                        "required": ["text"],
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "Text to type"
                            },
                            "interval": {
                                "type": "number",
                                "description": "Optional delay between keystrokes in seconds",
                                "default": 0.0
                            }
                        }
                    }
                ),
                types.Tool(
                    name="keyboard_press",
                    description="Press and hold a key",
                    inputSchema={
                        "type": "object",
                        "required": ["key"],
                        "properties": {
                            "key": {
                                "type": "string",
                                "description": "Key to press and hold"
                            }
                        }
                    }
                ),
                types.Tool(
                    name="keyboard_release",
                    description="Release a held key",
                    inputSchema={
                        "type": "object",
                        "required": ["key"],
                        "properties": {
                            "key": {
                                "type": "string",
                                "description": "Key to release"
                            }
                        }
                    }
                ),
                
                # Mouse tools
                types.Tool(
                    name="mouse_click",
                    description="Perform mouse click",
                    inputSchema={
                        "type": "object",
                        "required": ["x", "y"],
                        "properties": {
                            "x": {"type": "integer", "description": "X coordinate"},
                            "y": {"type": "integer", "description": "Y coordinate"},
                            "clicks": {"type": "integer", "description": "Number of clicks", "default": 1},
                            "button": {"type": "string", "enum": ["left", "right", "middle"], "default": "left"}
                        }
                    }
                ),
                types.Tool(
                    name="mouse_double_click",
                    description="Perform double click",
                    inputSchema={
                        "type": "object",
                        "required": ["x", "y"],
                        "properties": {
                            "x": {"type": "integer", "description": "X coordinate"},
                            "y": {"type": "integer", "description": "Y coordinate"}
                        }
                    }
                ),
                types.Tool(
                    name="mouse_right_click",
                    description="Perform right mouse click",
                    inputSchema={
                        "type": "object",
                        "required": ["x", "y"],
                        "properties": {
                            "x": {"type": "integer", "description": "X coordinate"},
                            "y": {"type": "integer", "description": "Y coordinate"}
                        }
                    }
                ),
                types.Tool(
                    name="mouse_move",
                    description="Move mouse cursor",
                    inputSchema={
                        "type": "object",
                        "required": ["x", "y"],
                        "properties": {
                            "x": {"type": "integer", "description": "X coordinate"},
                            "y": {"type": "integer", "description": "Y coordinate"},
                            "duration": {"type": "number", "description": "Animation duration in seconds", "default": 0.0}
                        }
                    }
                ),
                types.Tool(
                    name="mouse_scroll",
                    description="Scroll mouse wheel",
                    inputSchema={
                        "type": "object",
                        "required": ["x", "y", "clicks"],
                        "properties": {
                            "x": {"type": "integer", "description": "X coordinate"},
                            "y": {"type": "integer", "description": "Y coordinate"},
                            "clicks": {"type": "integer", "description": "Scroll amount (positive/negative for direction)"}
                        }
                    }
                ),
                types.Tool(
                    name="mouse_drag",
                    description="Drag from one point to another",
                    inputSchema={
                        "type": "object",
                        "required": ["from_x", "from_y", "to_x", "to_y"],
                        "properties": {
                            "from_x": {"type": "integer", "description": "Starting X coordinate"},
                            "from_y": {"type": "integer", "description": "Starting Y coordinate"},
                            "to_x": {"type": "integer", "description": "Ending X coordinate"},
                            "to_y": {"type": "integer", "description": "Ending Y coordinate"},
                            "duration": {"type": "number", "description": "Animation duration in seconds", "default": 0.0}
                        }
                    }
                ),
                
                # Screen tools
                types.Tool(
                    name="take_screenshot",
                    description="Capture screen screenshot",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "region": {
                                "type": "array",
                                "items": {"type": "integer"},
                                "minItems": 4,
                                "maxItems": 4,
                                "description": "Optional region [x, y, width, height] for partial screenshot"
                            }
                        }
                    }
                ),
                types.Tool(
                    name="get_screen_size",
                    description="Get screen resolution",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                types.Tool(
                    name="locate_image",
                    description="Find an image on screen using template matching",
                    inputSchema={
                        "type": "object",
                        "required": ["template_path"],
                        "properties": {
                            "template_path": {
                                "type": "string",
                                "description": "Path to template image file"
                            },
                            "confidence": {
                                "type": "number",
                                "description": "Confidence threshold (0.0-1.0)",
                                "default": 0.9,
                                "minimum": 0.0,
                                "maximum": 1.0
                            }
                        }
                    }
                )
            ]
        
        @self.server.call_tool()
        async def handle_call_tool(
            name: str, arguments: dict
        ) -> List[types.TextContent | types.ImageContent | types.EmbeddedResource]:
            """Handle tool calls."""
            
            logger.info(f"Tool called: {name}")
            logger.debug(f"Arguments: {arguments}")
            
            result = None
            
            # Keyboard tools
            if name == "keyboard_hotkey":
                result = self.tools.keyboard_hotkey(arguments["keys"])
            elif name == "keyboard_type":
                result = self.tools.keyboard_type(
                    arguments["text"],
                    arguments.get("interval", 0.0)
                )
            elif name == "keyboard_press":
                result = self.tools.keyboard_press(arguments["key"])
            elif name == "keyboard_release":
                result = self.tools.keyboard_release(arguments["key"])
            
            # Mouse tools
            elif name == "mouse_click":
                result = self.tools.mouse_click(
                    arguments["x"], arguments["y"],
                    arguments.get("clicks", 1),
                    arguments.get("button", "left")
                )
            elif name == "mouse_double_click":
                result = self.tools.mouse_double_click(arguments["x"], arguments["y"])
            elif name == "mouse_right_click":
                result = self.tools.mouse_right_click(arguments["x"], arguments["y"])
            elif name == "mouse_move":
                result = self.tools.mouse_move(
                    arguments["x"], arguments["y"],
                    arguments.get("duration", 0.0)
                )
            elif name == "mouse_scroll":
                result = self.tools.mouse_scroll(
                    arguments["x"], arguments["y"], arguments["clicks"]
                )
            elif name == "mouse_drag":
                result = self.tools.mouse_drag(
                    arguments["from_x"], arguments["from_y"],
                    arguments["to_x"], arguments["to_y"],
                    arguments.get("duration", 0.0)
                )
            
            # Screen tools
            elif name == "take_screenshot":
                result = self.tools.take_screenshot(arguments.get("region"))
            elif name == "get_screen_size":
                result = self.tools.get_screen_size()
            elif name == "locate_image":
                result = self.tools.locate_image(
                    arguments["template_path"],
                    arguments.get("confidence", 0.9)
                )
            
            else:
                result = {
                    "success": False,
                    "error": f"Unknown tool: {name}"
                }
            
            logger.debug(f"Tool result: {result}")
            
            # Return result as JSON text content
            result_json = json.dumps(result, indent=2)
            return [types.TextContent(type="text", text=result_json)]
    
    def create_app(self) -> Starlette:
        """Create the Starlette ASGI application."""
        
        # Create the session manager
        session_manager = StreamableHTTPSessionManager(
            app=self.server,
            json_response=True,
            event_store=None,
            stateless=True,
        )
        
        # ASGI handler for streamable HTTP connections
        async def handle_streamable_http(
            scope: Scope, receive: Receive, send: Send
        ) -> None:
            await session_manager.handle_request(scope, receive, send)
        
        @contextlib.asynccontextmanager
        async def lifespan(app: Starlette) -> AsyncIterator[None]:
            """Context manager for managing session manager lifecycle."""
            async with session_manager.run():
                logger.info("PyAutoGUI MCP Server started!")
                try:
                    yield
                finally:
                    logger.info("PyAutoGUI MCP Server shutting down...")
        
        return Starlette(
            debug=True,
            routes=[
                Mount("/mcp", app=handle_streamable_http),
            ],
            lifespan=lifespan,
        )

def create_server(config: Dict[str, Any] = None) -> PyAutoGUIServer:
    """Create a PyAutoGUI MCP server instance."""
    return PyAutoGUIServer(config)

def serve(host: str = "0.0.0.0", port: int = 8000, config: Dict[str, Any] = None):
    """Run the PyAutoGUI MCP server."""
    server = create_server(config)
    app = server.create_app()
    
    logger.info(f"Starting PyAutoGUI MCP Server on {host}:{port}")
    uvicorn.run(app, host=host, port=port)

def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="PyAutoGUI MCP Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--config", help="Path to configuration file")
    
    args = parser.parse_args()
    
    config = {}
    if args.config and os.path.exists(args.config):
        with open(args.config, 'r') as f:
            config = json.load(f)
    
    try:
        serve(host=args.host, port=args.port, config=config)
    except KeyboardInterrupt:
        logger.info("Server stopped by user")

if __name__ == "__main__":
    main()