# Observabilidad

> Tracing, Logging, Telemetry y Observability Integrations

## Agno Tracing

Sistema de observabilidad recomendado para agentes AGNO basado en OpenTelemetry.

### ¿Por Qué es Importante?

- **Debugging**: Ver exactamente qué falló
- **Performance**: Identificar cuellos de botella
- **Cost Tracking**: Monitorear uso de tokens y API calls
- **Behavior Analysis**: Entender patrones de decisión
- **Audit Trail**: Rastrear qué hicieron los agentes y por qué

### Traces y Spans

- **Trace**: Representa una ejecución completa del agente
- **Span**: Una operación individual dentro de esa ejecución

```
Trace (run_id=abc123)
├── Span: Agent Run
│   ├── Span: Model Call (GPT-4o)
│   ├── Span: Tool Call (search_web)
│   │   └── Span: HTTP Request
│   └── Span: Model Call (response)
```

### Configuración Básica

```python
from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.openai import OpenAIChat
from agno.tools.hackernews import HackerNewsTools
from agno.tracing import setup_tracing

# Configurar database para traces
db = SqliteDb(db_file="tmp/traces.db")

# Habilitar tracing (llamar una vez al inicio)
setup_tracing(db=db)

# Crear agente - tracing es automático
agent = Agent(
    name="HackerNews Agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[HackerNewsTools()],
    markdown=True,
    db=db,
)

# Los traces se capturan automáticamente
agent.print_response("What's trending on HackerNews?")

# Consultar traces
traces, count = db.get_traces(agent_id=agent.id, limit=10)
print(f"\nFound {count} traces for agent '{agent.name}'")
for trace in traces:
    print(f"  - {trace.name}: {trace.duration_ms}ms ({trace.status})")
```

### Tracing para Teams

```python
from agno.team import Team
from agno.tracing import setup_tracing

db = SqliteDb(db_file="tmp/traces.db")
setup_tracing(db=db)

team = Team(
    name="Research Team",
    model=OpenAIChat(id="gpt-4o-mini"),
    members=[researcher, analyst],
    db=db,
)

# Traces capturan todas las operaciones del team
team.print_response("Research AI trends")

# Consultar traces del team
traces, count = db.get_traces(team_id=team.id, limit=10)
```

### Datos Capturados

Los traces automáticamente capturan:
- Llamadas al modelo LLM
- Ejecuciones de tools
- Tiempo de ejecución
- Tokens usados
- Errores y excepciones
- Contexto de sesión

---

## Instalación de Dependencias para Tracing

```bash
pip install -U openai agno opentelemetry-api opentelemetry-sdk openinference-instrumentation-agno
```

---

## Modos de Procesamiento (v2.3.5+)

AGNO soporta dos modos de procesamiento de traces:

### Batch Processing (Recomendado para Producción)

Batch processing colecta traces en memoria y los escribe en lotes. Más eficiente y recomendado para producción:

```python
from agno.db.sqlite import SqliteDb
from agno.tracing import setup_tracing

db = SqliteDb(db_file="tmp/traces.db")

setup_tracing(
    db=db,
    batch_processing=True,
    max_queue_size=2048,           # Máx traces en memoria
    max_export_batch_size=512,     # Traces por batch write
    schedule_delay_millis=5000,    # Exportar cada 5 segundos
)
```

**Pros:**
- Menor carga en la base de datos
- Mejor performance
- Mínimo impacto en ejecución del agente

**Contras:**
- Ligero delay antes de que aparezcan los traces (default 5 segundos)
- Traces en memoria si la aplicación crashea antes de exportar

### Simple Processing (Default)

Simple processing escribe cada trace inmediatamente:

```python
setup_tracing(
    db=db,
    batch_processing=False
)
```

**Pros:**
- Traces aparecen inmediatamente
- Sin buffering en memoria

**Contras:**
- Más escrituras a la base de datos
- Ligero overhead de performance

> **Tip:** Usa **batch processing** en producción y **simple processing** para desarrollo/debugging cuando necesitas visibilidad inmediata de traces.

---

## Funciones de Base de Datos para Traces

### db.get_trace()

Obtener un solo trace por identificador:

```python
# Obtener por trace_id
trace = db.get_trace(trace_id="abc123...")

# Obtener por run_id (retorna el match más reciente)
trace = db.get_trace(run_id=response.run_id)
```

**Parámetros:**

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `trace_id` | `Optional[str]` | Identificador único del trace |
| `run_id` | `Optional[str]` | Filtrar por run ID |

**Retorna:** `Trace` o `None`

### db.get_traces()

Obtener múltiples traces con filtrado y paginación:

```python
# Obtener traces recientes
traces, total_count = db.get_traces(limit=20)

# Filtrar por agente
traces, count = db.get_traces(agent_id=agent.id)

# Filtrar por rango de tiempo
from datetime import datetime, timedelta, timezone

now = datetime.now(timezone.utc)
traces, count = db.get_traces(
    start_time=now - timedelta(hours=1),
    end_time=now,
    limit=100
)
```

**Parámetros:**

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `run_id` | `Optional[str]` | `None` | Filtrar por run ID |
| `session_id` | `Optional[str]` | `None` | Filtrar por session ID |
| `user_id` | `Optional[str]` | `None` | Filtrar por user ID |
| `agent_id` | `Optional[str]` | `None` | Filtrar por agent ID |
| `team_id` | `Optional[str]` | `None` | Filtrar por team ID |
| `workflow_id` | `Optional[str]` | `None` | Filtrar por workflow ID |
| `status` | `Optional[str]` | `None` | Filtrar por status (`OK`, `ERROR`, `UNSET`) |
| `start_time` | `Optional[datetime]` | `None` | Filtrar traces después de este tiempo |
| `end_time` | `Optional[datetime]` | `None` | Filtrar traces antes de este tiempo |
| `limit` | `Optional[int]` | `20` | Máx traces a retornar |
| `page` | `Optional[int]` | `1` | Número de página para paginación |

**Retorna:** `tuple[List[Trace], int]` - (traces, total_count)

---

## Funciones de Spans

### db.get_span()

Obtener un solo span por ID:

```python
span = db.get_span(span_id="xyz789...")
if span:
    print(f"{span.name}: {span.duration_ms}ms")
```

**Parámetros:**

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `span_id` | `str` | Identificador único del span |

**Retorna:** `Span` o `None`

### db.get_spans()

Obtener múltiples spans para un trace o parent:

```python
# Obtener todos los spans en un trace
spans = db.get_spans(trace_id=trace.trace_id)

# Obtener spans hijos de un parent específico
children = db.get_spans(parent_span_id=root_span.span_id)
```

**Parámetros:**

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `trace_id` | `Optional[str]` | Filtrar por trace ID |
| `parent_span_id` | `Optional[str]` | Filtrar por parent span ID |

**Retorna:** `List[Span]`

> **Nota:** A diferencia de `get_traces()`, `get_spans()` retorna una lista sin count.

---

## Ejemplo: Analizando un Run

```python
from agno.db.sqlite import SqliteDb

db = SqliteDb(db_file="tmp/traces.db")

# Obtener trace para un run
trace = db.get_trace(run_id=response.run_id)

if trace:
    print(f"Trace: {trace.name} ({trace.duration_ms}ms)")

    # Obtener todos los spans
    spans = db.get_spans(trace_id=trace.trace_id)

    # Imprimir árbol de ejecución
    for span in sorted(spans, key=lambda s: s.start_time):
        indent = "  " if span.parent_span_id else ""
        print(f"{indent}- {span.name} ({span.duration_ms}ms)")
```

---

## Tracing para Workflows

```python
from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.workflow.condition import Condition
from agno.workflow.step import Step
from agno.workflow.types import StepInput
from agno.workflow.workflow import Workflow

# Configurar database
db = SqliteDb(db_file="tmp/traces.db")

# Definir agentes
researcher = Agent(
    name="Researcher",
    instructions="Research the given topic and provide detailed findings.",
    tools=[DuckDuckGoTools()],
)

summarizer = Agent(
    name="Summarizer",
    instructions="Create a clear summary of the research findings.",
)

fact_checker = Agent(
    name="Fact Checker",
    instructions="Verify facts and check for accuracy in the research.",
    tools=[DuckDuckGoTools()],
)

writer = Agent(
    name="Writer",
    instructions="Write a comprehensive article based on all available research.",
)

# Evaluador de condición
def needs_fact_checking(step_input: StepInput) -> bool:
    """Determine if the research contains claims that need fact-checking"""
    return True

# Steps del workflow
research_step = Step(
    name="research",
    description="Research the topic",
    agent=researcher,
)

summarize_step = Step(
    name="summarize",
    description="Summarize research findings",
    agent=summarizer,
)

fact_check_step = Step(
    name="fact_check",
    description="Verify facts and claims",
    agent=fact_checker,
)

write_article = Step(
    name="write_article",
    description="Write final article",
    agent=writer,
)

# Workflow lineal con condición
workflow = Workflow(
    name="Research Workflow",
    description="Research -> Summarize -> Condition(Fact Check) -> Write Article",
    db=db,  # Traces automáticos
    steps=[
        research_step,
        summarize_step,
        Condition(
            name="fact_check_condition",
            description="Check if fact-checking is needed",
            evaluator=needs_fact_checking,
            steps=[fact_check_step],
        ),
        write_article,
    ],
)

# Ejecutar - traces se capturan automáticamente
workflow.print_response("Write an article on AI agents")

# Consultar traces del workflow
traces, count = db.get_traces(workflow_id=workflow.id, limit=10)
print(f"\nFound {count} traces for workflow '{workflow.name}'")
for trace in traces:
    print(f"  - {workflow.name}: {trace.duration_ms}ms ({trace.status})")
```

---

## Múltiples Agentes con Database Compartida para Traces

```python
from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.openai import OpenAIChat
from agno.tracing import setup_tracing
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.hackernews import HackerNewsTools

# Cada agente tiene su propia database para sesiones/memoria
agent1_db = SqliteDb(db_file="tmp/agent1.db", id="agent1_db")
agent2_db = SqliteDb(db_file="tmp/agent2.db", id="agent2_db")

# Database dedicada para TODOS los traces (separada de databases de agentes)
tracing_db = SqliteDb(db_file="tmp/traces.db", id="traces_db")

# Habilitar tracing a la database dedicada
setup_tracing(
    db=tracing_db,
    batch_processing=True,
    max_queue_size=1024,
    max_export_batch_size=256,
)

# Agent 1: Especialista en HackerNews con su propia database
hackernews_agent = Agent(
    name="HackerNews Agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[HackerNewsTools()],
    instructions="You are a hacker news agent. Answer questions concisely.",
    markdown=True,
    db=agent1_db,  # Database propia del agente
)

# Agent 2: Especialista en web search con su propia database
search_agent = Agent(
    name="Web Search Agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[DuckDuckGoTools()],
    instructions="You are a web search agent. Answer questions concisely.",
    markdown=True,
    db=agent2_db,  # Database propia del agente
)

# Ambos agentes son traced a la misma tracing_db
hackernews_agent.run("What's trending on HackerNews?")
search_agent.run("Latest AI news")

# Consultar traces de ambos agentes desde un lugar
traces, count = tracing_db.get_traces(limit=20)
print(f"Found {count} traces across all agents")
```

---

## Custom Logging

Configurar logging personalizado para AGNO.

### Logger Personalizado

```python
import logging
from agno.agent import Agent
from agno.utils.log import configure_agno_logging, log_info

# Configurar logger personalizado
custom_logger = logging.getLogger("custom_logger")
handler = logging.StreamHandler()
formatter = logging.Formatter("[CUSTOM] %(levelname)s: %(message)s")
handler.setFormatter(formatter)
custom_logger.addHandler(handler)
custom_logger.setLevel(logging.INFO)
custom_logger.propagate = False

# Configurar AGNO para usar el logger
configure_agno_logging(custom_default_logger=custom_logger)

# Ahora todo el logging usa el logger personalizado
log_info("This is using our custom logger!")

agent = Agent()
agent.print_response("What is 2+2?")
```

### Logging a Archivo

```python
import logging
from pathlib import Path
from agno.utils.log import configure_agno_logging

custom_logger = logging.getLogger("file_logger")

# Asegurar que el directorio existe
log_file_path = Path("tmp/log.txt")
log_file_path.parent.mkdir(parents=True, exist_ok=True)

# FileHandler para escribir a archivo
handler = logging.FileHandler(log_file_path)
formatter = logging.Formatter("%(levelname)s: %(message)s")
handler.setFormatter(formatter)
custom_logger.addHandler(handler)
custom_logger.setLevel(logging.INFO)
custom_logger.propagate = False

configure_agno_logging(custom_default_logger=custom_logger)

# Logs van a tmp/log.txt
agent = Agent()
agent.print_response("Tell me a fun fact")
```

### Múltiples Loggers

```python
import logging
from agno.agent import Agent
from agno.team import Team
from agno.utils.log import configure_agno_logging

# Logger para agentes
agent_logger = logging.getLogger("agent_logger")
agent_handler = logging.FileHandler("agent.log")
agent_logger.addHandler(agent_handler)

# Logger para teams
team_logger = logging.getLogger("team_logger")
team_handler = logging.FileHandler("team.log")
team_logger.addHandler(team_handler)

# Configurar diferentes loggers
configure_agno_logging(
    custom_agent_logger=agent_logger,
    custom_team_logger=team_logger,
)
```

### Named Loggers

AGNO reconoce automáticamente estos nombres de logger:

| Logger Name | Uso |
|-------------|-----|
| `agno` | Logs de Agent |
| `agno-team` | Logs de Team |
| `agno-workflow` | Logs de Workflow |

```python
import logging

# Configurar named loggers ANTES de crear agentes/teams
logger_configs = [
    ("agno", "agent.log"),
    ("agno-team", "team.log"),
    ("agno-workflow", "workflow.log"),
]

for logger_name, log_file in logger_configs:
    logger = logging.getLogger(logger_name)
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(log_file)
    handler.setFormatter(logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    ))
    logger.addHandler(handler)
    logger.propagate = False

# AGNO detecta y usa estos loggers automáticamente
agent = Agent()
agent.print_response("Hello!")  # → agent.log
```

---

## Telemetry

Controlar qué datos de uso recopila AGNO.

### ¿Qué se Recopila?

> **Privacy First**: Nunca se recopilan datos sensibles (prompts, respuestas, datos de usuario, API keys). Todo es anónimo y agregado.

AGNO recopila métricas básicas de uso:
- **Agent runs**: Proveedores de modelo, tipos de DB, uso de features
- **Team runs**: Patrones de coordinación multi-agente
- **Workflow runs**: Patrones de orquestación
- **AgentOS launches**: Uso de plataforma

### Ejemplo de Payload

```json
{
    "session_id": "123",
    "run_id": "123",
    "sdk_version": "1.0.0",
    "type": "agent",
    "data": {
        "agent_id": "123",
        "db_type": "PostgresDb",
        "model_provider": "openai",
        "model_name": "OpenAIResponses",
        "model_id": "gpt-4o-mini",
        "has_tools": true,
        "has_memory": false,
        "has_reasoning": true,
        "has_knowledge": true
    }
}
```

### Deshabilitar Telemetry

**Variable de Entorno** (global):
```bash
export AGNO_TELEMETRY=false
```

**Por Instancia**:
```python
# Para un agente específico
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    telemetry=False
)

# Para un team específico
team = Team(
    members=[agent1, agent2],
    telemetry=False
)

# Para un workflow
workflow = Workflow(
    steps=[...],
    telemetry=False
)

# Para AgentOS
agentos = AgentOS(
    agents=[agent],
    telemetry=False
)
```

---

## AgentOps Integration

Integrar AGNO con AgentOps para observabilidad centralizada.

### Instalación

```bash
pip install agentops
export AGENTOPS_API_KEY=<your-api-key>
```

### Uso

```python
import agentops
from agno.agent import Agent
from agno.models.openai import OpenAIChat

# Inicializar AgentOps
agentops.init()

# Crear y ejecutar agente
agent = Agent(model=OpenAIChat(id="gpt-4o-mini"))
response = agent.run("Share a 2 sentence horror story")

print(response.content)
```

---

## LangSmith Integration

Integrar AGNO con LangSmith para tracing avanzado.

### Instalación

```bash
pip install openinference-instrumentation-agno opentelemetry-sdk opentelemetry-exporter-otlp
export LANGSMITH_API_KEY=<your-key>
export LANGSMITH_TRACING=true
export LANGSMITH_ENDPOINT=https://api.smith.langchain.com
export LANGSMITH_PROJECT=<your-project-name>
```

### Uso

```python
import os
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools
from openinference.instrumentation.agno import AgnoInstrumentor
from opentelemetry import trace as trace_api
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor

# Configurar endpoint y headers para LangSmith
endpoint = "https://api.smith.langchain.com/otel/v1/traces"
headers = {
    "x-api-key": os.getenv("LANGSMITH_API_KEY"),
    "Langsmith-Project": os.getenv("LANGSMITH_PROJECT"),
}

# Configurar tracer provider
tracer_provider = TracerProvider()
tracer_provider.add_span_processor(
    SimpleSpanProcessor(OTLPSpanExporter(endpoint=endpoint, headers=headers))
)
trace_api.set_tracer_provider(tracer_provider=tracer_provider)

# Instrumentar AGNO
AgnoInstrumentor().instrument()

# Crear agente
agent = Agent(
    name="Stock Market Agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[DuckDuckGoTools()],
    markdown=True,
    debug_mode=True,
)

# Usar el agente - traces van a LangSmith
agent.print_response("What is news on the stock market?")
```

---

## Debug Mode

Habilitar modo debug para más información:

```python
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    debug_mode=True,  # Habilitar debug
)
```

El modo debug muestra:
- Llamadas a tools
- Contexto del sistema
- Historial de mensajes
- Tokens usados
- Tiempos de ejecución

---

## Referencias

- [Trace Reference](https://docs.agno.com/reference/tracing/trace)
- [Span Reference](https://docs.agno.com/reference/tracing/span)
- [Cookbook Examples](https://github.com/agno-agi/agno/tree/main/cookbook/13_integrations/observability/trace_to_database.py)
