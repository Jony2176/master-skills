"""
AgentOS API Template
====================
Production-ready REST API for agents using AgentOS.

Usage:
    python api_template.py
    
Endpoints:
    - POST /agents/{agent_id}/runs - Run agent
    - POST /teams/{team_id}/runs - Run team
    - GET /config - API configuration
    - Docs at http://localhost:7777/docs
"""

import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agno.agent import Agent
from agno.team import Team
from agno.os import AgentOS
from agno.models.openrouter import OpenRouter
from agno.db.postgres import PostgresDb
from agno.tools.duckduckgo import DuckDuckGoTools

load_dotenv()

# Configuration
MODEL_ID = os.getenv("MODEL_ID", "google/gemini-2.5-flash")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://ai:ai@localhost:5532/ai")

# Database
db = PostgresDb(db_url=DATABASE_URL)

# Model
model = OpenRouter(id=MODEL_ID)

# ============================================
# Define Agents
# ============================================

web_researcher = Agent(
    id="web-researcher",  # Required for AgentOS
    name="Web Researcher",
    model=model,
    tools=[DuckDuckGoTools()],
    db=db,
    instructions=[
        "Search the web for accurate, up-to-date information",
        "Always cite your sources",
        "Be thorough but concise",
    ],
    add_history_to_context=True,
    num_history_runs=5,
    markdown=True,
)

writer = Agent(
    id="writer",
    name="Content Writer",
    model=model,
    db=db,
    instructions=[
        "Write engaging, well-structured content",
        "Adapt tone to the target audience",
        "Use clear, accessible language",
    ],
    add_history_to_context=True,
    num_history_runs=5,
    markdown=True,
)

# ============================================
# Define Teams
# ============================================

content_team = Team(
    id="content-team",  # Required for AgentOS
    name="Content Team",
    mode="coordinate",
    model=model,
    members=[web_researcher, writer],
    db=db,
    instructions=[
        "Research the topic first using the Web Researcher",
        "Then have the Writer create content based on the research",
        "Ensure accuracy and quality",
    ],
    show_members_responses=True,
    markdown=True,
)

# ============================================
# Custom FastAPI App (Optional)
# ============================================

custom_app = FastAPI(
    title="AGNO Agent API",
    description="Production API for AI agents",
    version="1.0.0",
)

# Add CORS
custom_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom endpoints
@custom_app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "1.0.0"}

@custom_app.get("/agents/list")
async def list_agents():
    """List available agents."""
    return {
        "agents": [
            {"id": "web-researcher", "name": "Web Researcher"},
            {"id": "writer", "name": "Content Writer"},
        ],
        "teams": [
            {"id": "content-team", "name": "Content Team"},
        ]
    }

# ============================================
# AgentOS Setup
# ============================================

agent_os = AgentOS(
    id="production-os",
    description="Production agent system",
    agents=[web_researcher, writer],
    teams=[content_team],
    base_app=custom_app,  # Use custom FastAPI app
)

# Get the combined app
app = agent_os.get_app()

# ============================================
# Entry Point
# ============================================

if __name__ == "__main__":
    """
    Run the server with:
        python api_template.py
    
    Or with uvicorn directly:
        uvicorn api_template:app --host 0.0.0.0 --port 7777 --reload
    
    Test endpoints:
        curl http://localhost:7777/health
        curl http://localhost:7777/agents/list
        curl -X POST http://localhost:7777/agents/web-researcher/runs \
            -H "Content-Type: application/x-www-form-urlencoded" \
            -d "message=Search for latest AI news"
    """
    agent_os.serve(
        app="api_template:app",
        host="0.0.0.0",
        port=7777,
        reload=True,
    )
