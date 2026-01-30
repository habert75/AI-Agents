"""
Simple cursor position tracker that monitors mouse movements from tool calls.

This module tracks the last known cursor position based on mouse_click and mouse_move
tool calls, providing a fallback when direct cursor position reading is not available.
"""

from typing import Optional, Tuple


class CursorTracker:
    """Tracks cursor position based on tool calls."""
    
    _instance = None
    _last_position: Optional[Tuple[int, int]] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def update_position(self, x: int, y: int):
        """Update the last known cursor position."""
        self._last_position = (int(x), int(y))
        
    def get_position(self) -> Optional[Tuple[int, int]]:
        """Get the last known cursor position."""
        return self._last_position
        
    def clear(self):
        """Clear the tracked position."""
        self._last_position = None


# Global tracker instance
_cursor_tracker = CursorTracker()


def update_cursor_position(x: int, y: int):
    """Update the global cursor position."""
    _cursor_tracker.update_position(x, y)
    

def get_last_cursor_position() -> Optional[Tuple[int, int]]:
    """Get the last known cursor position."""
    return _cursor_tracker.get_position()


def clear_cursor_position():
    """Clear the tracked cursor position."""
    _cursor_tracker.clear()