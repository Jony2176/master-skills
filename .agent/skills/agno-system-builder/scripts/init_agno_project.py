#!/usr/bin/env python3
"""
Script: Inicializador de Proyectos AGNO
=======================================

Este script crea la estructura base de un nuevo proyecto AGNO
con todos los archivos necesarios.

Uso:
    python init_agno_project.py mi-proyecto
    python init_agno_project.py mi-proyecto --type team
    python init_agno_project.py mi-proyecto --type api
    python init_agno_project.py mi-proyecto --type workflow

Tipos disponibles:
    basic    - Agente básico (default)
    team     - Equipo multi-agente
    api      - API REST con AgentOS
    workflow - Workflow asíncrono
    full     - Proyecto completo con todo
"""

import argparse
import os
import sys
from pathlib import Path


# Templates de archivos
GITIGNORE_CONTENT = """
# Entorno
.env
.venv/
venv/
env/
__pycache__/
*.pyc

# Datos
data/
*.db
*.sqlite

# IDE
.idea/
.vscode/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Distribución
dist/
build/
*.egg-info/
"""

REQUIREMENTS_CONTENT = """# AGNO Framework
agno>=1.0.0

# Variables de entorno
python-dotenv>=1.0.0

# Herramientas comunes
duckduckgo-search>=4.0.0

# RAG (opcional - descomentar si necesitas)
# lancedb>=0.4.0
# tantivy>=0.21.0

# Base de datos (opcional)
# sqlalchemy>=2.0.0
# psycopg2-binary>=2.9.0

# API (para AgentOS)
uvicorn>=0.27.0
fastapi>=0.109.0
"""

README_CONTENT = """# {project_name}

Proyecto de agentes inteligentes construido con AGNO.

## Requisitos

- Python 3.10+
- API Key de OpenRouter, OpenAI o Anthropic

## Instalación

```bash
# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\\Scripts\\activate  # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Edita .env con tus API keys
```

## Uso

```bash
python main.py
```

## Estructura

```
{project_name}/
├── .env.example    # Template de variables de entorno
├── .gitignore      # Archivos ignorados por git
├── requirements.txt # Dependencias Python
├── main.py         # Punto de entrada principal
├── agents/         # Definiciones de agentes
├── tools/          # Herramientas personalizadas
└── data/           # Datos persistentes (ignorado por git)
```

## Configuración

Edita el archivo `.env` con tus API keys:

```
OPENROUTER_API_KEY=tu-api-key
```

## Licencia

MIT
"""

ENV_EXAMPLE_CONTENT = """# === CONFIGURACIÓN REQUERIDA ===

# OpenRouter (recomendado - acceso a múltiples modelos)
OPENROUTER_API_KEY=sk-or-v1-tu_api_key_aqui

# Alternativamente:
# OPENAI_API_KEY=sk-tu_api_key_aqui
# ANTHROPIC_API_KEY=sk-ant-api03-tu_api_key_aqui

# === CONFIGURACIÓN OPCIONAL ===

# Modelo por defecto
MODEL_ID=google/gemini-2.5-flash

# Puerto del servidor (para API)
PORT=7777

# Modo debug
DEBUG=false
"""

BASIC_MAIN_CONTENT = '''"""
{project_name} - Agente Básico
"""
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

load_dotenv()


def create_agent() -> Agent:
    """Crea el agente principal."""
    return Agent(
        name="{project_name}",
        model=OpenRouter(id="google/gemini-2.5-flash"),
        description="Asistente inteligente",
        instructions=[
            "Responde de forma clara y útil",
            "Si no sabes algo, admítelo",
        ],
        markdown=True,
    )


def main():
    agent = create_agent()
    
    print("🤖 {project_name} - Agente AGNO")
    print("Escribe 'salir' para terminar\\n")
    
    while True:
        user_input = input("Tú: ").strip()
        if user_input.lower() in ["salir", "exit", "quit"]:
            print("👋 ¡Hasta luego!")
            break
        if user_input:
            print("\\nAgente: ", end="")
            agent.print_response(user_input, stream=True)
            print()


if __name__ == "__main__":
    main()
'''

TEAM_MAIN_CONTENT = '''"""
{project_name} - Equipo Multi-Agente
"""
from dotenv import load_dotenv
from agno.agent import Agent
from agno.team import Team
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools

load_dotenv()

MODEL_ID = "google/gemini-2.5-flash"


def create_team() -> Team:
    """Crea el equipo de agentes."""
    model = OpenRouter(id=MODEL_ID)
    
    researcher = Agent(
        name="Investigador",
        model=model,
        tools=[DuckDuckGoTools()],
        role="Busca información",
    )
    
    analyst = Agent(
        name="Analista",
        model=model,
        role="Analiza datos",
    )
    
    return Team(
        name="{project_name}",
        mode="coordinate",
        model=model,
        members=[researcher, analyst],
        instructions=["Coordina al equipo para completar tareas"],
        show_members_responses=True,
        markdown=True,
    )


def main():
    team = create_team()
    
    print("👥 {project_name} - Equipo Multi-Agente")
    print("Escribe 'salir' para terminar\\n")
    
    while True:
        user_input = input("Tú: ").strip()
        if user_input.lower() in ["salir", "exit", "quit"]:
            print("👋 ¡Hasta luego!")
            break
        if user_input:
            print("\\n🔄 Equipo trabajando...\\n")
            team.print_response(user_input, stream=True)
            print()


if __name__ == "__main__":
    main()
'''

API_MAIN_CONTENT = '''"""
{project_name} - API REST con AgentOS
"""
import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.storage.sqlite import SqliteStorage
from agno.os import AgentOS

load_dotenv()

PORT = int(os.getenv("PORT", "7777"))


def create_agent() -> Agent:
    """Crea el agente principal."""
    return Agent(
        name="{project_name}",
        model=OpenRouter(id="google/gemini-2.5-flash"),
        description="Asistente disponible vía API",
        storage=SqliteStorage(db_file="data/sessions.db"),
        markdown=True,
    )


# Crear AgentOS
agent = create_agent()
agent_os = AgentOS(
    agents=[agent],
    title="{project_name} API",
)
app = agent_os.get_app()


if __name__ == "__main__":
    print(f"🚀 API en http://0.0.0.0:{PORT}")
    print(f"📚 Docs en http://0.0.0.0:{PORT}/docs")
    agent_os.serve(app="main:app", host="0.0.0.0", port=PORT, reload=True)
'''

WORKFLOW_MAIN_CONTENT = '''"""
{project_name} - Workflow Asíncrono
"""
import asyncio
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools

load_dotenv()

MODEL_ID = "google/gemini-2.5-flash"


# Agentes del workflow
researcher = Agent(name="Researcher", model=OpenRouter(id=MODEL_ID), tools=[DuckDuckGoTools()])
analyst = Agent(name="Analyst", model=OpenRouter(id=MODEL_ID))
writer = Agent(name="Writer", model=OpenRouter(id=MODEL_ID))


async def content_workflow(topic: str) -> str:
    """Workflow para generar contenido."""
    
    print(f"📚 Investigando: {topic}")
    research = await researcher.arun(f"Investiga sobre: {topic}")
    
    print("🔍 Analizando...")
    analysis = await analyst.arun(f"Analiza esto: {research.content}")
    
    print("✍️ Escribiendo...")
    content = await writer.arun(f"Escribe un artículo basado en: {analysis.content}")
    
    return content.content


async def main():
    print("🔄 {project_name} - Workflow AGNO\\n")
    
    topic = input("Tema a investigar: ").strip()
    if not topic:
        topic = "Inteligencia Artificial en 2025"
    
    result = await content_workflow(topic)
    
    print("\\n" + "=" * 50)
    print("📄 RESULTADO:")
    print("=" * 50)
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
'''


def create_project(name: str, project_type: str = "basic"):
    """Crea la estructura del proyecto."""
    
    # Crear directorio principal
    project_dir = Path(name)
    
    if project_dir.exists():
        print(f"❌ Error: El directorio '{name}' ya existe")
        sys.exit(1)
    
    print(f"🚀 Creando proyecto '{name}' (tipo: {project_type})...")
    
    # Crear estructura de directorios
    directories = ["agents", "tools", "data"]
    
    project_dir.mkdir()
    for dir_name in directories:
        (project_dir / dir_name).mkdir()
        (project_dir / dir_name / ".gitkeep").touch()
    
    # Crear archivos base
    (project_dir / ".gitignore").write_text(GITIGNORE_CONTENT.strip())
    (project_dir / "requirements.txt").write_text(REQUIREMENTS_CONTENT.strip())
    (project_dir / "README.md").write_text(README_CONTENT.format(project_name=name))
    (project_dir / ".env.example").write_text(ENV_EXAMPLE_CONTENT.strip())
    
    # Crear __init__.py
    (project_dir / "agents" / "__init__.py").touch()
    (project_dir / "tools" / "__init__.py").touch()
    
    # Crear main.py según el tipo
    if project_type == "basic":
        main_content = BASIC_MAIN_CONTENT
    elif project_type == "team":
        main_content = TEAM_MAIN_CONTENT
    elif project_type == "api":
        main_content = API_MAIN_CONTENT
    elif project_type == "workflow":
        main_content = WORKFLOW_MAIN_CONTENT
    elif project_type == "full":
        # Para 'full', crear todos los tipos
        main_content = BASIC_MAIN_CONTENT
        (project_dir / "team.py").write_text(TEAM_MAIN_CONTENT.format(project_name=name))
        (project_dir / "api.py").write_text(API_MAIN_CONTENT.format(project_name=name))
        (project_dir / "workflow.py").write_text(WORKFLOW_MAIN_CONTENT.format(project_name=name))
    else:
        main_content = BASIC_MAIN_CONTENT
    
    (project_dir / "main.py").write_text(main_content.format(project_name=name))
    
    print(f"✅ Proyecto '{name}' creado exitosamente!")
    print()
    print("📋 Próximos pasos:")
    print(f"   1. cd {name}")
    print("   2. python -m venv .venv")
    print("   3. source .venv/bin/activate  # Linux/Mac")
    print("   4. pip install -r requirements.txt")
    print("   5. cp .env.example .env")
    print("   6. Edita .env con tu API key")
    print("   7. python main.py")


def main():
    parser = argparse.ArgumentParser(
        description="Inicializa un nuevo proyecto AGNO"
    )
    parser.add_argument(
        "name",
        help="Nombre del proyecto"
    )
    parser.add_argument(
        "--type", "-t",
        choices=["basic", "team", "api", "workflow", "full"],
        default="basic",
        help="Tipo de proyecto (default: basic)"
    )
    
    args = parser.parse_args()
    
    create_project(args.name, args.type)


if __name__ == "__main__":
    main()
