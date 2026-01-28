---
name: titans-agno-memory
description: Build AGNO agents with Titans Neural Memory for persistent long-term memory. Use this skill when creating AI agents that need to remember information across conversations, store client data, manage case histories, or maintain context over extended interactions. Covers Titans API setup (port 8888), AGNO agent integration with OpenRouter, memory tools (store/retrieve/query), and n8n workflow integration. Ideal for legal assistants, customer service bots, personal assistants, and any agent requiring persistent memory.
---

# Titans + AGNO Memory Skill

Build intelligent agents with neural long-term memory using Titans (Google Research) and AGNO framework.

## Architecture Overview

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   AGNO Agent    │────▶│   Titans API    │────▶│  Neural Memory  │
│  (LLM + Tools)  │     │   (Port 8888)   │     │   (PyTorch)     │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │                                               │
         │              ┌─────────────────┐              │
         └─────────────▶│    OpenRouter   │◀─────────────┘
                        │ (LLM Provider)  │
                        └─────────────────┘
```

## Quick Start

### 1. Server Configuration (Already Deployed)

| Component | Value |
|-----------|-------|
| **Titans API** | `http://168.231.98.115:8888` |
| **Swagger UI** | `http://168.231.98.115:8888/docs` |
| **LLM Provider** | OpenRouter |
| **Model ID** | `google/gemini-2.5-flash` |

### 2. Create Basic AGNO Agent with Memory

```python
import os
import httpx
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools import tool

TITANS_API = "http://168.231.98.115:8888"

@tool
def store_memory(text: str) -> str:
    """Store important information in long-term memory."""
    r = httpx.post(f"{TITANS_API}/store", json={"text": text}, timeout=10)
    return f"Stored: {r.json()['items']} items in memory"

@tool
def query_memory() -> str:
    """Retrieve all stored memories."""
    r = httpx.get(f"{TITANS_API}/memory", timeout=10)
    data = r.json()
    if data['count'] == 0:
        return "Memory is empty"
    return "\n".join([f"- {item}" for item in data['items']])

@tool
def memory_status() -> str:
    """Check memory system status."""
    r = httpx.get(f"{TITANS_API}/health", timeout=10)
    d = r.json()
    return f"Status: {d['status']} | Items: {d['items']} | Device: {d['device']}"

agent = Agent(
    name="MemoryAgent",
    model=OpenRouter(id="google/gemini-2.5-flash"),
    tools=[store_memory, query_memory, memory_status],
    instructions=["Store important user information", "Query memory when asked about past conversations"],
    markdown=True,
)

# Run agent
agent.print_response("Remember that my favorite color is blue", stream=True)
agent.print_response("What's my favorite color?", stream=True)
```

### 3. Environment Setup

```bash
# Required environment variable
export OPENROUTER_API_KEY="sk-or-v1-your-key-here"
```

## API Reference

### Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Check API and memory status |
| `/store` | POST | Store text in neural memory |
| `/retrieve` | POST | Retrieve similar memories (semantic) |
| `/memory` | GET | List all stored items |
| `/memory` | DELETE | Clear all memory |

### Store Memory

```python
import httpx

response = httpx.post(
    "http://168.231.98.115:8888/store",
    json={"text": "Client Juan prefers formal emails"}
)
# Returns: {"status": "stored", "items": 1}
```

### Query Memory

```python
response = httpx.get("http://168.231.98.115:8888/memory")
# Returns: {"count": 3, "items": ["memory1", "memory2", "memory3"]}
```

## Advanced Patterns

### Pattern 1: Context-Aware Agent

Use memory to provide context before responding:

```python
@tool
def get_client_context(client_id: str) -> str:
    """Get all stored information about a specific client."""
    r = httpx.get(f"{TITANS_API}/memory", timeout=10)
    data = r.json()
    relevant = [item for item in data['items'] if client_id.lower() in item.lower()]
    return "\n".join(relevant) if relevant else "No information found"
```

### Pattern 2: Tagged Memory

Organize memories with tags:

```python
@tool
def store_tagged(tag: str, info: str) -> str:
    """Store information with a tag for easy retrieval."""
    text = f"[{tag.upper()}] {info}"
    r = httpx.post(f"{TITANS_API}/store", json={"text": text}, timeout=10)
    return f"Stored under tag [{tag.upper()}]"

@tool  
def query_by_tag(tag: str) -> str:
    """Retrieve all memories with a specific tag."""
    r = httpx.get(f"{TITANS_API}/memory", timeout=10)
    data = r.json()
    tagged = [item for item in data['items'] if f"[{tag.upper()}]" in item]
    return "\n".join(tagged) if tagged else f"No items with tag [{tag}]"
```

### Pattern 3: Scheduled Reminders

```python
from datetime import datetime

@tool
def create_reminder(description: str, date: str) -> str:
    """Create a reminder for a specific date (YYYY-MM-DD)."""
    text = f"[REMINDER:{date}] {description}"
    r = httpx.post(f"{TITANS_API}/store", json={"text": text}, timeout=10)
    return f"Reminder set for {date}"

@tool
def check_reminders() -> str:
    """Check all pending reminders."""
    r = httpx.get(f"{TITANS_API}/memory", timeout=10)
    data = r.json()
    reminders = [item for item in data['items'] if "[REMINDER:" in item]
    return "\n".join(reminders) if reminders else "No reminders"
```

## n8n Integration

Import the workflow from `assets/titans-n8n-workflow.json` to integrate Titans with n8n:

- **POST** `/webhook/titans-store` - Store data via webhook
- **POST** `/webhook/titans-query` - Query memory via webhook  
- **GET** `/webhook/titans-status` - Check status via webhook

## Installation (New Server)

To deploy on a new server, run the installation script:

```bash
bash scripts/install_titans.sh
```

Requirements: Python 3.10+, 4GB RAM minimum, no GPU required (CPU mode).

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Connection refused | Verify Titans API is running: `curl http://168.231.98.115:8888/health` |
| OpenRouter error | Check `OPENROUTER_API_KEY` is set and valid |
| Memory overflow | Call `/memory` DELETE endpoint to clear |
| Slow responses | Normal on CPU (~2-5s), GPU recommended for production |

## See Also

- `references/api_reference.md` - Complete API documentation
- `references/titans_concepts.md` - Titans/MIRAS architecture overview
- `scripts/titans_api.py` - Full API server implementation
- `scripts/agno_agent_example.py` - Complete agent example
