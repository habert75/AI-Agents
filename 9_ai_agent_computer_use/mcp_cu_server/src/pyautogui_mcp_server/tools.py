"""PyAutoGUI tools implementation for MCP server."""

import base64
import io
import json
import logging
import time
from typing import Any, Dict, List, Optional, Tuple, Union

import pyautogui
from PIL import Image

logger = logging.getLogger(__name__)

class PyAutoGUITools:
    """PyAutoGUI tools wrapper with safety features."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize PyAutoGUI tools with configuration."""
        self.config = config or {}
        self._setup_pyautogui()
        self._last_action_time = 0
        self._action_count = 0
        self._rate_limit_window = 60  # 1 minute
        self._max_actions_per_window = 100
        
    def _setup_pyautogui(self):
        """Configure PyAutoGUI settings."""
        # Enable failsafe by default
        pyautogui.FAILSAFE = self.config.get('failsafe', True)
        pyautogui.PAUSE = self.config.get('pause', 0.1)
        
        # Disable screenshot caching for consistent behavior
        pyautogui.DISABLE_SCREENSHOT_CACHE = True
        
    def _validate_coordinates(self, x: int, y: int) -> Tuple[int, int]:
        """Validate that coordinates are within screen bounds."""
        screen_width, screen_height = pyautogui.size()
        
        if not (0 <= x <= screen_width):
            raise ValueError(f"X coordinate {x} is out of bounds (0-{screen_width})")
        if not (0 <= y <= screen_height):
            raise ValueError(f"Y coordinate {y} is out of bounds (0-{screen_height})")
            
        return x, y
    
    def _rate_limit_check(self):
        """Check rate limiting to prevent system overload."""
        current_time = time.time()
        
        # Reset counter if window has passed
        if current_time - self._last_action_time > self._rate_limit_window:
            self._action_count = 0
            
        self._action_count += 1
        self._last_action_time = current_time
        
        if self._action_count > self._max_actions_per_window:
            raise RuntimeError("Rate limit exceeded. Too many actions in short time.")
    
    # Keyboard Tools
    
    def keyboard_hotkey(self, keys: List[str]) -> Dict[str, Any]:
        """Execute keyboard shortcuts (e.g., Ctrl+C, Alt+Tab)."""
        try:
            self._rate_limit_check()
            
            if not keys:
                raise ValueError("Keys list cannot be empty")
                
            logger.info(f"Executing hotkey: {'+'.join(keys)}")
            pyautogui.hotkey(*keys)
            
            return {
                "success": True,
                "action": "keyboard_hotkey",
                "keys": keys,
                "message": f"Successfully executed hotkey: {'+'.join(keys)}"
            }
        except Exception as e:
            logger.error(f"Error executing hotkey {keys}: {e}")
            return {
                "success": False,
                "action": "keyboard_hotkey",
                "error": str(e)
            }
    
    def keyboard_type(self, text: str, interval: float = 0.0) -> Dict[str, Any]:
        """Type text strings."""
        try:
            self._rate_limit_check()
            
            if not text:
                raise ValueError("Text cannot be empty")
                
            logger.info(f"Typing text: {text[:50]}...")
            pyautogui.typewrite(text, interval=interval)
            
            return {
                "success": True,
                "action": "keyboard_type",
                "text_length": len(text),
                "interval": interval,
                "message": f"Successfully typed {len(text)} characters"
            }
        except Exception as e:
            logger.error(f"Error typing text: {e}")
            return {
                "success": False,
                "action": "keyboard_type",
                "error": str(e)
            }
    
    def keyboard_press(self, key: str) -> Dict[str, Any]:
        """Press and hold a key."""
        try:
            self._rate_limit_check()
            
            logger.info(f"Pressing key: {key}")
            pyautogui.keyDown(key)
            
            return {
                "success": True,
                "action": "keyboard_press",
                "key": key,
                "message": f"Successfully pressed key: {key}"
            }
        except Exception as e:
            logger.error(f"Error pressing key {key}: {e}")
            return {
                "success": False,
                "action": "keyboard_press",
                "error": str(e)
            }
    
    def keyboard_release(self, key: str) -> Dict[str, Any]:
        """Release a held key."""
        try:
            self._rate_limit_check()
            
            logger.info(f"Releasing key: {key}")
            pyautogui.keyUp(key)
            
            return {
                "success": True,
                "action": "keyboard_release",
                "key": key,
                "message": f"Successfully released key: {key}"
            }
        except Exception as e:
            logger.error(f"Error releasing key {key}: {e}")
            return {
                "success": False,
                "action": "keyboard_release",
                "error": str(e)
            }
    
    # Mouse Tools
    
    def mouse_click(self, x: int, y: int, clicks: int = 1, button: str = "left") -> Dict[str, Any]:
        """Perform mouse click."""
        try:
            self._rate_limit_check()
            x, y = self._validate_coordinates(x, y)
            
            if button not in ["left", "right", "middle"]:
                raise ValueError("Button must be 'left', 'right', or 'middle'")
                
            logger.info(f"Clicking {button} button at ({x}, {y}) {clicks} times")
            pyautogui.click(x, y, clicks=clicks, button=button)
            
            return {
                "success": True,
                "action": "mouse_click",
                "x": x,
                "y": y,
                "clicks": clicks,
                "button": button,
                "message": f"Successfully clicked {button} button at ({x}, {y})"
            }
        except Exception as e:
            logger.error(f"Error clicking at ({x}, {y}): {e}")
            return {
                "success": False,
                "action": "mouse_click",
                "error": str(e)
            }
    
    def mouse_double_click(self, x: int, y: int) -> Dict[str, Any]:
        """Perform double click."""
        try:
            self._rate_limit_check()
            x, y = self._validate_coordinates(x, y)
            
            logger.info(f"Double clicking at ({x}, {y})")
            pyautogui.doubleClick(x, y)
            
            return {
                "success": True,
                "action": "mouse_double_click",
                "x": x,
                "y": y,
                "message": f"Successfully double clicked at ({x}, {y})"
            }
        except Exception as e:
            logger.error(f"Error double clicking at ({x}, {y}): {e}")
            return {
                "success": False,
                "action": "mouse_double_click",
                "error": str(e)
            }
    
    def mouse_right_click(self, x: int, y: int) -> Dict[str, Any]:
        """Perform right mouse click."""
        try:
            self._rate_limit_check()
            x, y = self._validate_coordinates(x, y)
            
            logger.info(f"Right clicking at ({x}, {y})")
            pyautogui.rightClick(x, y)
            
            return {
                "success": True,
                "action": "mouse_right_click",
                "x": x,
                "y": y,
                "message": f"Successfully right clicked at ({x}, {y})"
            }
        except Exception as e:
            logger.error(f"Error right clicking at ({x}, {y}): {e}")
            return {
                "success": False,
                "action": "mouse_right_click",
                "error": str(e)
            }
    
    def mouse_move(self, x: int, y: int, duration: float = 0.0) -> Dict[str, Any]:
        """Move mouse cursor."""
        try:
            self._rate_limit_check()
            x, y = self._validate_coordinates(x, y)
            
            logger.info(f"Moving mouse to ({x}, {y})")
            pyautogui.moveTo(x, y, duration=duration)
            
            return {
                "success": True,
                "action": "mouse_move",
                "x": x,
                "y": y,
                "duration": duration,
                "message": f"Successfully moved mouse to ({x}, {y})"
            }
        except Exception as e:
            logger.error(f"Error moving mouse to ({x}, {y}): {e}")
            return {
                "success": False,
                "action": "mouse_move",
                "error": str(e)
            }
    
    def mouse_scroll(self, x: int, y: int, clicks: int) -> Dict[str, Any]:
        """Scroll mouse wheel."""
        try:
            self._rate_limit_check()
            x, y = self._validate_coordinates(x, y)
            
            logger.info(f"Scrolling at ({x}, {y}) by {clicks}")
            pyautogui.scroll(clicks, x=x, y=y)
            
            return {
                "success": True,
                "action": "mouse_scroll",
                "x": x,
                "y": y,
                "clicks": clicks,
                "message": f"Successfully scrolled at ({x}, {y}) by {clicks}"
            }
        except Exception as e:
            logger.error(f"Error scrolling at ({x}, {y}): {e}")
            return {
                "success": False,
                "action": "mouse_scroll",
                "error": str(e)
            }
    
    def mouse_drag(self, from_x: int, from_y: int, to_x: int, to_y: int, duration: float = 0.0) -> Dict[str, Any]:
        """Drag from one point to another."""
        try:
            self._rate_limit_check()
            from_x, from_y = self._validate_coordinates(from_x, from_y)
            to_x, to_y = self._validate_coordinates(to_x, to_y)
            
            logger.info(f"Dragging from ({from_x}, {from_y}) to ({to_x}, {to_y})")
            pyautogui.drag(to_x - from_x, to_y - from_y, duration=duration, button='left')
            
            return {
                "success": True,
                "action": "mouse_drag",
                "from_x": from_x,
                "from_y": from_y,
                "to_x": to_x,
                "to_y": to_y,
                "duration": duration,
                "message": f"Successfully dragged from ({from_x}, {from_y}) to ({to_x}, {to_y})"
            }
        except Exception as e:
            logger.error(f"Error dragging from ({from_x}, {from_y}) to ({to_x}, {to_y}): {e}")
            return {
                "success": False,
                "action": "mouse_drag",
                "error": str(e)
            }
    
    # Screen Tools
    
    def take_screenshot(self, region: Optional[List[int]] = None) -> Dict[str, Any]:
        """Capture screen screenshot."""
        try:
            self._rate_limit_check()
            
            if region:
                if len(region) != 4:
                    raise ValueError("Region must be [x, y, width, height]")
                x, y, width, height = region
                self._validate_coordinates(x, y)
                self._validate_coordinates(x + width, y + height)
                screenshot = pyautogui.screenshot(region=(x, y, width, height))
            else:
                screenshot = pyautogui.screenshot()
            
            # Convert to base64
            buffer = io.BytesIO()
            screenshot.save(buffer, format='PNG')
            buffer.seek(0)
            image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            
            logger.info(f"Screenshot taken: {screenshot.size}")
            
            return {
                "success": True,
                "action": "take_screenshot",
                "image_data": image_base64,
                "format": "PNG",
                "size": screenshot.size,
                "region": region,
                "timestamp": time.time(),
                "message": f"Successfully captured screenshot ({screenshot.size[0]}x{screenshot.size[1]})"
            }
        except Exception as e:
            logger.error(f"Error taking screenshot: {e}")
            return {
                "success": False,
                "action": "take_screenshot",
                "error": str(e)
            }
    
    def get_screen_size(self) -> Dict[str, Any]:
        """Get screen resolution."""
        try:
            width, height = pyautogui.size()
            
            return {
                "success": True,
                "action": "get_screen_size",
                "width": width,
                "height": height,
                "message": f"Screen size: {width}x{height}"
            }
        except Exception as e:
            logger.error(f"Error getting screen size: {e}")
            return {
                "success": False,
                "action": "get_screen_size",
                "error": str(e)
            }
    
    def locate_image(self, template_path: str, confidence: float = 0.9) -> Dict[str, Any]:
        """Find an image on screen using template matching."""
        try:
            self._rate_limit_check()
            
            location = pyautogui.locateOnScreen(template_path, confidence=confidence)
            
            if location:
                center = pyautogui.center(location)
                return {
                    "success": True,
                    "action": "locate_image",
                    "found": True,
                    "location": {
                        "left": location.left,
                        "top": location.top,
                        "width": location.width,
                        "height": location.height
                    },
                    "center": {"x": center.x, "y": center.y},
                    "confidence": confidence,
                    "message": f"Image found at ({center.x}, {center.y})"
                }
            else:
                return {
                    "success": True,
                    "action": "locate_image",
                    "found": False,
                    "confidence": confidence,
                    "message": "Image not found on screen"
                }
        except Exception as e:
            logger.error(f"Error locating image {template_path}: {e}")
            return {
                "success": False,
                "action": "locate_image",
                "error": str(e)
            }