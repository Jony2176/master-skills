# State Management Avanzado

> Gestión de estado persistente en agentes, equipos y workflows

## Conceptos Clave

**State** es la data que persiste a través de múltiples ejecuciones dentro de una sesión. Permite que agentes, equipos y workflows mantengan contexto y recuerden información.

## Cómo Funciona el State

1. **Initialize** - Definir `session_state` default al crear agentes/teams
2. **Access** - Tools acceden via `run_context.session_state`
3. **Update** - Modificaciones se persisten automáticamente en la DB
4. **Load** - Ejecuciones subsecuentes recuperan el state almacenado

## Session State Básico

```python
from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.run import RunContext

def add_item(run_context: RunContext, item: str) -> str:
    """Add an item to the shopping list."""
    run_context.session_state["shopping_list"].append(item)
    return f"Added {item}"

agent = Agent(
    db=SqliteDb(db_file="tmp/state.db"),
    session_state={"shopping_list": []},  # Estado default
    tools=[add_item],
    instructions="Shopping list: {shopping_list}",  # State en instructions
)

agent.print_response("Add milk and eggs")
print(agent.get_session_state())  # {'shopping_list': ['milk', 'eggs']}
```

## Agentic Session State

Permite al agente actualizar automáticamente el session state:

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.db.sqlite import SqliteDb

agent = Agent(
    db=SqliteDb(db_file="tmp/agents.db"),
    model=OpenAIChat(id="gpt-4o-mini"),
    session_state={"shopping_list": []},
    add_session_state_to_context=True,  # Requerido para que el agente vea el state
    enable_agentic_state=True,  # Agente puede modificar state directamente
)

agent.print_response("Add milk, eggs, and bread to the shopping list", stream=True)
print(f"Session state: {agent.get_session_state()}")
```

## Usar State en Instructions

Puedes referenciar variables del session_state en instructions usando `{key}`:

```python
agent = Agent(
    db=SqliteDb(db_file="tmp/agents.db"),
    model=OpenAIChat(id="gpt-4o-mini"),
    session_state={"user_name": "John", "age": 30},
    # NO usar f-string, usar {key} directamente
    instructions="Users name is {user_name} and age is {age}",
    markdown=True,
)

agent.print_response("What is my name?", stream=True)
```

## Cambiar State por Run

Puedes pasar `session_state` a `agent.run()` para establecer el state de esa sesión:

```python
agent = Agent(
    db=SqliteDb(db_file="tmp/agents.db"),
    model=OpenAIChat(id="gpt-4o-mini"),
    instructions="Users name is {user_name}",
)

# Establece state para la sesión "user_1_session_1"
agent.print_response(
    "What is my name?", 
    session_id="user_1_session_1", 
    user_id="user_1", 
    session_state={"user_name": "John"}
)

# Carga el state existente de esa sesión
agent.print_response(
    "How old am I?", 
    session_id="user_1_session_1", 
    user_id="user_1"
)
```

## Sobrescribir State en DB

Por defecto, el nuevo `session_state` se fusiona con el existente. Para sobrescribir completamente:

```python
agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    db=SqliteDb(db_file="tmp/agents.db"),
    markdown=True,
    session_state={},
    add_session_state_to_context=True,
    overwrite_db_session_state=True,  # Sobrescribir en lugar de fusionar
)

# Primera ejecución: guarda shopping_list
agent.print_response(
    "Can you tell me what's in your session_state?",
    session_state={"shopping_list": ["Potatoes"]},
    stream=True,
)

# Segunda ejecución: sobrescribe completamente con secret_number
agent.print_response(
    "Can you tell me what is in your session_state?",
    session_state={"secret_number": 43},
    stream=True,
)
```

## Team State

El session_state se comparte entre miembros de un Team:

```python
from agno.team import Team
from agno.db.sqlite import SqliteDb

db = SqliteDb(db_file="tmp/team.db")

team = Team(
    name="SalesTeam",
    mode="coordinate",
    db=db,
    session_state={"leads": [], "deals_closed": 0},
    members=[researcher, analyst, closer],
)

# Cada miembro puede acceder y modificar el state compartido
team.print_response("Find leads for enterprise software", stream=True)
```

## Workflow State

En workflows, el state fluye entre pasos:

```python
from agno.workflow import Workflow
from agno.workflow.step import Step

class ProcessingWorkflow(Workflow):
    def __init__(self):
        super().__init__(
            session_state={"processed_items": [], "errors": []},
        )
    
    @step
    async def process_step(self, context):
        # Acceder y modificar state
        context.session_state["processed_items"].append(item)
        return {"status": "success"}
```

## Parámetros Relacionados con State

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `session_state` | `dict` | `None` | Estado inicial de la sesión |
| `add_session_state_to_context` | `bool` | `False` | Añadir state al contexto del LLM |
| `enable_agentic_state` | `bool` | `False` | Permitir al agente modificar state |
| `overwrite_db_session_state` | `bool` | `False` | Sobrescribir state en lugar de fusionar |

## Statelessness del Agente

Los agentes en AGNO no mantienen estado en memoria directamente en el objeto `Agent`. En su lugar:

- `session.get_session_state(session_id=session_id)` recupera el state de la DB
- `session_state` en Agent define el estado **default** para nuevas sesiones
- El state de trabajo se gestiona por run y se persiste por sesión
- La instancia del agente no se modifica durante las ejecuciones

## Persistir State en la DB

Para persistir state entre sesiones, configura el parámetro `db`:

```python
from agno.db.sqlite import SqliteDb
from agno.db.postgres import PostgresDb

# SQLite para desarrollo
db = SqliteDb(db_file="tmp/agents.db")

# PostgreSQL para producción
db = PostgresDb(db_url="postgresql://user:pass@localhost:5432/mydb")

agent = Agent(
    model=model,
    db=db,
    session_state={"preferences": {}},
    add_history_to_context=True,
)
```
