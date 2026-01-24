---
name: agno-system-builder
description: >
  Skill experto para diseñar, implementar y desplegar sistemas de agentes
  inteligentes usando el framework AGNO (Python). Usar cuando el usuario
  pida crear agentes, equipos multi-agente, workflows, sistemas RAG,
  generación de imágenes/videos con IA, o cualquier proyecto con AGNO/Agno AGI. 
  Cubre los 6 niveles de arquitectura agéntica: Agentes básicos, Tools, Memory, 
  Knowledge (RAG), Teams/Workflows, y Culture (experimental). Incluye integración
  con Fal.ai para generación multimedia (FLUX para imágenes, Veo 3.1 para videos).
  Incluye ejemplos oficiales de la documentación: Social Media Agent (análisis de 
  sentimiento en Twitter/X), Web Extraction Agent (Firecrawl + Pydantic), 
  HackerNews Team, Content Team, y Reddit Post Generator Team.
  Incluye Context Compression (v2.2.3), Token Counting, Tracing avanzado (v2.3.5),
  y el nuevo sistema de Skills de AGNO.
---

# AGNO System Builder

Skill completo para construir sistemas de agentes inteligentes con **AGNO** (sucesor de Phidata).

## 🔑 Credenciales Configuradas

### Google AI - NanoBanana (Generación de Imágenes) ⭐ RECOMENDADO
```bash
GOOGLE_API_KEY=AIzaSyAfZ8Z0plcUJ_AYat_CHASlQ5DzMaq0vl4
```

**Modelo:** `gemini-2.5-flash-image` (Nano Banana)
- Herramienta nativa de AGNO: `NanoBananaTools`
- Aspect ratios: `1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`

### Fal.ai (Videos con Veo 3.1)
```bash
FAL_KEY=1cd0e510-c208-4248-9076-c6d5e6be1a14:d6809264b5234bdf8bc77b4733a8d0b1
```

**Modelos disponibles:**
- `fal-ai/veo3.1` - **Videos con audio y diálogos** ⭐ (Google Veo 3.1)
- `fal-ai/flux/dev` - Imágenes (alternativa a NanoBanana)
- `fal-ai/flux/schnell` - Imágenes ultra rápido
- `fal-ai/flux-pro/v1.1-ultra` - Imágenes máxima calidad 2K

### OpenRouter (LLMs y alternativas)
```bash
OPENROUTER_API_KEY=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
```

**Modelos disponibles:**
- `google/gemini-2.5-flash` - LLM rápido y económico (recomendado)
- `google/gemini-3-pro-preview` - LLM más capaz
- `google/gemini-3-pro-image-preview` - Imágenes (alternativa a NanoBanana)

> 📖 Ver `references/fal_integration.md` para documentación completa

### Browserbase (Automatización de Navegador con IA) ⭐ NUEVO
```bash
BROWSERBASE_API_KEY=bb_live_uyHSRbZ7_5XT0kNvltt1xJfxfcQ
BROWSERBASE_PROJECT_ID=35743d70-110d-427b-adad-1e8fb780bfd3
```

**Uso con AGNO:** Stagehand MCP Server
- Navegación web automatizada con IA
- Extracción de datos estructurados
- Screenshots y capturas
- Interacción con elementos del DOM

> 📖 Ver `references/browserbase_tools.md` para documentación completa

### Servidor de Producción
```
Host: 168.231.98.115
Usuario: root
Contraseña: Superadmin.25
Puerto AgentOS: 7777
```

---

## 🎯 Triggers de Activación

Este skill se activa cuando el usuario menciona:
- "crear agente con AGNO/Agno"
- "sistema multi-agente"
- "equipo de agentes"
- "workflow de agentes"
- "agente con memoria"
- "agente con RAG/conocimiento"
- "desplegar agente con FastAPI"
- "AgentOS"
- "agentic RAG"
- Cualquier referencia a Phidata (AGNO es su sucesor)

**Triggers de Generación Multimedia:**
- "generar imagen con IA"
- "crear video con IA"
- "Fal.ai" / "FLUX" / "Veo 3.1"
- "NanoBanana" / "Nano Banana"
- "agente multimedia"
- "generar thumbnail / poster / arte"
- "video con diálogo / audio"
- "text-to-image" / "text-to-video"

**Triggers de Agentes Especializados (Ejemplos Oficiales):**
- "agente de redes sociales" / "social media agent"
- "análisis de sentimiento" / "sentiment analysis"
- "agente de Twitter/X"
- "web scraping agent" / "extracción web"
- "Firecrawl"
- "HackerNews" / "hacker news team"
- "content team" / "equipo de contenido"
- "Reddit agent" / "publicar en Reddit"
- "investigador web" / "web researcher"

**Triggers de Automatización Web (Browserbase):**
- "browserbase" / "BrowserbaseTools"
- "navegador headless" / "headless browser"
- "automatizar navegador" / "browser automation"
- "web scraping con agente" / "AI web scraping"
- "extraer contenido web" / "extract web content"
- "screenshot de página" / "page screenshot"
- "navegar página" / "navigate to page"

**Triggers de Optimización y Observabilidad (Nuevos):**
- "context compression" / "compresión de contexto"
- "CompressionManager"
- "token counting" / "conteo de tokens"
- "tracing" / "observabilidad"
- "batch processing"
- "get_traces" / "get_spans"
- "workflow tracing"
- "AGNO skills" / "skill system"
- "LocalSkills"

---

## 📚 Arquitectura de 6 Niveles de AGNO

AGNO organiza los sistemas agénticos en 6 niveles progresivos:

| Nivel | Componente | Descripción |
|-------|------------|-------------|
| 1 | **Agent Básico** | LLM + Instructions + Description |
| 2 | **Tools** | Capacidades externas (web, APIs, código) |
| 3 | **Memory** | Persistencia de sesiones y memorias de usuario |
| 4 | **Knowledge** | RAG con bases vectoriales |
| 5 | **Teams/Workflows** | Orquestación multi-agente |
| 6 | **Culture** | Conocimiento compartido entre agentes (experimental) |

---

## 🔧 Workflow Principal: Crear Proyecto AGNO

### Paso 1: Definir Requisitos

Antes de escribir código, clarificar con el usuario:

1. **Tipo de sistema**: ¿Agente único, equipo o workflow?
2. **Capacidades necesarias**: ¿Búsqueda web, RAG, memoria, APIs?
3. **Modelo LLM preferido**: OpenAI, Anthropic, OpenRouter, Ollama
4. **Persistencia**: ¿Necesita memoria entre sesiones?
5. **Deployment**: ¿Local, API REST, o AgentOS UI?

### Paso 2: Estructura del Proyecto

```
mi-proyecto-agno/
├── .env                    # API keys (NUNCA commitear)
├── .env.example            # Plantilla de variables
├── requirements.txt        # Dependencias
├── main.py                 # Punto de entrada
├── agents/                 # Definiciones de agentes
│   ├── __init__.py
│   └── my_agent.py
├── tools/                  # Herramientas personalizadas
│   └── custom_tools.py
├── knowledge/              # Bases de conocimiento
│   └── docs/
└── README.md
```

### Paso 3: Configurar Entorno

```bash
# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Instalar dependencias base
pip install agno python-dotenv

# Dependencias por funcionalidad:
pip install openai                    # Para OpenAI
pip install anthropic                 # Para Claude
pip install duckduckgo-search         # Para búsqueda web
pip install lancedb tantivy           # Para RAG
pip install sqlalchemy                # Para memoria SQL
pip install pgvector psycopg          # Para PostgreSQL + pgvector
```

### Paso 4: Configurar API Keys

Crear archivo `.env`:

```bash
# === MODELOS LLM ===
# OpenAI
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx

# Anthropic (Claude)
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx

# OpenRouter (acceso a múltiples modelos) - TU KEY CONFIGURADA
OPENROUTER_API_KEY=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

# === OPCIONAL ===
# Para embeddings alternativos
COHERE_API_KEY=xxxxxxxx

# Para bases de datos
DATABASE_URL=postgresql://user:pass@localhost:5432/agno_db
```

---

## 🗄️ Sistema de Base de Datos (AGNO v2)

### Nueva Arquitectura de DB

AGNO v2 usa `agno.db` en lugar del antiguo `agno.storage`:

```python
from agno.agent import Agent
from agno.db.sqlite import SQLiteDb  # Nuevo import

# Configurar base de datos
db = SQLiteDb(id="my_agent_db", db_file="agno.db")

# Inicializar agente con DB
agent = Agent(db=db)
```

### Bases de Datos Soportadas

| Base de Datos | Clase | Uso |
|---------------|-------|-----|
| SQLite | `SQLiteDb` / `AsyncSqliteDb` | Desarrollo local |
| PostgreSQL | `PostgresDb` / `AsyncPostgresDb` | Producción |
| MongoDB | `MongoDb` | NoSQL documentos |
| DynamoDB | `DynamoDb` | AWS serverless |
| Firestore | `FirestoreDb` | Google Cloud |
| Redis | `RedisDb` | Cache/sesiones rápidas |
| MySQL | `MySQLDb` | SQL tradicional |
| Supabase | `SupabaseDb` | PostgreSQL managed |
| SingleStore | `SingleStoreDb` | Analytics real-time |
| SurrealDB | `SurrealDb` | Multi-modal |
| JSON | `JsonDb` | Archivos locales |
| In-Memory | `InMemoryDb` | Testing/demos |

### Parámetros de Base de Datos

```python
from agno.db.postgres import PostgresDb

db = PostgresDb(
    db_url="postgresql://user:password@localhost:5432/my_database",
    session_table="my_session_table",      # Tabla para sesiones
    memory_table="my_memory_table",        # Tabla para memorias
    cultural_knowledge_table="my_culture", # Tabla para cultura
)
```

### Añadir Historial al Contexto

```python
agent = Agent(
    db=db,
    add_history_to_context=True,  # Añadir historial persistido al contexto
    num_history_runs=3,           # Cuántos mensajes añadir
)
```

### Recuperar Sesiones

```python
# Ejecutar y crear sesión
agent.print_response("¿Cuál es la capital de Francia?", session_id="123")

# Recuperar sesión
session_history = agent.get_session(session_id="123")
```

### Migraciones de Base de Datos

```python
import asyncio
from agno.db.migrations import MigrationManager
from agno.db.postgres import AsyncPostgresDb

db = AsyncPostgresDb(db_url="postgresql+psycopg://ai:ai@localhost:5532/ai")

async def run_migrations():
    await MigrationManager(db).up()
    
    # O migrar tabla específica
    await MigrationManager(db).up(table_type="memory", target_version="2.0.0")

asyncio.run(run_migrations())
```

**Tipos de tabla**: `session`, `memory`, `metrics`, `eval`, `knowledge`, `culture`

---

## 🤖 Modelos LLM Soportados

### OpenAI

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),  # o "gpt-4o", "gpt-4-turbo"
    description="Agente con OpenAI"
)
```

**Modelos disponibles:**
- `gpt-4o` - Más capaz, multimodal
- `gpt-4o-mini` - Rápido y económico
- `gpt-4-turbo` - Balance rendimiento/costo
- `o1-preview`, `o1-mini` - Razonamiento avanzado

### Anthropic (Claude)

```python
from agno.agent import Agent
from agno.models.anthropic import Claude

agent = Agent(
    model=Claude(id="claude-sonnet-4-20250514"),
    description="Agente con Claude"
)
```

**Modelos disponibles:**
- `claude-sonnet-4-20250514` - Recomendado general
- `claude-3-5-sonnet-20241022` - Muy capaz
- `claude-3-haiku-20240307` - Rápido y económico
- `claude-3-opus-20240229` - Máxima capacidad

### OpenRouter (Múltiples Proveedores) - RECOMENDADO

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),  # Tu modelo preferido
    description="Agente con Gemini vía OpenRouter"
)
```

**Modelos populares en OpenRouter:**
- `google/gemini-2.5-flash` - Gemini rápido ⭐ RECOMENDADO
- `google/gemini-3-pro-preview` - Gemini Pro
- `meta-llama/llama-3-70b-instruct` - Llama 3
- `mistralai/mistral-large` - Mistral
- `anthropic/claude-3.5-sonnet` - Claude vía OpenRouter

### Ollama (Modelos Locales)

```python
from agno.agent import Agent
from agno.models.ollama import Ollama

agent = Agent(
    model=Ollama(id="llama3.2"),  # o "mistral", "codellama"
    description="Agente con modelo local"
)
```

---

## 🛠️ Sistema de Herramientas (Tools)

### Cómo Funcionan las Tools

1. El agente envía contexto y definiciones de tools al modelo
2. El modelo responde con un mensaje o llamada a tool
3. Si hay tool call, se ejecuta y el resultado vuelve al modelo
4. El loop continúa hasta respuesta final sin tool calls

### Herramientas Integradas

```python
# Búsqueda Web
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.googlesearch import GoogleSearchTools

# Finanzas
from agno.tools.yfinance import YFinanceTools

# Ejecución de código
from agno.tools.python import PythonTools

# Archivos
from agno.tools.file import FileTools

# Shell/Terminal
from agno.tools.shell import ShellTools

# APIs HTTP
from agno.tools.requests import RequestsTools

# Reasoning
from agno.tools.reasoning import ReasoningTools

# Knowledge Management
from agno.tools.knowledge import KnowledgeTools

# Memory Management
from agno.tools.memory import MemoryTools

# Workflow Execution
from agno.tools.workflow import WorkflowTools

# Hacker News
from agno.tools.hackernews import HackerNewsTools
```

### Crear Tool Básica

```python
from agno.tools import tool

@tool
def get_weather(city: str) -> str:
    """Get the weather for a given city.
    
    Args:
        city (str): The city to get the weather for.
    """
    return f"The weather in {city} is sunny."

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    tools=[get_weather],
    show_tool_calls=True,
)
```

### Decorador @tool - Parámetros Avanzados

```python
@tool(
    name="fetch_stories",                    # Nombre personalizado
    description="Get top stories",           # Descripción personalizada
    requires_confirmation=True,              # Requiere confirmación del usuario
    requires_user_input=True,                # Requiere input del usuario
    external_execution=True,                 # Ejecución externa
    show_result=True,                        # Mostrar resultado (default True)
    stop_after_tool_call=True,               # Parar después de ejecutar
    cache_results=True,                      # Cachear resultados
    cache_dir="/tmp/cache",                  # Directorio de cache
    cache_ttl=3600,                          # TTL del cache en segundos
    tool_hooks=[logger_hook],                # Hooks antes/después
)
def my_tool(param: str) -> str:
    """Descripción clara para el LLM."""
    return result
```

### Usar RunContext en Tools

```python
from agno.run import RunContext
from agno.db.sqlite import SQLiteDb

def add_item(run_context: RunContext, item: str) -> str:
    """Add an item to the shopping list."""
    if not run_context.session_state:
        run_context.session_state = {}
    run_context.session_state["shopping_list"].append(item)
    return f"List is now {run_context.session_state['shopping_list']}"

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    session_state={"shopping_list": []},
    db=SQLiteDb(db_file="agents.db"),
    tools=[add_item],
    instructions="Current state: {shopping_list}",
)
```

### Crear Toolkit Personalizado

```python
from agno.tools import Toolkit
from typing import List

class ShellTools(Toolkit):
    def __init__(self, working_directory: str = "/"):
        self.working_directory = working_directory
        tools = [self.run_shell_command, self.list_files]
        super().__init__(name="shell_tools", tools=tools)
    
    def run_shell_command(self, args: List[str], tail: int = 100) -> str:
        """Runs a shell command and returns the output.
        
        Args:
            args: The command as a list of strings.
            tail: Number of lines to return.
        """
        import subprocess
        result = subprocess.run(args, capture_output=True, text=True, cwd=self.working_directory)
        return "\n".join(result.stdout.split("\n")[-tail:])
    
    def list_files(self, directory: str) -> str:
        """List files in directory.
        
        Args:
            directory: Directory to list.
        """
        import os
        return "\n".join(os.listdir(os.path.join(self.working_directory, directory)))
```

### Tool Call Limit

```python
agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    tools=[YFinanceTools()],
    tool_call_limit=3,  # Máximo 3 tool calls por run
)
```

### ReasoningTools (Razonamiento Paso a Paso)

```python
from agno.tools.reasoning import ReasoningTools

agent = Agent(
    model=Claude(id="claude-3-7-sonnet-latest"),
    tools=[
        ReasoningTools(
            think=True,           # Tool de scratchpad
            analyze=True,         # Tool de análisis
            add_instructions=True,
            add_few_shot=True,
        ),
        YFinanceTools(),
    ],
)

agent.print_response("Analiza si debería invertir en NVDA vs TSLA", stream=True)
```

---

## 💾 Patrones de Memoria

### Memoria de Sesión (SQLite)

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.db.sqlite import SQLiteDb

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    db=SQLiteDb(
        db_file="data/agent_memory.db",
    ),
    add_history_to_context=True,  # Incluir historial en contexto
    num_history_runs=5,
)
```

### Memoria de Sesión (PostgreSQL)

```python
from agno.agent import Agent
from agno.db.postgres import PostgresDb

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    db=PostgresDb(
        db_url="postgresql://user:pass@localhost:5432/agno",
    ),
)
```

### Memoria Agéntica (Hechos del Usuario)

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.db.sqlite import SQLiteDb

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    db=SQLiteDb(db_file="data/memory.db"),
    enable_agentic_memory=True,  # Recordar hechos sobre el usuario
    user_id="user_123",          # Identificador único del usuario
)

# El agente recordará automáticamente información como:
# "Me llamo Juan" → Guarda: usuario se llama Juan
# "Prefiero Python" → Guarda: usuario prefiere Python
```

### MemoryTools (Gestión Manual de Memorias)

```python
from agno.tools.memory import MemoryTools

memory_tools = MemoryTools(
    db=SQLiteDb(db_file="memory.db"),
    enable_think=True,
    enable_get_memories=True,
    enable_add_memory=True,
    enable_update_memory=True,
    enable_delete_memory=True,
    enable_analyze=True,
)

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    tools=[memory_tools],
)
```

---

## 📚 Knowledge Base (RAG)

### Arquitectura de Knowledge

1. **Content Ingestion**: Readers parsean archivos
2. **Chunking**: Estrategias dividen en piezas
3. **Embedding**: Chunks → vectores
4. **Vector Storage**: Almacenamiento en vector DB
5. **Retrieval**: Búsqueda por similitud

### RAG con PgVector (Producción)

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.knowledge.knowledge import Knowledge
from agno.vectordb.pgvector import PgVector, SearchType
from agno.knowledge.embedder.openai import OpenAIEmbedder

db_url = "postgresql+psycopg://ai:ai@localhost:5532/ai"

knowledge = Knowledge(
    vector_db=PgVector(
        table_name="documentos",
        db_url=db_url,
        search_type=SearchType.hybrid,  # vector | keyword | hybrid
        embedder=OpenAIEmbedder(id="text-embedding-3-small"),
    ),
)

# Cargar documentos
knowledge.add_content(
    url="https://ejemplo.com/documento.pdf"
)

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    knowledge=knowledge,
    search_knowledge=True,  # Agentic RAG - agente decide cuándo buscar
    instructions=[
        "Siempre consulta la base de conocimiento antes de responder.",
        "Cita las fuentes cuando uses información del documento."
    ]
)
```

### RAG con LanceDB (Desarrollo)

```python
from agno.knowledge.knowledge import Knowledge
from agno.vectordb.lancedb import LanceDb

knowledge = Knowledge(
    vector_db=LanceDb(
        uri="data/vectordb",
        table_name="documentos",
    )
)
```

### Agentic RAG vs Traditional RAG

```python
# Agentic RAG (RECOMENDADO) - Agente decide cuándo buscar
agent = Agent(
    knowledge=knowledge,
    search_knowledge=True,
)

# Traditional RAG - Siempre incluye conocimiento
agent = Agent(
    knowledge=knowledge,
    add_knowledge_to_context=True,
)
```

### Vector Databases Soportadas

| Vector DB | Clase | Hybrid Search |
|-----------|-------|---------------|
| PgVector | `PgVector` | ✅ Sí |
| LanceDB | `LanceDb` | ✅ Sí |
| Pinecone | `PineconeDb` | ❌ No |
| Qdrant | `Qdrant` | ✅ Sí |
| Milvus | `Milvus` | ✅ Sí |
| Weaviate | `Weaviate` | ✅ Sí |
| MongoDB Atlas | `MongoDb` | ✅ Sí |

### Tipos de Búsqueda

```python
from agno.vectordb.pgvector import PgVector, SearchType

# Vector - búsqueda semántica
vector_db = PgVector(search_type=SearchType.vector, ...)

# Keyword - búsqueda por palabras exactas
vector_db = PgVector(search_type=SearchType.keyword, ...)

# Hybrid - combina ambas (RECOMENDADO)
vector_db = PgVector(search_type=SearchType.hybrid, ...)
```

### Rerankers

```python
from agno.knowledge.reranker.cohere import CohereReranker

vector_db = PgVector(
    table_name="embeddings",
    db_url=db_url,
    search_type=SearchType.hybrid,
    reranker=CohereReranker(),
)
```

### Estrategias de Chunking

```python
from agno.knowledge.chunking.fixed_size import FixedSizeChunking
from agno.knowledge.chunking.semantic import SemanticChunking
from agno.knowledge.chunking.recursive import RecursiveChunking
from agno.knowledge.chunking.document import DocumentChunking
from agno.knowledge.chunking.row import RowChunking        # Para CSV
from agno.knowledge.chunking.markdown import MarkdownChunking
from agno.knowledge.chunking.agentic import AgenticChunking

# Usar en reader
from agno.knowledge.reader.pdf_reader import PDFReader

knowledge.add_content(
    path="document.pdf",
    reader=PDFReader(
        chunking_strategy=SemanticChunking(),
    ),
)
```

### Readers Disponibles

```python
from agno.knowledge.reader.pdf_reader import PDFReader
from agno.knowledge.reader.csv_reader import CSVReader
from agno.knowledge.reader.json_reader import JSONReader
from agno.knowledge.reader.markdown_reader import MarkdownReader
from agno.knowledge.reader.docx_reader import DocxReader
from agno.knowledge.reader.website_reader import WebsiteReader
from agno.knowledge.reader.youtube_reader import YouTubeReader
from agno.knowledge.reader.web_search_reader import WebSearchReader
```

### Embedders

```python
from agno.knowledge.embedder.openai import OpenAIEmbedder
from agno.knowledge.embedder.google import GeminiEmbedder
from agno.knowledge.embedder.sentence_transformer import SentenceTransformerEmbedder
from agno.knowledge.embedder.cohere import CohereEmbedder
```

### RAG con Múltiples Fuentes

```python
from agno.knowledge.combined import CombinedKnowledgeBase
from agno.knowledge.pdf import PDFKnowledgeBase
from agno.knowledge.website import WebsiteKnowledgeBase
from agno.knowledge.text import TextKnowledgeBase

knowledge = CombinedKnowledgeBase(
    sources=[
        PDFKnowledgeBase(path="docs/"),
        WebsiteKnowledgeBase(urls=["https://docs.agno.com"]),
        TextKnowledgeBase(texts=["Información adicional..."]),
    ],
    vector_db=LanceDb(uri="data/combined_kb")
)
```

### Knowledge con Metadata y Filtros

```python
# Añadir con metadata
knowledge.add_content(
    path="document.pdf",
    metadata={"department": "hr", "type": "policy"},
)

# Buscar con filtros
results = knowledge.search(
    query="vacation policy",
    max_results=5,
    filters={"department": "hr"},
)
```

### Async Knowledge

```python
import asyncio

async def setup_knowledge():
    await knowledge.add_content_async(
        url="https://example.com/doc.pdf",
        metadata={"source": "web"},
    )
    
    await agent.aprint_response(
        "¿Qué dice el documento?",
        markdown=True,
    )

asyncio.run(setup_knowledge())
```

---

## 👥 Equipos Multi-Agente (Teams)

### Modos de Equipo

| Modo | Descripción |
|------|-------------|
| `coordinate` | Líder descompone tarea y delega a miembros |
| `collaborate` | Agentes colaboran libremente |
| `route` | Líder enruta a un solo agente según la tarea |
| `sequential` | Agentes ejecutan en secuencia definida |

### Equipo con Coordinador

```python
from agno.agent import Agent
from agno.team import Team
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools

model = OpenRouter(id="google/gemini-2.5-flash")

# Agente 1: Investigador
researcher = Agent(
    name="Investigador",
    role="Busca información en la web",
    model=model,
    tools=[DuckDuckGoTools()],
    instructions=["Busca información relevante y actualizada"]
)

# Agente 2: Escritor
writer = Agent(
    name="Escritor",
    role="Redacta contenido basado en la investigación",
    model=model,
    instructions=["Escribe de forma clara y estructurada"]
)

# Agente 3: Editor
editor = Agent(
    name="Editor",
    role="Revisa y mejora el contenido",
    model=model,
    instructions=["Corrige errores y mejora la claridad"]
)

# Equipo coordinado
team = Team(
    name="EquipoContenido",
    mode="coordinate",  # El líder coordina las tareas
    model=model,
    members=[researcher, writer, editor],
    instructions=[
        "Coordina al equipo para crear contenido de alta calidad.",
        "Primero investiga, luego escribe, finalmente edita."
    ],
    show_tool_calls=True,
    show_members_responses=True,
)

# Ejecutar
team.print_response("Escribe un artículo sobre IA generativa", stream=True)
```

### Teams con Persistencia

```python
from agno.db.sqlite import SQLiteDb

db = SQLiteDb(db_file="team.db")

team = Team(
    db=db,  # Persistir sesiones del equipo
    mode="coordinate",
    members=[agent1, agent2],
)
```

---

## 🔄 Workflows (Flujos Deterministas)

```python
from agno.workflow import Workflow
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
import asyncio

model = OpenRouter(id="google/gemini-2.5-flash")

# Agentes del workflow
analyst = Agent(name="Analista", model=model)
developer = Agent(name="Desarrollador", model=model)
reviewer = Agent(name="Revisor", model=model)

# Definir flujo
async def development_flow(topic: str):
    """Workflow de desarrollo de software."""
    
    # Paso 1: Análisis
    print("📋 Paso 1: Analizando requisitos...")
    analysis = await analyst.arun(f"Analiza los requisitos para: {topic}")
    
    # Paso 2: Desarrollo
    print("💻 Paso 2: Desarrollando solución...")
    code = await developer.arun(
        f"Desarrolla código basado en este análisis: {analysis.content}"
    )
    
    # Paso 3: Revisión
    print("🔍 Paso 3: Revisando código...")
    review = await reviewer.arun(
        f"Revisa este código y sugiere mejoras: {code.content}"
    )
    
    return {
        "analysis": analysis.content,
        "code": code.content,
        "review": review.content
    }

# Ejecutar workflow
if __name__ == "__main__":
    result = asyncio.run(development_flow("API REST para gestión de tareas"))
    print("\n✅ Workflow completado!")
```

### WorkflowTools

```python
from agno.tools.workflow import WorkflowTools

workflow_tools = WorkflowTools(
    workflow=my_workflow,
    enable_think=True,
    enable_analyze=True,
)

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    tools=[workflow_tools],
)
```

---

## 🧠 Culture (Experimental)

Culture permite que los agentes compartan conocimiento universal y mejores prácticas.

### Diferencia Culture vs Memory

- **Culture**: "Cómo hacemos las cosas" → Principios universales
- **Memory**: "Qué sé de ti" → Hechos específicos del usuario

### Configuración de Culture

```python
from agno.agent import Agent
from agno.db.sqlite import SQLiteDb

db = SQLiteDb(db_file="agno.db")

agent = Agent(
    db=db,
    add_culture_to_context=True,     # Leer cultura
    update_cultural_knowledge=True,  # Actualizar automáticamente
)
```

### Tres Enfoques para Culture

**1. Automático** (`update_cultural_knowledge=True`):
```python
agent = Agent(
    db=db,
    add_culture_to_context=True,
    update_cultural_knowledge=True,  # Se actualiza después de cada run
)
```

**2. Agéntico** (`enable_agentic_culture=True`):
```python
agent = Agent(
    db=db,
    add_culture_to_context=True,
    enable_agentic_culture=True,  # Agente decide cuándo actualizar
)
```

**3. Manual** (CultureManager):
```python
from agno.culture.manager import CultureManager
from agno.db.schemas.culture import CulturalKnowledge

culture_manager = CultureManager(db=db, model=Claude(id="claude-sonnet-4-5"))

# Crear conocimiento cultural
doc_standard = CulturalKnowledge(
    name="Documentation Standard",
    summary="All docs follow: Example → Explanation → Validation",
    categories=["documentation", "engineering"],
    content=(
        "1. Start with a minimal working example\n"
        "2. Explain key concepts\n"
        "3. Provide validation steps"
    ),
)

culture_manager.add_cultural_knowledge(doc_standard)
```

---

## ⚙️ Context Compression

Reduce el uso de tokens comprimiendo resultados de tools.

```python
from agno.compression.manager import CompressionManager

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    tools=[DuckDuckGoTools()],
    compress_tool_results=True,  # Habilitar compresión
)

# Personalizado
compression_manager = CompressionManager(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    threshold=3,  # Comprimir después de 3 tool calls
)

agent = Agent(
    compression_manager=compression_manager,
    compress_tool_results=True,
)
```

---

## 🪝 Hooks y Guardrails

### Pre-Hooks (Validación de Entrada)

```python
from agno.agent import Agent
from agno.exceptions import CheckTrigger, InputCheckError
from agno.run.agent import RunInput

def validate_input_length(run_input: RunInput) -> None:
    """Pre-hook para validar longitud del input."""
    max_length = 1000
    if len(run_input.input_content) > max_length:
        raise InputCheckError(
            f"Input too long. Max {max_length} characters allowed",
            check_trigger=CheckTrigger.INPUT_NOT_ALLOWED,
        )

agent = Agent(
    name="My Agent",
    model=OpenRouter(id="google/gemini-2.5-flash"),
    pre_hooks=[validate_input_length],
)
```

### Post-Hooks (Validación de Salida)

```python
from agno.exceptions import CheckTrigger, OutputCheckError
from agno.run.agent import RunOutput

def validate_output_quality(run_output: RunOutput) -> None:
    """Post-hook para validar calidad de respuesta."""
    if len(run_output.content) < 10:
        raise OutputCheckError(
            "Response too short",
            check_trigger=CheckTrigger.OUTPUT_NOT_ALLOWED,
        )

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    post_hooks=[validate_output_quality],
)
```

### Tool Hooks

```python
from agno.run import RunContext
from typing import Any, Callable, Dict

def audit_tool_calls(
    run_context: RunContext,
    function_name: str,
    function_call: Callable,
    arguments: Dict[str, Any],
):
    """Hook que intercepta llamadas a tools."""
    print(f"Tool called: {function_name} with args: {arguments}")
    # Puedes modificar argumentos o retornar un valor diferente
    return function_call(**arguments)  # Ejecutar normalmente

agent = Agent(
    model=model,
    tools=[MyTools()],
    tool_hooks=[audit_tool_calls],
)
```

### Decorador @hook (Background Execution)

```python
from agno.hooks import hook

@hook(run_in_background=True)
async def send_notification(run_output, agent):
    """Este hook se ejecuta en background sin bloquear."""
    await send_email_notification(run_output.content)

# Requiere AgentOS para background execution
```

### Guardrail de Seguridad

```python
from pydantic import BaseModel

class SafetyCheckResult(BaseModel):
    is_safe: bool
    concerns: list[str]

def content_safety_guardrail(run_input: RunInput) -> None:
    """Guardrail de seguridad de contenido."""
    safety_checker = Agent(
        name="Safety Checker",
        model=OpenAIChat(id="gpt-4o-mini"),
        output_schema=SafetyCheckResult,
    )
    
    result = safety_checker.run(f"Check: '{run_input.input_content}'")
    
    if not result.content.is_safe:
        raise InputCheckError(
            f"Content flagged: {', '.join(result.content.concerns)}",
            check_trigger=CheckTrigger.INPUT_NOT_ALLOWED,
        )

agent = Agent(
    model=model,
    pre_hooks=[content_safety_guardrail],
)
```

> 📖 Ver `references/hooks_guardrails.md` para documentación completa.

---

## 🔌 Integraciones de Plataformas

### Discord Bot

```python
from agno.agent import Agent
from agno.integrations.discord import DiscordClient
from agno.models.openai import OpenAIChat

agent = Agent(
    name="Discord Bot",
    model=OpenAIChat(id="gpt-4o-mini"),
    add_history_to_context=True,
    num_history_runs=3,
)

discord_client = DiscordClient(agent)
if __name__ == "__main__":
    discord_client.serve()  # Requiere DISCORD_BOT_TOKEN
```

### WhatsApp (Evolution API)

```python
from agno.agent import Agent
from agno.integrations.whatsapp import WhatsAppClient

agent = Agent(name="WhatsApp Bot", model=model)
whatsapp_client = WhatsAppClient(agent=agent)
whatsapp_client.serve()  # Requiere EVOLUTION_API_URL, EVOLUTION_API_KEY
```

### Telegram

```python
from agno.agent import Agent
from agno.integrations.telegram import TelegramClient

agent = Agent(name="Telegram Bot", model=model)
telegram_client = TelegramClient(agent=agent)
telegram_client.serve()  # Requiere TELEGRAM_BOT_TOKEN
```

### Slack

```python
from agno.agent import Agent
from agno.integrations.slack import SlackClient

agent = Agent(name="Slack Bot", model=model)
slack_client = SlackClient(agent=agent)
slack_client.serve()  # Requiere SLACK_BOT_TOKEN, SLACK_APP_TOKEN
```

> 📖 Ver `references/integrations.md` para documentación completa.

---

## 📊 Observability y Tracing

### Habilitar Tracing

```python
from agno.db.sqlite import SqliteDb
from agno.tracing import setup_tracing

db = SqliteDb(db_file="tmp/traces.db")
setup_tracing(db=db)  # Llamar una vez al inicio

agent = Agent(
    model=model,
    db=db,  # Los traces se capturan automáticamente
)

# Consultar traces
traces, count = db.get_traces(agent_id=agent.id, limit=10)
for trace in traces:
    print(f"{trace.name}: {trace.duration_ms}ms ({trace.status})")
```

### Custom Logging

```python
import logging
from agno.utils.log import configure_agno_logging

custom_logger = logging.getLogger("my_logger")
handler = logging.FileHandler("agent.log")
custom_logger.addHandler(handler)
custom_logger.setLevel(logging.INFO)

configure_agno_logging(custom_default_logger=custom_logger)
```

### Deshabilitar Telemetry

```bash
export AGNO_TELEMETRY=false
```

```python
agent = Agent(
    model=model,
    telemetry=False,  # Por instancia
)
```

> 📖 Ver `references/observability.md` para documentación completa.

---

## 🖼️ Capacidades Multimodal

### Imágenes como Input

```python
from agno.agent import Agent
from agno.media import Image
from agno.models.openai import OpenAIChat

agent = Agent(model=OpenAIChat(id="gpt-4o"), markdown=True)

agent.print_response(
    "Describe this image",
    images=[Image(url="https://example.com/image.jpg")],
    stream=True,
)
```

### Generar Imágenes

```python
from agno.tools.dalle import DalleTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[DalleTools()],
)
agent.print_response("Create an image of a sunset")
```

### Audio

```python
from agno.models.openai import OpenAIChat
from agno.utils.audio import write_audio_to_file

audio_agent = Agent(
    model=OpenAIChat(
        id="gpt-4o-mini-audio-preview",
        modalities=["text", "audio"],
        audio={"voice": "sage", "format": "wav"},
    ),
)

response = audio_agent.run("Narrate this story...")
if response.response_audio:
    write_audio_to_file(response.response_audio.content, "output.wav")
```

### Archivos como Input

```python
from agno.media import File
from agno.models.anthropic import Claude

agent = Agent(model=Claude(id="claude-sonnet-4-0"))
agent.print_response(
    "Summarize this document",
    files=[File(url="https://example.com/document.pdf")],
)
```

> 📖 Ver `references/multimodal.md` para documentación completa.

---

## 🚀 Deployment con AgentOS

### API REST Básica

```python
# main.py
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.os import AgentOS
from agno.db.sqlite import SQLiteDb
from dotenv import load_dotenv

load_dotenv()

# Definir agente
agent = Agent(
    name="AsistenteAPI",
    model=OpenRouter(id="google/gemini-2.5-flash"),
    description="Asistente inteligente disponible vía API",
    db=SQLiteDb(db_file="data/sessions.db"),
    markdown=True,
)

# Crear AgentOS
agent_os = AgentOS(
    agents=[agent],
    title="Mi Agente API",
    description="API REST para interactuar con el agente"
)

# Obtener app FastAPI
app = agent_os.get_app()

# Servir
if __name__ == "__main__":
    agent_os.serve(app="main:app", reload=True, port=7777)
```

**Ejecutar:**
```bash
python main.py
# API disponible en http://localhost:7777
# Docs Swagger en http://localhost:7777/docs
```

### Múltiples Agentes en AgentOS

```python
from agno.os import AgentOS

agent_os = AgentOS(
    agents=[
        research_agent,
        writing_agent,
        analysis_agent,
    ],
    teams=[
        content_team,
    ],
    title="Sistema Multi-Agente",
)
```

---

## 📋 Templates Listos para Usar

### Template: Agente Básico

```python
"""
Template: Agente Básico con AGNO
Requisitos: pip install agno python-dotenv
"""
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

load_dotenv()

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    description="Eres un asistente útil y conciso.",
    instructions=[
        "Responde de forma clara y directa",
        "Si no sabes algo, admítelo honestamente",
    ],
    markdown=True,
)

if __name__ == "__main__":
    agent.print_response("Hola, ¿cómo puedes ayudarme?", stream=True)
```

### Template: Agente con Herramientas

```python
"""
Template: Agente con Tools
Requisitos: pip install agno python-dotenv duckduckgo-search
"""
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools

load_dotenv()

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    description="Investigador web experto",
    tools=[DuckDuckGoTools()],
    instructions=[
        "Busca información actualizada en la web",
        "Cita las fuentes de tu información",
        "Verifica los datos antes de responder",
    ],
    show_tool_calls=True,
    markdown=True,
)

if __name__ == "__main__":
    agent.print_response(
        "¿Cuáles son las últimas noticias sobre IA?",
        stream=True
    )
```

### Template: Agente con Memoria

```python
"""
Template: Agente con Memoria Persistente
Requisitos: pip install agno python-dotenv
"""
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.db.sqlite import SQLiteDb

load_dotenv()

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    description="Asistente personal con memoria",
    db=SQLiteDb(db_file="data/memory.db"),
    enable_agentic_memory=True,
    user_id="usuario_principal",
    add_history_to_context=True,
    instructions=[
        "Recuerda información importante sobre el usuario",
        "Usa el contexto de conversaciones anteriores",
    ],
    markdown=True,
)

if __name__ == "__main__":
    # El agente recordará esto en futuras sesiones
    agent.print_response("Me llamo Carlos y trabajo en finanzas", stream=True)
    agent.print_response("¿Qué sabes sobre mí?", stream=True)
```

### Template: Agente con RAG

```python
"""
Template: Agente con Knowledge Base (RAG)
Requisitos: pip install agno python-dotenv lancedb tantivy
"""
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.knowledge.knowledge import Knowledge
from agno.vectordb.lancedb import LanceDb

load_dotenv()

# Configurar base de conocimiento
knowledge = Knowledge(
    vector_db=LanceDb(
        uri="data/vectordb",
        table_name="documentos",
    )
)

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    description="Experto en documentación interna",
    knowledge=knowledge,
    search_knowledge=True,
    instructions=[
        "Responde basándote en los documentos de la base de conocimiento",
        "Cita las fuentes específicas cuando sea posible",
        "Si la información no está en los documentos, indícalo claramente",
    ],
    markdown=True,
)

if __name__ == "__main__":
    # Cargar documentos (solo la primera vez)
    # knowledge.add_content(path="docs/")
    
    agent.print_response(
        "¿Qué información hay sobre el proceso de onboarding?",
        stream=True
    )
```

### Template: Equipo Multi-Agente

```python
"""
Template: Equipo de Agentes Coordinado
Requisitos: pip install agno python-dotenv duckduckgo-search
"""
from dotenv import load_dotenv
from agno.agent import Agent
from agno.team import Team
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools

load_dotenv()

model = OpenRouter(id="google/gemini-2.5-flash")

# Definir agentes especializados
researcher = Agent(
    name="Investigador",
    role="Busca y recopila información",
    model=model,
    tools=[DuckDuckGoTools()],
)

analyst = Agent(
    name="Analista",
    role="Analiza datos y extrae insights",
    model=model,
)

writer = Agent(
    name="Redactor",
    role="Crea contenido final",
    model=model,
)

# Crear equipo
team = Team(
    name="EquipoInvestigacion",
    mode="coordinate",
    model=model,
    members=[researcher, analyst, writer],
    instructions=[
        "Coordina al equipo para completar la tarea",
        "1. Primero, el Investigador busca información",
        "2. Luego, el Analista procesa los datos",
        "3. Finalmente, el Redactor crea el entregable",
    ],
    show_members_responses=True,
    markdown=True,
)

if __name__ == "__main__":
    team.print_response(
        "Investiga las tendencias de IA en 2025 y crea un resumen ejecutivo",
        stream=True
    )
```

---

## ⚠️ Solución de Problemas Comunes

### Error: API Key no encontrada

```python
# Verificar que load_dotenv() se llama antes de crear agentes
from dotenv import load_dotenv
load_dotenv()  # ← Debe ir al inicio

# Verificar que el archivo .env existe y tiene el formato correcto
# OPENROUTER_API_KEY=sk-or-v1-xxx (sin comillas)
```

### Error: Modelo no disponible

```python
# Verificar ID del modelo en la documentación del proveedor
# OpenRouter: https://openrouter.ai/models
# OpenAI: https://platform.openai.com/docs/models

# Para OpenRouter, usar el ID completo:
model=OpenRouter(id="google/gemini-2.5-flash")  # ✓ Correcto
model=OpenRouter(id="gemini-flash")             # ✗ Incorrecto
```

### Error: Tool no se ejecuta

```python
# Verificar que show_tool_calls=True para depuración
agent = Agent(
    model=model,
    tools=[my_tool],
    show_tool_calls=True,  # Ver cuándo se llaman tools
)

# Verificar que el docstring de la tool es claro
@tool
def mi_herramienta(param: str) -> str:
    """Descripción CLARA de qué hace y cuándo usarla."""
    pass
```

### Error: Memoria no persiste

```python
# Verificar configuración de db
agent = Agent(
    model=model,
    db=SQLiteDb(db_file="data/memory.db"),
    add_history_to_context=True,  # ← Importante
    # session_id="sesion_unica",   # Opcional: ID fijo de sesión
)
```

### Error: MissingGreenlet (Async DB)

```python
# Usando AsyncPostgresDb/AsyncSqliteDb necesitas engine async
from sqlalchemy.ext.asyncio import create_async_engine
# No mezclar sync y async
```

---

## 🔑 Variables de Entorno Requeridas

```bash
# .env - Ya configurado con tus credenciales

# OpenRouter (PRINCIPAL)
OPENROUTER_API_KEY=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
MODEL_ID=google/gemini-2.5-flash

# Servidor de producción
SERVER_HOST=168.231.98.115
SERVER_PORT=7777
```

---

## 🚀 Deployment a Tu Servidor

### Opción 1: Deploy Directo con SSH

```bash
# Conectar al servidor
ssh root@168.231.98.115
# Contraseña: Superadmin.25

# En el servidor:
cd /opt
git clone tu-repo agno-app
cd agno-app

# Crear entorno
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Crear .env
cat > .env << 'EOF'
OPENROUTER_API_KEY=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
MODEL_ID=google/gemini-2.5-flash
PORT=7777
EOF

# Ejecutar con nohup (persiste después de cerrar SSH)
nohup python -m uvicorn main:app --host 0.0.0.0 --port 7777 &

# O usar screen/tmux
screen -S agno
python main.py
# Ctrl+A, D para desconectar
```

### Opción 2: Deploy con Docker

```bash
# En tu máquina local
docker build -t agno-agent .

# Subir imagen al servidor
docker save agno-agent | ssh root@168.231.98.115 docker load

# En el servidor
ssh root@168.231.98.115
docker run -d \
  --name agno-agent \
  -p 7777:7777 \
  -e OPENROUTER_API_KEY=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 \
  --restart unless-stopped \
  agno-agent
```

### Opción 3: Systemd Service (Producción)

```bash
# Crear archivo de servicio
sudo cat > /etc/systemd/system/agno-agent.service << 'EOF'
[Unit]
Description=AGNO Agent API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/agno-app
Environment=OPENROUTER_API_KEY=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
Environment=MODEL_ID=google/gemini-2.5-flash
Environment=PORT=7777
ExecStart=/opt/agno-app/.venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 7777
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Habilitar e iniciar
sudo systemctl daemon-reload
sudo systemctl enable agno-agent
sudo systemctl start agno-agent

# Ver logs
sudo journalctl -u agno-agent -f
```

### Verificar Deployment

```bash
# Desde cualquier lugar
curl http://168.231.98.115:7777/health

# Ver docs de la API
# Abrir en navegador: http://168.231.98.115:7777/docs
```

---

## 📚 Referencias Adicionales

- Documentación oficial: https://docs.agno.com
- Repositorio GitHub: https://github.com/agno-agi/agno
- Cookbooks: https://github.com/agno-agi/agno/tree/main/cookbook
- LLMs.txt para Claude: https://docs.agno.com/llms.txt

---

## 📂 Documentación Extendida (En Esta Skill)

Esta skill incluye documentación adicional detallada en los siguientes archivos de referencia:

### Core Features
| Archivo | Descripción |
|---------|-------------|
| `references/state_management.md` | Session State, Agentic State, persistencia de estado |
| `references/hooks_guardrails.md` | Pre-hooks, Post-hooks, Tool Hooks, Guardrails |
| `references/dependencies.md` | Inyección de dependencias y contexto dinámico |
| `references/context_compression.md` | **⭐ NUEVO (v2.2.3):** Compresión de contexto para tool results, CompressionManager |
| `references/token_counting.md` | **⭐ NUEVO:** Conteo de tokens para planificación de contexto y compresión |
| `references/agno_skills.md` | **⭐ NUEVO:** Sistema de Skills de AGNO (basado en Anthropic Agent Skills) |

### Integraciones
| Archivo | Descripción |
|---------|-------------|
| `references/integrations.md` | Discord, WhatsApp, Telegram, Slack, FastAPI |
| `references/browserbase_tools.md` | **⭐ NUEVO:** BrowserbaseTools - Navegación web para agentes, scraping con IA, screenshots, optimización de sesiones |
| `references/observability.md` | **⭐ ACTUALIZADO (v2.3.5):** Tracing, Logging, Telemetry, Batch Processing, get_span/get_spans, Workflow Tracing |

### Capacidades Avanzadas
| Archivo | Descripción |
|---------|-------------|
| `references/multimodal.md` | Imágenes, Audio, Video, Archivos como input/output |
| `references/toolkits_extended.md` | Catálogo completo de +50 toolkits disponibles |
| `references/fal_integration.md` | **⭐ NUEVO:** NanoBanana (imágenes nativo AGNO), Fal.ai FLUX, Veo 3.1 (video con audio/diálogos) |
| `references/official_examples.md` | **⭐ NUEVO:** Ejemplos oficiales de la documentación de AGNO (Social Media Agent, Web Extraction, HackerNews Team, Content Team, Reddit Post Generator) |

### Otros Referencias (Existentes)
| Archivo | Descripción |
|---------|-------------|
| `references/cheatsheet.md` | Cheatsheet rápido de comandos |
| `references/deployment.md` | Guía completa de deployment |
| `references/models_reference.md` | Referencia de modelos LLM |
| `references/patterns.md` | Patrones arquitectónicos |
| `references/tools_catalog.md` | Catálogo básico de tools |

### Templates
| Archivo | Descripción |
|---------|-------------|
| `assets/templates/basic_agent.py` | Agente básico |
| `assets/templates/rag_agent.py` | Agente con RAG |
| `assets/templates/team_template.py` | Equipo multi-agente |
| `assets/templates/workflow_template.py` | Workflows |
| `assets/templates/api_template.py` | API REST con FastAPI |
| `assets/templates/multimedia_agent.py` | **⭐ NUEVO:** Agente multimedia (NanoBanana + Fal.ai FLUX + Veo 3.1) |

**Uso**: Lee estos archivos con `view` cuando necesites información detallada sobre cada tema.
