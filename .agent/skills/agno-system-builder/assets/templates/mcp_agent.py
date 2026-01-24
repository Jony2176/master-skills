"""
MCP Agent Template
==================
Agent that uses MCP (Model Context Protocol) servers as tools.

Usage:
    python mcp_agent.py
"""

import asyncio
import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.mcp import MCPTools, MultiMCPTools

load_dotenv()

# Configuration
MODEL_ID = os.getenv("MODEL_ID", "google/gemini-2.5-flash")


async def single_mcp_server():
    """Example with a single MCP server."""
    
    # Connect to filesystem MCP server
    mcp_tools = MCPTools(
        command="npx -y @modelcontextprotocol/server-filesystem /tmp"
    )
    await mcp_tools.connect()
    
    try:
        agent = Agent(
            model=OpenRouter(id=MODEL_ID),
            tools=[mcp_tools],
            instructions=[
                "You are a filesystem assistant",
                "Help users explore and manage files",
                "Be careful with file modifications",
            ],
            markdown=True,
            show_tool_calls=True,
        )
        
        await agent.aprint_response(
            "What files are in the /tmp directory?",
            stream=True
        )
    finally:
        await mcp_tools.close()


async def multi_mcp_servers():
    """Example with multiple MCP servers."""
    
    mcp_tools = MultiMCPTools(
        commands=[
            "npx -y @modelcontextprotocol/server-filesystem /tmp",
            # "uvx mcp-server-git",  # Uncomment if git server needed
        ],
        # For HTTP-based MCP servers:
        # urls=["http://localhost:8000/sse"],
        # urls_transports=["sse"],
    )
    await mcp_tools.connect()
    
    try:
        agent = Agent(
            model=OpenRouter(id=MODEL_ID),
            tools=[mcp_tools],
            instructions=[
                "You have access to multiple tools",
                "Use the appropriate tool for each task",
            ],
            markdown=True,
            show_tool_calls=True,
        )
        
        await agent.aprint_response(
            "List files in /tmp and describe what you find",
            stream=True
        )
    finally:
        await mcp_tools.close()


async def custom_mcp_server():
    """Example connecting to a custom MCP server via SSE."""
    
    # For a custom server running with SSE transport
    server_url = "http://localhost:8000/sse"
    
    mcp_tools = MCPTools(
        url=server_url,
        transport="sse"
    )
    await mcp_tools.connect()
    
    try:
        agent = Agent(
            model=OpenRouter(id=MODEL_ID),
            tools=[mcp_tools],
            markdown=True,
        )
        
        await agent.aprint_response(
            "What tools do you have available?",
            stream=True
        )
    finally:
        await mcp_tools.close()


if __name__ == "__main__":
    print("=" * 50)
    print("Single MCP Server Example")
    print("=" * 50)
    asyncio.run(single_mcp_server())
    
    print("\n" + "=" * 50)
    print("Multi MCP Server Example")
    print("=" * 50)
    asyncio.run(multi_mcp_servers())
