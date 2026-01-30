"""
Screen analysis node for the ReAct agent.
Automatically captures and analyzes the screen before agent reasoning.
"""

from typing import Dict, Any
import sys
import os
import asyncio

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from state import AgentState
from utils.screen_analyzer import analyze_current_screen_async
from utils.step_logger import log_screen_analysis


async def analyze_screen_node_async(state: AgentState) -> Dict[str, Any]:
    """Analyze screen before agent reasoning - this always happens first."""
    print("\n" + "="*60)
    print("📸 Automatic Screen Analysis")
    print("="*60)
    
    # Analyze current screen
    screenshot, parsed_elements, error, annotated_screenshot, screen_dimensions = await analyze_current_screen_async()
    
    state_update = {}
    
    if screenshot:
        state_update["current_screenshot"] = screenshot
        state_update["parsed_elements"] = parsed_elements
        state_update["annotated_screenshot"] = annotated_screenshot
        state_update["screen_dimensions"] = screen_dimensions
        
        # Log the analysis with both original and annotated screenshots
        log_screen_analysis(screenshot, parsed_elements, len(parsed_elements), annotated_screenshot)
            
        print(f"✅ Found {len(parsed_elements)} UI elements")
        if screen_dimensions:
            print(f"📐 Screen: {screen_dimensions[0]}x{screen_dimensions[1]}")
    
    if error:
        print(f"⚠️ Screen analysis had issues: {error}")
    
    return state_update


def analyze_screen_node(state: AgentState) -> Dict[str, Any]:
    """Sync wrapper for analyze_screen_node_async."""
    try:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(analyze_screen_node_async(state))
    except RuntimeError:
        # No event loop in this thread, create one
        return asyncio.run(analyze_screen_node_async(state))