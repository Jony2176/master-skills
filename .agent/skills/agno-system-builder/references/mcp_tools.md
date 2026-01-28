# MCP Tools - Model Context Protocol Integration

AGNO provides native support for MCP (Model Context Protocol), enabling agents to connect to any MCP server and use its tools.

## Quick Start

```python
import asyncio
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.mcp import MCPTools

async def main():
    # Connect to MCP server via stdio (npx/uvx commands)
    mcp_tools = MCPTools(command="npx -y @modelcontextprotocol/server-filesystem /tmp")
    await mcp_tools.connect()
    
    try:
        agent = Agent(
            model=OpenAIChat(id="gpt-4o"),
            tools=[mcp_tools],
            instructions=["Use filesystem tools to explore directories"],
            markdown=True,
        )
        await agent.aprint_response("List files in /tmp", stream=True)
    finally:
        await mcp_tools.close()

asyncio.run(main())
```

## Transport Types

### 1. STDIO (Default)
For local MCP servers via npx/uvx:

```python
# NPX servers (Node.js)
mcp_tools = MCPTools(command="npx -y @modelcontextprotocol/server-filesystem /path")

# UVX servers (Python)
mcp_tools = MCPTools(command="uvx mcp-server-git")
```

### 2. SSE (Server-Sent Events)
For remote MCP servers:

```python
mcp_tools = MCPTools(
    url="http://localhost:8000/sse",
    transport="sse"
)
await mcp_tools.connect()
```

### 3. Streamable HTTP (Recommended)
Modern transport for HTTP servers:

```python
mcp_tools = MCPTools(
    url="http://localhost:8000/mcp",
    transport="streamable_http"
)
await mcp_tools.connect()
```

## Multi-MCP Tools

Connect to multiple MCP servers simultaneously:

```python
from agno.tools.mcp import MultiMCPTools

mcp_tools = MultiMCPTools(
    # STDIO servers
    commands=[
        "npx -y @modelcontextprotocol/server-filesystem /tmp",
        "uvx mcp-server-git",
    ],
    # HTTP servers
    urls=["http://localhost:8000/sse"],
    urls_transports=["sse"],
)
await mcp_tools.connect()

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[mcp_tools],  # All servers' tools available
)
```

## Server Parameters

### STDIO Parameters
```python
from agno.tools.mcp import MCPTools, StdioServerParameters

server_params = StdioServerParameters(
    command="npx",
    args=["-y", "@modelcontextprotocol/server-filesystem", "/tmp"],
    env={
        **os.environ,
        "MY_API_KEY": os.getenv("MY_API_KEY"),
    }
)

mcp_tools = MCPTools(server_params=server_params)
```

### SSE Parameters
```python
from agno.tools.mcp import SSEClientParams

server_params = SSEClientParams(
    url="http://localhost:8000/sse",
    headers={"Authorization": "Bearer token"},
    timeout=30,
    sse_read_timeout=60,
)

mcp_tools = MCPTools(server_params=server_params, transport="sse")
```

### Streamable HTTP Parameters
```python
from agno.tools.mcp import StreamableHTTPClientParams

server_params = StreamableHTTPClientParams(
    url="http://localhost:8000/mcp",
    headers={"Authorization": "Bearer token"},
    timeout=30,
    terminate_on_close=True,
)

mcp_tools = MCPTools(server_params=server_params, transport="streamable_http")
```

## Popular MCP Servers

| Server | Command | Description |
|--------|---------|-------------|
| Filesystem | `npx -y @modelcontextprotocol/server-filesystem /path` | File operations |
| Git | `uvx mcp-server-git` | Git repository operations |
| GitHub | `npx -y @modelcontextprotocol/server-github` | GitHub API |
| Slack | `npx -y @modelcontextprotocol/server-slack` | Slack integration |
| Google Drive | `npx -y @anthropics/mcp-server-gdrive` | Google Drive access |
| PostgreSQL | `npx -y @modelcontextprotocol/server-postgres $DATABASE_URL` | PostgreSQL queries |
| Brave Search | `npx -y @anthropics/mcp-server-brave-search` | Web search |
| Airbnb | `npx -y @openbnb/mcp-server-airbnb` | Airbnb listings |

## Creating Your Own MCP Server

Using FastMCP (Python):

```python
# my_server.py
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("my_assistant")

@mcp.tool()
def get_weather(city: str) -> str:
    """Get weather for a city."""
    return f"Weather in {city}: Sunny, 25°C"

@mcp.tool()
def calculate(expression: str) -> str:
    """Evaluate a math expression."""
    return str(eval(expression))

if __name__ == "__main__":
    mcp.run(transport="stdio")  # or "sse"
```

Run your server:
```bash
python my_server.py  # STDIO
# or
python my_server.py --transport sse  # SSE on port 8000
```

Use in agent:
```python
mcp_tools = MCPTools(command="python my_server.py")
await mcp_tools.connect()
```

## MCP with AgentOS

Expose MCP servers through AgentOS:

```python
from agno.os import AgentOS
from agno.agent import Agent
from agno.tools.mcp import MCPTools

async def create_os():
    mcp_tools = MCPTools(command="npx -y @modelcontextprotocol/server-filesystem /data")
    await mcp_tools.connect()
    
    agent = Agent(
        id="file-agent",
        model=OpenAIChat(id="gpt-4o"),
        tools=[mcp_tools],
    )
    
    agent_os = AgentOS(agents=[agent])
    return agent_os.get_app()

app = asyncio.run(create_os())
```

## Best Practices

1. **Always close connections:**
```python
mcp_tools = MCPTools(command="...")
await mcp_tools.connect()
try:
    # Your code
finally:
    await mcp_tools.close()
```

2. **Use context managers:**
```python
async with MCPTools(command="...") as mcp_tools:
    agent = Agent(tools=[mcp_tools])
    await agent.arun("...")
```

3. **Clear instructions:**
```python
agent = Agent(
    tools=[mcp_tools],
    instructions=[
        "You have access to filesystem tools",
        "Use list_directory before reading files",
        "Always check file existence first",
    ],
)
```

4. **Error handling:**
```python
try:
    await mcp_tools.connect()
except ConnectionError as e:
    print(f"Failed to connect to MCP server: {e}")
    # Use fallback tools or inform user
```

## Example: Filesystem Agent

```python
import asyncio
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.mcp import MCPTools

async def filesystem_agent():
    mcp_tools = MCPTools(
        command="npx -y @modelcontextprotocol/server-filesystem /home/user/documents"
    )
    await mcp_tools.connect()
    
    try:
        agent = Agent(
            model=OpenAIChat(id="gpt-4o"),
            tools=[mcp_tools],
            instructions=[
                "You are a filesystem assistant",
                "Help users explore and manage files",
                "Always use list_allowed_directories first",
                "Be careful with file modifications",
            ],
            markdown=True,
        )
        
        await agent.aprint_response(
            "What files are in my documents folder?",
            stream=True
        )
    finally:
        await mcp_tools.close()

asyncio.run(filesystem_agent())
```

## Example: Multi-Server Research Agent

```python
import asyncio
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.mcp import MultiMCPTools

async def research_agent():
    mcp_tools = MultiMCPTools(
        commands=[
            "npx -y @anthropics/mcp-server-brave-search",  # Web search
            "npx -y @modelcontextprotocol/server-filesystem /research",  # Save results
        ]
    )
    await mcp_tools.connect()
    
    try:
        agent = Agent(
            model=OpenAIChat(id="gpt-4o"),
            tools=[mcp_tools],
            instructions=[
                "Research topics using web search",
                "Save important findings to files",
                "Organize research by topic",
            ],
            markdown=True,
        )
        
        await agent.aprint_response(
            "Research the latest developments in quantum computing and save a summary",
            stream=True
        )
    finally:
        await mcp_tools.close()

asyncio.run(research_agent())
```
