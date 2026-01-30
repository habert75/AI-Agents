"""
Screen analysis functionality that runs automatically before each agent step.
"""

import os
import sys
import requests
import asyncio
import base64
from io import BytesIO
from PIL import Image
from typing import Dict, Any, List, Optional, Tuple

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .mcp_client import get_mcp_client


async def analyze_current_screen_async() -> Tuple[
    Optional[str],
    List[Dict[str, Any]],
    Optional[str],
    Optional[str],
    Optional[Tuple[int, int]],
]:
    """Take a screenshot and analyze it with OmniParser using MCP.

    This is NOT a tool - it runs automatically before each agent step.

    Returns:
        Tuple of (screenshot_base64, parsed_elements, error_message, annotated_screenshot_base64, screen_dimensions)
    """
    try:
        # Take screenshot using MCP with a fresh connection
        print("📸 Taking screenshot...")

        # Import here to avoid circular imports
        from .mcp_client import take_screenshot

        screenshot_result = await take_screenshot()

        if not screenshot_result.get("success"):
            error = (
                f"Screenshot failed: {screenshot_result.get('error', 'Unknown error')}"
            )
            print(f"❌ {error}")
            return None, [], error, None, None

        screenshot_b64 = screenshot_result["image_data"]
        print(f"✅ Screenshot captured ({len(screenshot_b64)} bytes)")

        # Extract screen dimensions from screenshot result
        screen_size = screenshot_result.get("size")
        screen_dimensions = None
        if (
            screen_size
            and isinstance(screen_size, (list, tuple))
            and len(screen_size) >= 2
        ):
            screen_dimensions = (screen_size[0], screen_size[1])
            print(
                f"📐 Screen dimensions: {screen_dimensions[0]}x{screen_dimensions[1]}"
            )
        else:
            # Fallback: decode screenshot to get dimensions
            try:
                img_data = base64.b64decode(screenshot_b64)
                img = Image.open(BytesIO(img_data))
                screen_dimensions = (img.width, img.height)
                print(
                    f"📐 Screen dimensions (from image): {screen_dimensions[0]}x{screen_dimensions[1]}"
                )
            except Exception as e:
                print(f"⚠️ Could not determine screen dimensions: {e}")
                screen_dimensions = (1920, 1080)  # Default fallback
                print(
                    f"📐 Using default screen dimensions: {screen_dimensions[0]}x{screen_dimensions[1]}"
                )

        # Parse with OmniParser
        print("🔍 Analyzing with OmniParser...")
        response = requests.post(
            "http://127.0.0.1:8500/parse",
            json={"base64_image": screenshot_b64},
            headers={"Content-Type": "application/json"},
            timeout=30,
        )

        if response.status_code != 200:
            error = f"OmniParser API error: HTTP {response.status_code}"
            print(f"❌ {error}")
            return screenshot_b64, [], error, None, screen_dimensions

        result = response.json()
        parsed_elements = result.get("parsed_content_list", [])
        annotated_screenshot = result.get("som_image_base64", None)

        # Add IDs to elements since OmniParser doesn't provide them
        for idx, element in enumerate(parsed_elements):
            element["id"] = idx  # Start from 0 to match OmniParser's indexing

        # Resize annotated screenshot for LLM (reduce costs)
        if annotated_screenshot:
            try:
                # Decode the annotated image
                annotated_img_data = base64.b64decode(annotated_screenshot)
                annotated_img = Image.open(BytesIO(annotated_img_data))
                
                # Calculate new size (e.g., max 800px width while maintaining aspect ratio)
                max_width = 800
                if annotated_img.width > max_width:
                    aspect_ratio = annotated_img.height / annotated_img.width
                    new_width = max_width
                    new_height = int(new_width * aspect_ratio)
                    
                    # Resize the image using LANCZOS for better quality
                    resized_img = annotated_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    
                    # Convert back to base64
                    buffer = BytesIO()
                    resized_img.save(buffer, format='PNG')
                    annotated_screenshot = base64.b64encode(buffer.getvalue()).decode('utf-8')
                    
                    print(f"📐 Resized annotated image from {annotated_img.width}x{annotated_img.height} to {new_width}x{new_height}")
            except Exception as e:
                print(f"⚠️ Could not resize annotated screenshot: {e}")

        print(f"✅ Found {len(parsed_elements)} UI elements")

        # Show element type summary
        element_types = {}
        for element in parsed_elements:
            elem_type = element.get("type", "unknown")
            element_types[elem_type] = element_types.get(elem_type, 0) + 1

        if element_types:
            print("📊 Element types:", element_types)

        return (
            screenshot_b64,
            parsed_elements,
            None,
            annotated_screenshot,
            screen_dimensions,
        )

    except requests.exceptions.Timeout:
        error = "OmniParser API timeout (30s exceeded)"
        print(f"❌ {error}")
        return None, [], error, None, None
    except Exception as e:
        error = f"Analysis failed: {str(e)}"
        print(f"❌ {error}")
        return None, [], error, None, None


def analyze_current_screen() -> Tuple[
    Optional[str],
    List[Dict[str, Any]],
    Optional[str],
    Optional[str],
    Optional[Tuple[int, int]],
]:
    """Take a screenshot and analyze it with OmniParser.

    This is NOT a tool - it runs automatically before each agent step.

    Returns:
        Tuple of (screenshot_base64, parsed_elements, error_message, annotated_screenshot_base64, screen_dimensions)
    """
    try:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(analyze_current_screen_async())
    except RuntimeError:
        # No event loop in this thread, create one
        return asyncio.run(analyze_current_screen_async())


def format_elements_for_prompt(
    parsed_elements: List[Dict[str, Any]],
    screen_dimensions: Optional[Tuple[int, int]] = None,
    max_elements: int = 200,
) -> str:
    """Format parsed elements into a readable prompt for the LLM.

    Args:
        parsed_elements: List of parsed UI elements
        screen_dimensions: Optional tuple of (width, height) for denormalizing coordinates
        max_elements: Maximum number of elements to include

    Returns:
        Formatted string describing the UI elements
    """
    if not parsed_elements:
        return "No UI elements detected on screen."

    # Default screen dimensions if not provided
    if not screen_dimensions:
        screen_dimensions = (1920, 1080)  # Default to 1080p

    screen_width, screen_height = screen_dimensions

    lines = [f"Current screen contains {len(parsed_elements)} UI elements:"]
    lines.append("")

    # Group by type for summary
    element_types = {}
    for element in parsed_elements:
        elem_type = element.get("type", "unknown")
        element_types[elem_type] = element_types.get(elem_type, 0) + 1

    lines.append("Element types summary:")
    for elem_type, count in sorted(element_types.items()):
        lines.append(f"  - {elem_type}: {count}")
    lines.append("")

    # List individual elements (up to max_elements)
    lines.append(f"Elements (showing first {min(len(parsed_elements), max_elements)}):")

    for idx, element in enumerate(parsed_elements[:max_elements]):
        # Use index as ID since OmniParser doesn't provide IDs
        elem_id = idx  # Start from 0 to match OmniParser's indexing
        elem_type = element.get("type", "unknown")
        elem_text = element.get(
            "content", element.get("text", "")
        )  # OmniParser uses "content" field
        elem_label = element.get("label", "")
        bbox = element.get("bbox", [])  # Fixed: OmniParser uses "bbox" not "box"

        # Create element description
        desc = f"[ID:{elem_id}] {elem_type}"

        # Add text/label if available
        if elem_text:
            desc += f" - Text: '{elem_text[:50]}{'...' if len(elem_text) > 50 else ''}'"
        elif elem_label:
            desc += (
                f" - Label: '{elem_label[:50]}{'...' if len(elem_label) > 50 else ''}'"
            )

        # Add position hint - convert normalized coordinates to pixels
        if bbox and len(bbox) >= 4:
            # OmniParser returns normalized coordinates (0.0 to 1.0)
            # Convert to actual pixel coordinates
            center_x = int(((bbox[0] + bbox[2]) / 2) * screen_width)
            center_y = int(((bbox[1] + bbox[3]) / 2) * screen_height)
            desc += f" @ ({center_x}, {center_y})"

        lines.append(f"  {desc}")

    if len(parsed_elements) > max_elements:
        lines.append(f"  ... and {len(parsed_elements) - max_elements} more elements")

    return "\n".join(lines)
