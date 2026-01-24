# 🚀 AGNO Cheatsheet - Referencia Rápida

## Instalación Rápida

```bash
pip install agno python-dotenv duckduckgo-search
```

---

## Agente Básico (Copy-Paste Ready)

```python
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

load_dotenv()

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    description="Asistente útil",
    markdown=True,
)

agent.print_response("Hola!", stream=True)
```

---

## Modelos LLM

### OpenRouter (Recomendado)
```python
from agno.models.openrouter import OpenRouter
model = OpenRouter(id="google/gemini-2.5-flash")
# Otros: "anthropic/claude-3.5-sonnet", "meta-llama/llama-3.3-70b-instruct"
```

### OpenAI
```python
from agno.models.openai import OpenAIChat
model = OpenAIChat(id="gpt-4o-mini")  # o "gpt-4o"
```

### Anthropic
```python
from agno.models.anthropic import Claude
model = Claude(id="claude-sonnet-4-20250514")
```

### Ollama (Local)
```python
from agno.models.ollama import Ollama
model = Ollama(id="llama3.2")
```

---

## Herramientas (Tools)

### Búsqueda Web
```python
from agno.tools.duckduckgo import DuckDuckGoTools
agent = Agent(model=model, tools=[DuckDuckGoTools()])
```

### Tool Personalizada
```python
from agno.tools import tool

@tool
def mi_funcion(param: str) -> str:
    """Descripción de la función."""
    return f"Resultado: {param}"

agent = Agent(model=model, tools=[mi_funcion])
```

### Tool con Confirmación
```python
@tool(requires_confirmation=True)
def accion_peligrosa(param: str) -> str:
    """Acción que requiere confirmación del usuario."""
    return "Ejecutado"
```

---

## Memoria

### SQLite (Persistente)
```python
from agno.storage.sqlite import SqliteStorage

agent = Agent(
    model=model,
    storage=SqliteStorage(db_file="data/memory.db"),
    add_history_to_messages=True,
)
```

### Memoria Agéntica (Hechos)
```python
agent = Agent(
    model=model,
    storage=SqliteStorage(db_file="data/memory.db"),
    enable_agentic_memory=True,
    user_id="user_123",
)
```

---

## RAG (Knowledge Base)

```python
from agno.knowledge.pdf import PDFKnowledgeBase
from agno.vectordb.lancedb import LanceDb

knowledge = PDFKnowledgeBase(
    path="docs/",
    vector_db=LanceDb(uri="data/vectordb", table_name="docs")
)

agent = Agent(
    model=model,
    knowledge=knowledge,
    search_knowledge=True,
)

# Cargar docs (una vez)
knowledge.load()
```

---

## Equipos Multi-Agente

```python
from agno.team import Team

researcher = Agent(name="Researcher", model=model, tools=[DuckDuckGoTools()])
writer = Agent(name="Writer", model=model)

team = Team(
    name="MiEquipo",
    mode="coordinate",  # coordinate | collaborate | route | sequential
    model=model,
    members=[researcher, writer],
    show_members_responses=True,
)

team.print_response("Investiga y escribe sobre IA", stream=True)
```

---

## Workflow Asíncrono

```python
import asyncio
from agno.agent import Agent

async def mi_workflow(topic: str):
    researcher = Agent(name="Researcher", model=model)
    writer = Agent(name="Writer", model=model)
    
    research = await researcher.arun(f"Investiga: {topic}")
    article = await writer.arun(f"Escribe sobre: {research.content}")
    
    return article.content

result = asyncio.run(mi_workflow("IA en 2025"))
```

---

## AgentOS (API REST)

```python
from agno.os import AgentOS

agent_os = AgentOS(agents=[agent], title="Mi API")
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="main:app", port=7777, reload=True)
```

---

## Output Estructurado

```python
from pydantic import BaseModel

class MiSchema(BaseModel):
    campo1: str
    campo2: int

agent = Agent(model=model, response_model=MiSchema)
response = agent.run("...")
print(response.content.campo1)
```

---

## Razonamiento (Thinking)

```python
agent = Agent(
    model=model,
    reasoning=True,  # Activa chain-of-thought
)
```

---

## Parámetros Útiles del Agente

```python
agent = Agent(
    model=model,
    name="MiAgente",                    # Nombre
    description="...",                  # Descripción/personalidad
    instructions=["...", "..."],        # Lista de instrucciones
    tools=[...],                        # Herramientas
    knowledge=knowledge,                # Base de conocimiento
    storage=storage,                    # Persistencia
    markdown=True,                      # Output en markdown
    show_tool_calls=True,               # Mostrar llamadas a tools
    debug_mode=True,                    # Logs detallados
    exponential_backoff=True,           # Retry automático
    reasoning=True,                     # Chain of thought
    enable_agentic_memory=True,         # Memoria de hechos
    user_id="user_123",                 # ID de usuario
    add_history_to_messages=True,       # Incluir historial
)
```

---

## Variables de Entorno (.env)

```bash
# Requerido (al menos uno)
OPENROUTER_API_KEY=sk-or-v1-xxx
OPENAI_API_KEY=sk-xxx
ANTHROPIC_API_KEY=sk-ant-xxx

# Opcional
MODEL_ID=google/gemini-2.5-flash
PORT=7777
DEBUG=false
```

---

## Comandos de Ejecución

```bash
# Ejecutar agente
python main.py

# Servir API
python -m uvicorn main:app --reload --port 7777

# Con hot reload
python main.py  # si usa agent_os.serve(reload=True)
```

---

## Estructura de Proyecto Recomendada

```
mi-proyecto/
├── .env              # API keys
├── .gitignore
├── requirements.txt
├── main.py           # Punto de entrada
├── agents/           # Definiciones de agentes
├── tools/            # Tools personalizadas
├── data/             # DB y vectores
└── docs/             # PDFs para RAG
```

---

## Tips Rápidos

1. **Siempre usa `.env`** - Nunca hardcodees API keys
2. **`show_tool_calls=True`** - Esencial para debugging
3. **`stream=True`** - Mejor UX en respuestas largas
4. **`exponential_backoff=True`** - Maneja rate limits automáticamente
5. **Agentes especializados > monolíticos** - Divide responsabilidades
6. **Instrucciones claras** - Sé específico en el comportamiento esperado
