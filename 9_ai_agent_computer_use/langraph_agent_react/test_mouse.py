"""
Simple test script to test mouse operations via MCP.
This script will:
1. Click at coordinates (100, 100)
2. Wait 10 seconds
3. Move mouse to coordinates (100, 100)
"""

import asyncio
import time
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.mcp_client import get_mcp_client, get_mcp_tools


async def test_mouse_operations():
    """Test basic mouse operations using MCP tools."""

    # --------------------------------------------------
    # MCP directly
    # --------------------------------------------------

    print("🔌 Initializing MCP client...")
    mcp_client = get_mcp_client()
    print("✅ MCP client ready")

    print("🔗 Connecting to MCP server...")
    await mcp_client.connect()

    print("🖱️ Mouse move ...")
    result = await mcp_client.call_tool(
        "mouse_move", {"x": 500, "y": 500, "duration": 1.0}
    )
    print("✅ Mouse moved to (500, 500)")
    print(result)

    await asyncio.sleep(5)

    print("🖱️ Mouse click ...")
    result = await mcp_client.call_tool("mouse_click", {"x": 20, "y": 70})
    print("✅ Mouse clicked at (20, 70)")
    print(result)

    for i in range(10, 0, -1):
        print(f"   {i}...", end="\r")
        time.sleep(1)

    # --------------------------------------------------
    # Langchain tools
    # --------------------------------------------------

    # Get available tools
    print("\n🔧 Loading MCP tools...")
    tools = await get_mcp_tools()

    # Find the mouse tools we need
    mouse_click_tool = None
    mouse_move_tool = None

    for tool in tools:
        if tool.name == "mouse_click":
            mouse_click_tool = tool
        elif tool.name == "mouse_move":
            mouse_move_tool = tool

    if not mouse_click_tool:
        print("❌ mouse_click tool not found!")
        return

    if not mouse_move_tool:
        print("❌ mouse_move tool not found!")
        return

    print("✅ Found required tools")

    # Step 1: Click at (100, 100)
    print("\n📍 Step 1: Clicking at coordinates (100, 100)")
    try:
        # Use async method directly since we're in an async context
        result = await mouse_click_tool._arun(x=100, y=100)
        print(f"✅ Click result: {result}")
    except Exception as e:
        print(f"❌ Click failed: {e}")
        return

    # Step 2: Wait 10 seconds
    print("\n⏳ Step 2: Waiting 10 seconds...")
    for i in range(10, 0, -1):
        print(f"   {i}...", end="\r")
        time.sleep(1)
    print("   Done!    ")

    # Step 3: Move mouse to (200, 200)
    print("\n📍 Step 3: Moving mouse to coordinates (200, 200)")
    try:
        # Use async method directly since we're in an async context
        result = await mouse_move_tool._arun(
            x=200, y=200, duration=1.0  # Move over 1 second for smooth motion
        )
        print(f"✅ Move result: {result}")
    except Exception as e:
        print(f"❌ Move failed: {e}")
        return

    print("\n🎉 Test completed successfully!")

    # Clean up the MCP connection
    print("\n🔗 Disconnecting MCP client...")
    await mcp_client.disconnect()
    print("✅ MCP client disconnected")


if __name__ == "__main__":
    print("=" * 60)
    print("🖱️  MCP Mouse Operations Test")
    print("=" * 60)
    print("This test will:")
    print("1. Click at coordinates (100, 100)")
    print("2. Wait 10 seconds")
    print("3. Move mouse to coordinates (100, 100)")
    print("=" * 60)

    try:
        asyncio.run(test_mouse_operations())
    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test failed with error: {e}")
        import traceback

        traceback.print_exc()
