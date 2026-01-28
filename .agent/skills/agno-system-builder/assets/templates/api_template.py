#!/usr/bin/env python3
"""
Template: AgentOS - API REST con AGNO
=====================================

Este template expone agentes como un servicio API REST usando AgentOS.

Requisitos:
    pip install agno python-dotenv duckduckgo-search uvicorn

Uso:
    1. Copia este archivo a tu proyecto
    2. Crea un archivo .env con tu API key
    3. Ejecuta: python api_template.py
    4. Accede a http://localhost:7777/docs para ver la documentación

Variables de entorno requeridas:
    OPENROUTER_API_KEY  - API key de OpenRouter
    
Opcionales:
    PORT                - Puerto del servidor (default: 7777)
    DEBUG               - Modo debug (default: false)
"""

import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.team import Team
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.storage.sqlite import SqliteStorage
from agno.os import AgentOS

# Cargar variables de entorno
load_dotenv()

# Configuración
MODEL_ID = os.getenv("MODEL_ID", "google/gemini-2.5-flash")
PORT = int(os.getenv("PORT", "7777"))
DEBUG = os.getenv("DEBUG", "false").lower() == "true"


# ============================================
# DEFINICIÓN DE AGENTES
# ============================================

def create_general_assistant() -> Agent:
    """Agente asistente general para consultas diversas."""
    return Agent(
        name="AsistenteGeneral",
        model=OpenRouter(id=MODEL_ID),
        description="Asistente general para responder preguntas y ayudar con tareas",
        storage=SqliteStorage(
            db_file="data/sessions.db",
            table_name="general_assistant"
        ),
        add_history_to_messages=True,
        instructions=[
            "Soy un asistente general útil y amigable",
            "Respondo preguntas de forma clara y concisa",
            "Si no sé algo, lo admito honestamente",
            "Mantengo contexto de la conversación",
        ],
        markdown=True,
    )


def create_research_agent() -> Agent:
    """Agente especializado en investigación web."""
    return Agent(
        name="Investigador",
        model=OpenRouter(id=MODEL_ID),
        description="Especialista en búsqueda y análisis de información en la web",
        tools=[DuckDuckGoTools()],
        storage=SqliteStorage(
            db_file="data/sessions.db",
            table_name="research_agent"
        ),
        instructions=[
            "Busco información actualizada en la web",
            "Verifico datos en múltiples fuentes",
            "Proporciono fuentes y referencias",
            "Analizo críticamente la información",
        ],
        show_tool_calls=True,
        markdown=True,
    )


def create_code_assistant() -> Agent:
    """Agente especializado en programación y código."""
    return Agent(
        name="AsistenteCodigo",
        model=OpenRouter(id=MODEL_ID),
        description="Experto en programación, debugging y mejores prácticas de código",
        storage=SqliteStorage(
            db_file="data/sessions.db",
            table_name="code_assistant"
        ),
        instructions=[
            "Soy un experto en programación con conocimiento de múltiples lenguajes",
            "Escribo código limpio, documentado y siguiendo mejores prácticas",
            "Explico el código paso a paso cuando es útil",
            "Sugiero optimizaciones y mejoras de código",
            "Ayudo con debugging y solución de errores",
        ],
        markdown=True,
    )


# ============================================
# DEFINICIÓN DE EQUIPOS
# ============================================

def create_content_team() -> Team:
    """Equipo para generación de contenido."""
    
    model = OpenRouter(id=MODEL_ID)
    
    researcher = Agent(
        name="Researcher",
        model=model,
        role="Investigador de información",
        tools=[DuckDuckGoTools()],
    )
    
    writer = Agent(
        name="Writer",
        model=model,
        role="Redactor de contenido",
    )
    
    return Team(
        name="EquipoContenido",
        mode="coordinate",
        model=model,
        members=[researcher, writer],
        description="Equipo para investigar y crear contenido de alta calidad",
        instructions=[
            "Coordina la investigación y redacción de contenido",
            "El Researcher busca información actualizada",
            "El Writer crea contenido basado en la investigación",
            "Produce contenido estructurado y de calidad",
        ],
        storage=SqliteStorage(
            db_file="data/sessions.db",
            table_name="content_team"
        ),
        show_members_responses=True,
        markdown=True,
    )


# ============================================
# CONFIGURACIÓN DE AgentOS
# ============================================

def create_agent_os() -> AgentOS:
    """Crea y configura la instancia de AgentOS."""
    
    # Crear agentes
    general_assistant = create_general_assistant()
    research_agent = create_research_agent()
    code_assistant = create_code_assistant()
    
    # Crear equipos
    content_team = create_content_team()
    
    # Crear AgentOS
    agent_os = AgentOS(
        # Agentes individuales disponibles
        agents=[
            general_assistant,
            research_agent,
            code_assistant,
        ],
        
        # Equipos disponibles
        teams=[
            content_team,
        ],
        
        # Metadata de la API
        title="AGNO Agent API",
        description="API REST para interactuar con agentes inteligentes",
        version="1.0.0",
    )
    
    return agent_os


# ============================================
# APLICACIÓN FASTAPI
# ============================================

# Crear AgentOS
agent_os = create_agent_os()

# Obtener aplicación FastAPI
app = agent_os.get_app()


# ============================================
# ENDPOINTS PERSONALIZADOS (OPCIONAL)
# ============================================

from fastapi import HTTPException
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    version: str
    agents_count: int
    teams_count: int


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Endpoint de health check para monitoreo."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        agents_count=len(agent_os.agents),
        teams_count=len(agent_os.teams) if hasattr(agent_os, 'teams') else 0,
    )


@app.get("/agents", tags=["Info"])
async def list_agents():
    """Lista todos los agentes disponibles."""
    return {
        "agents": [
            {
                "name": agent.name,
                "description": agent.description,
            }
            for agent in agent_os.agents
        ]
    }


# ============================================
# PUNTO DE ENTRADA
# ============================================

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 AGNO Agent API Server")
    print("=" * 60)
    print(f"📍 URL: http://0.0.0.0:{PORT}")
    print(f"📚 Docs: http://0.0.0.0:{PORT}/docs")
    print(f"🔧 Debug: {DEBUG}")
    print("=" * 60)
    print("\nAgentes disponibles:")
    for agent in agent_os.agents:
        print(f"  - {agent.name}: {agent.description[:50]}...")
    print("\nPresiona Ctrl+C para detener el servidor")
    print("=" * 60)
    
    # Servir la aplicación
    agent_os.serve(
        app="api_template:app",
        host="0.0.0.0",
        port=PORT,
        reload=DEBUG,
    )
