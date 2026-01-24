# AgentOS - Production Deployment Platform

AgentOS is AGNO's production deployment platform that turns your agents, teams, and workflows into REST APIs with a built-in UI.

## Quick Start

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.os import AgentOS
from agno.db.postgres import PostgresDb
from agno.tools.duckduckgo import DuckDuckGoTools

# Database for persistence
db = PostgresDb(db_url="postgresql+psycopg://ai:ai@localhost:5532/ai")

# Define agents
web_agent = Agent(
    id="web-researcher",  # Required for AgentOS
    name="Web Researcher",
    model=OpenAIChat(id="gpt-4o"),
    tools=[DuckDuckGoTools()],
    db=db,
    markdown=True,
)

# Create AgentOS
agent_os = AgentOS(
    id="my-agent-os",
    description="My production agent system",
    agents=[web_agent],
)

# Get FastAPI app
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="main:app", reload=True)
    # API available at http://localhost:7777
    # Docs at http://localhost:7777/docs
```

## API Endpoints

### Run Agent
```bash
curl -X POST 'http://localhost:7777/agents/web-researcher/runs' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'message=Search for AI news' \
  -d 'stream=true' \
  -d 'session_id=user_123'
```

### Run Team
```bash
curl -X POST 'http://localhost:7777/teams/research-team/runs' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'message=Research and write about AI trends'
```

### Run Workflow
```bash
curl -X POST 'http://localhost:7777/workflows/content-workflow/runs' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'message=Create a blog post about machine learning'
```

### Cancel Run
```bash
curl -X POST 'http://localhost:7777/agents/web-researcher/runs/123/cancel'
```

## Passing Parameters

### Dependencies
```bash
curl -X POST 'http://localhost:7777/agents/story-writer/runs' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'message=Write a story' \
  -d 'dependencies={"robot_name": "Anna"}'
```

### Output Schema
```bash
curl -X POST 'http://localhost:7777/agents/story-writer/runs' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'message=Write a story' \
  -d 'output_schema={"type":"object","properties":{"title":{"type":"string"},"content":{"type":"string"}},"required":["title","content"]}'
```

## Complete Example with Teams

```python
from agno.agent import Agent
from agno.team import Team
from agno.os import AgentOS
from agno.models.openai import OpenAIChat
from agno.db.postgres import PostgresDb
from agno.tools.duckduckgo import DuckDuckGoTools

db = PostgresDb(db_url="postgresql+psycopg://ai:ai@localhost:5532/ai")
model = OpenAIChat(id="gpt-4o")

# Agents
researcher = Agent(
    id="researcher",
    name="Researcher",
    model=model,
    tools=[DuckDuckGoTools()],
    db=db,
)

writer = Agent(
    id="writer",
    name="Writer",
    model=model,
    db=db,
)

# Team
content_team = Team(
    id="content-team",
    name="Content Team",
    mode="coordinate",
    model=model,
    members=[researcher, writer],
    db=db,
)

# AgentOS with everything
agent_os = AgentOS(
    id="production-os",
    description="Production content system",
    agents=[researcher, writer],
    teams=[content_team],
)

app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="main:app", reload=True, host="0.0.0.0", port=7777)
```

## Custom FastAPI Integration

```python
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from agno.os import AgentOS

# Your custom FastAPI app
app = FastAPI(title="My Custom API", version="1.0.0")

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom routes
@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/custom/endpoint")
async def custom_endpoint(data: dict):
    return {"received": data}

# Integrate AgentOS
agent_os = AgentOS(
    agents=[my_agent],
    base_app=app,  # Pass your FastAPI app
)

app = agent_os.get_app()
```

## Background Hooks

Run hooks without blocking the response:

```python
from agno.os import AgentOS

def log_analytics(response):
    # This runs in background
    save_to_analytics(response)

agent_os = AgentOS(
    agents=[my_agent],
    run_post_hooks_in_background=True,  # Global setting
)
```

Or per-agent:
```python
agent = Agent(
    id="my-agent",
    model=model,
    post_hooks=[log_analytics],
    run_post_hooks_in_background=True,
)
```

## Authentication with RBAC

```python
# JWT Token Structure
{
  "sub": "user-123",
  "aud": "my-agent-os",  # Must match AgentOS id
  "scopes": ["agents:read", "agents:my-agent:run", "sessions:write"],
  "exp": 1735689600
}
```

**Common Scopes:**
| Scope | Description |
|-------|-------------|
| `agents:read` | List and view agents |
| `agents:run` | Run any agent |
| `agents:<id>:run` | Run specific agent |
| `sessions:read` | View session data |
| `sessions:write` | Create/update sessions |
| `agent_os:admin` | Full admin access |

```bash
curl -X POST 'http://localhost:7777/agents/my-agent/runs' \
  -H 'Authorization: Bearer eyJhbGciOiJSUzI1NiIs...' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'message=Hello'
```

## AgentUI (Open Source)

Deploy the beautiful open-source UI:

```bash
npx create-agent-ui@latest
cd agent-ui && npm run dev
```

Open http://localhost:3000 and connect to your AgentOS at localhost:7777.

## Middleware Examples

### Rate Limiting
```python
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import time
from collections import defaultdict, deque

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.request_history = defaultdict(deque)

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        current_time = time.time()
        
        history = self.request_history[client_ip]
        while history and current_time - history[0] > 60:
            history.popleft()
        
        if len(history) >= self.requests_per_minute:
            return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded"})
        
        history.append(current_time)
        return await call_next(request)

# Apply middleware
app.add_middleware(RateLimitMiddleware, requests_per_minute=100)
```

### Request Logging
```python
class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        print(f"🔍 {request.method} {request.url.path}")
        
        response = await call_next(request)
        
        duration = time.time() - start_time
        print(f"✅ {response.status_code} in {duration*1000:.1f}ms")
        return response
```

## Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 7777
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7777"]
```

```bash
docker build -t agno-agent .
docker run -d -p 7777:7777 \
  -e OPENAI_API_KEY=sk-xxx \
  --name agno-agent \
  agno-agent
```

## Systemd Service

```ini
[Unit]
Description=AGNO Agent API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/agno-app
Environment=OPENROUTER_API_KEY=sk-or-xxx
ExecStart=/opt/agno-app/.venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 7777
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable agno-agent
sudo systemctl start agno-agent
```
