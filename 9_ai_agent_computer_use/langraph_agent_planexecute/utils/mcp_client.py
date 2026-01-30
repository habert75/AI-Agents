"""MCP client utilities for communicating with the PyAutoGUI MCP server.

This module provides functions to interact with the MCP server for computer control
and screenshot capture.
"""

import os
import asyncio
import json
from typing import Dict, Any, List, Optional, Type
from dataclasses import dataclass
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field, create_model

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


@dataclass
class MCPTool:
    """Simple tool representation."""

    name: str
    description: str
    input_schema: Dict[str, Any]


class MCPToolWrapper(BaseTool):
    """LangChain-compatible wrapper for MCP tools."""

    name: str = Field(description="Name of the tool")
    description: str = Field(description="Description of the tool")
    mcp_client: Any = Field(description="MCP client instance")
    args_schema: Type[BaseModel] = None

    def _run(self, **kwargs) -> Dict[str, Any]:
        """Synchronous tool execution."""
        # This method is for synchronous contexts only
        # In async contexts, use _arun directly
        return asyncio.run(self._arun(**kwargs))

    async def _arun(self, **kwargs) -> Dict[str, Any]:
        """Asynchronous tool execution."""
        # Use the client's persistent session
        result = await self.mcp_client.call_tool(self.name, kwargs)
        # Return the dict directly, not JSON string
        # The tool_node will handle JSON serialization
        return result


class MCPClient:
    """Client for communicating with the PyAutoGUI MCP server."""

    def __init__(self, server_url: str = None, server_name: str = None):
        """Initialize MCP client.

        Args:
            server_url: URL of the MCP server (default from env or fallback)
            server_name: Name of the MCP server (default from env or fallback)
        """
        self.server_url = server_url or os.getenv(
            "MCP_SERVER_URL", "http://192.168.2.114:8000/mcp/"
        )
        self.server_name = server_name or os.getenv("MCP_SERVER_NAME", "pyautogui")
        self._tools = None
        self._session = None
        self._session_initialized = False
        self._session_lock = asyncio.Lock()
        self._http_cleanup = None
        self._session_cleanup = None

    async def connect(self):
        """Create and establish an MCP session."""
        async with self._session_lock:
            if self._session_initialized:
                print("⚠️ MCP session already connected")
                return

            try:
                print(f"🔗 Establishing MCP session with {self.server_url}")

                # Create the streamable HTTP context manager
                self._http_cleanup = streamablehttp_client(self.server_url)
                read, write, _ = await self._http_cleanup.__aenter__()

                # Create the session context manager
                self._session_cleanup = ClientSession(read, write)
                self._session = await self._session_cleanup.__aenter__()

                # Initialize the session
                await self._session.initialize()

                self._session_initialized = True
                print("✅ MCP session established successfully")

            except Exception as e:
                print(f"❌ Failed to establish MCP session: {e}")
                # Clean up on error
                await self.disconnect()
                raise

    async def disconnect(self):
        """Close the MCP session."""
        async with self._session_lock:
            if (
                not self._session_initialized
                and not self._session_cleanup
                and not self._http_cleanup
            ):
                return

            print("🔗 Closing MCP session...")

            # Close the session first
            if self._session_cleanup:
                try:
                    await self._session_cleanup.__aexit__(None, None, None)
                except Exception as e:
                    print(f"⚠️ Error closing session: {e}")
                self._session_cleanup = None
                self._session = None

            # Then close the HTTP connection
            if self._http_cleanup:
                try:
                    await self._http_cleanup.__aexit__(None, None, None)
                except Exception as e:
                    print(f"⚠️ Error closing HTTP connection: {e}")
                self._http_cleanup = None

            self._session_initialized = False
            self._tools = None
            print("✅ MCP session closed")

    async def get_tools(
        self, exclude: List[str] = None, session: ClientSession = None
    ) -> List[MCPTool]:
        """Get available tools from MCP server.

        Args:
            exclude: List of tool names to exclude
            session: Optional MCP session to use

        Returns:
            List of available tools
        """
        if self._tools is None and session:
            try:
                # List tools from MCP server
                tools_result = await session.list_tools()

                if tools_result.tools:
                    self._tools = [
                        MCPTool(
                            name=tool.name,
                            description=tool.description or "",
                            input_schema=tool.inputSchema or {},
                        )
                        for tool in tools_result.tools
                    ]
                    print(f"🔧 Loaded {len(self._tools)} tools from MCP server")
                else:
                    print("⚠️ No tools available from MCP server")
                    self._tools = []

            except Exception as e:
                print(f"❌ Error fetching tools from MCP server: {e}")
                self._tools = []

        if exclude:
            return [tool for tool in self._tools if tool.name not in exclude]
        return self._tools or []

    async def get_langchain_tools(
        self, exclude: List[str] = None, session: ClientSession = None
    ) -> List[BaseTool]:
        """Get LangChain-compatible tools from MCP server.

        Args:
            exclude: List of tool names to exclude
            session: Optional MCP session to use

        Returns:
            List of LangChain-compatible BaseTool instances
        """
        mcp_tools = await self.get_tools(exclude, session)

        langchain_tools = []
        for mcp_tool in mcp_tools:
            # Create Pydantic model from MCP tool's input schema
            if mcp_tool.input_schema and "properties" in mcp_tool.input_schema:
                # Convert MCP schema to Pydantic fields
                fields = {}
                properties = mcp_tool.input_schema.get("properties", {})
                required = mcp_tool.input_schema.get("required", [])

                for prop_name, prop_schema in properties.items():
                    # Determine the field type
                    prop_type = str  # default
                    if prop_schema.get("type") == "integer":
                        prop_type = int
                    elif prop_schema.get("type") == "number":
                        prop_type = float
                    elif prop_schema.get("type") == "boolean":
                        prop_type = bool
                    elif prop_schema.get("type") == "array":
                        # Handle array types
                        items_schema = prop_schema.get("items", {})
                        item_type = str  # default item type
                        if items_schema.get("type") == "integer":
                            item_type = int
                        elif items_schema.get("type") == "number":
                            item_type = float
                        elif items_schema.get("type") == "boolean":
                            item_type = bool
                        prop_type = List[item_type]

                    # Create field with optional/required
                    if prop_name in required:
                        fields[prop_name] = (
                            prop_type,
                            Field(description=prop_schema.get("description", "")),
                        )
                    else:
                        default_value = prop_schema.get("default", None)
                        fields[prop_name] = (
                            Optional[prop_type],
                            Field(
                                default=default_value,
                                description=prop_schema.get("description", ""),
                            ),
                        )

                # Create dynamic Pydantic model
                args_schema = create_model(f"{mcp_tool.name}Args", **fields)
                print(
                    f"   - {mcp_tool.name}: Created schema with fields {list(fields.keys())}"
                )
            else:
                args_schema = None
                print(f"   - {mcp_tool.name}: No input schema")

            tool_wrapper = MCPToolWrapper(
                name=mcp_tool.name,
                description=mcp_tool.description,
                mcp_client=self,
                args_schema=args_schema,
            )
            langchain_tools.append(tool_wrapper)

        return langchain_tools

    async def call_tool(
        self, tool_name: str, args: Dict[str, Any], session: ClientSession = None
    ) -> Dict[str, Any]:
        """Call a specific tool on the MCP server.

        Args:
            tool_name: Name of the tool to call
            args: Arguments for the tool
            session: Optional MCP session to use

        Returns:
            Tool execution result
        """
        # If a session is provided, use it
        if session:
            try:
                # Check if tool exists
                tools = await self.get_tools(session=session)
                tool = next((t for t in tools if t.name == tool_name), None)

                if not tool:
                    return {"success": False, "error": f"Tool '{tool_name}' not found"}

                # Call the tool via MCP session
                result = await session.call_tool(tool_name, args)

                # Extract content from MCP response
                if result.content:
                    # MCP returns content as a list of content blocks
                    content_block = result.content[0]
                    if hasattr(content_block, "text"):
                        # Parse JSON result from text content
                        tool_result = json.loads(content_block.text)
                        return tool_result
                    else:
                        return {"success": True, "result": str(content_block)}
                else:
                    return {"success": False, "error": "No content returned from tool"}

            except Exception as e:
                return {"success": False, "error": str(e)}

        # Check if we have a persistent session
        if self._session:
            active_session = self._session
            try:
                # Check if tool exists
                tools = await self.get_tools(session=active_session)
                tool = next((t for t in tools if t.name == tool_name), None)

                if not tool:
                    return {"success": False, "error": f"Tool '{tool_name}' not found"}

                # Call the tool via MCP session
                result = await active_session.call_tool(tool_name, args)

                # Extract content from MCP response
                if result.content:
                    # MCP returns content as a list of content blocks
                    content_block = result.content[0]
                    if hasattr(content_block, "text"):
                        # Parse JSON result from text content
                        tool_result = json.loads(content_block.text)
                        return tool_result
                    else:
                        return {"success": True, "result": str(content_block)}
                else:
                    return {"success": False, "error": "No content returned from tool"}

            except Exception as e:
                return {"success": False, "error": str(e)}

        # No session provided and no persistent session - create a temporary one
        async with streamablehttp_client(self.server_url) as (read, write, _):
            async with ClientSession(read, write) as temp_session:
                await temp_session.initialize()

                try:
                    # Check if tool exists
                    tools = await self.get_tools(session=temp_session)
                    tool = next((t for t in tools if t.name == tool_name), None)

                    if not tool:
                        return {
                            "success": False,
                            "error": f"Tool '{tool_name}' not found",
                        }

                    # Call the tool via MCP session
                    result = await temp_session.call_tool(tool_name, args)

                    # Extract content from MCP response
                    if result.content:
                        # MCP returns content as a list of content blocks
                        content_block = result.content[0]
                        if hasattr(content_block, "text"):
                            # Parse JSON result from text content
                            tool_result = json.loads(content_block.text)
                            return tool_result
                        else:
                            return {"success": True, "result": str(content_block)}
                    else:
                        return {
                            "success": False,
                            "error": "No content returned from tool",
                        }

                except Exception as e:
                    return {"success": False, "error": str(e)}

    async def take_screenshot(
        self, region: Optional[List[int]] = None, session: ClientSession = None
    ) -> Dict[str, Any]:
        """Take a screenshot using the MCP server.

        Args:
            region: Optional region [x, y, width, height] for partial screenshot
            session: Optional MCP session to use

        Returns:
            Screenshot result with base64 image data
        """
        args = {}
        if region:
            args["region"] = region

        # Pass session if provided, otherwise call_tool will handle it
        result = await self.call_tool("take_screenshot", args, session)

        if result.get("success"):
            # Extract image data from the tool result
            tool_result = result.get("result", result)
            if isinstance(tool_result, dict) and "image_data" in tool_result:
                image_data = tool_result["image_data"]

                return {
                    "success": True,
                    "image_data": image_data,
                    "format": tool_result.get("format", "PNG"),
                    "size": tool_result.get("size"),
                    "region": tool_result.get("region"),
                    "timestamp": tool_result.get("timestamp"),
                }
            else:
                return {"success": False, "error": "Invalid screenshot result format"}
        else:
            return result

    async def close(self):
        """Close the MCP session and client."""
        await self.disconnect()


# Global MCP client instance
_mcp_client = None


def get_mcp_client() -> MCPClient:
    """Get the global MCP client instance."""
    global _mcp_client
    if _mcp_client is None:
        _mcp_client = MCPClient()
    return _mcp_client


async def get_mcp_tools(exclude: List[str] = None) -> List[BaseTool]:
    """Get MCP tools as LangChain-compatible tools, excluding specified tool names.

    Args:
        exclude: List of tool names to exclude (e.g., ["take_screenshot"])

    Returns:
        List of LangChain-compatible BaseTool instances
    """
    client = get_mcp_client()

    # Use context manager pattern for proper session handling
    async with streamablehttp_client(client.server_url) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print(f"🔗 MCP session established with {client.server_url}")

            return await client.get_langchain_tools(
                exclude=exclude or [], session=session
            )


async def get_mouse_position() -> Dict[str, Any]:
    """Get the current mouse cursor position via MCP client.

    Returns:
        Dict with x, y coordinates or error
    """
    client = get_mcp_client()

    # Use context manager pattern for proper session handling
    async with streamablehttp_client(client.server_url) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            return await client.call_tool("mouse_position", {}, session)


async def take_screenshot(region: Optional[List[int]] = None) -> Dict[str, Any]:
    """Take a screenshot via MCP client.

    Args:
        region: Optional region [x, y, width, height] for partial screenshot

    Returns:
        Screenshot result with base64 image data
    """
    client = get_mcp_client()

    # Use context manager pattern for proper session handling
    async with streamablehttp_client(client.server_url) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()

            return await client.take_screenshot(region=region, session=session)


def sync_take_screenshot(region: Optional[List[int]] = None) -> Dict[str, Any]:
    """Synchronous wrapper for take_screenshot.

    Args:
        region: Optional region [x, y, width, height] for partial screenshot

    Returns:
        Screenshot result with base64 image data
    """
    return asyncio.run(take_screenshot(region))


def sync_get_mcp_tools(exclude: List[str] = None) -> List[BaseTool]:
    """Synchronous wrapper for get_mcp_tools.

    Args:
        exclude: List of tool names to exclude

    Returns:
        List of LangChain-compatible BaseTool instances
    """
    return asyncio.run(get_mcp_tools(exclude))


async def close_mcp_client():
    """Close the MCP client session."""
    global _mcp_client
    if _mcp_client:
        await _mcp_client.close()
        _mcp_client = None
