# Dependencies

> Inyectar variables y contexto dinámico a tus agentes

## Concepto

**Dependencies** permiten inyectar variables en el contexto del agente. El parámetro `dependencies` acepta un diccionario con funciones o variables estáticas que se resuelven automáticamente antes de que el agente se ejecute.

## Casos de Uso

- Inyectar memorias personalizadas
- Añadir few-shot examples dinámicos
- Incluir documentos "retrieved"
- Proporcionar contexto del usuario
- Configuración dinámica

## Ejemplo Básico

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat

def get_user_context() -> str:
    """Función que se resuelve dinámicamente."""
    return "User prefers formal language and works in finance."

def get_current_date() -> str:
    """Obtener fecha actual."""
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d")

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    dependencies={
        "user_context": get_user_context,  # Función - se ejecuta cada run
        "current_date": get_current_date,
        "company_name": "ACME Corp",        # Valor estático
    },
    instructions=[
        "Today is {current_date}.",
        "User context: {user_context}",
        "You work for {company_name}.",
    ],
)

agent.print_response("Draft a formal email about Q4 results")
```

## Dependencies con DB

```python
from agno.agent import Agent
from agno.db.postgres import PostgresDb

db = PostgresDb(db_url="postgresql://...")

def get_user_preferences(user_id: str) -> dict:
    """Cargar preferencias del usuario desde DB."""
    # Consulta a la base de datos
    result = db.execute(
        "SELECT preferences FROM users WHERE id = ?", 
        [user_id]
    )
    return result.preferences

def get_recent_memories(user_id: str) -> list:
    """Cargar memorias recientes del usuario."""
    memories = db.get_memories(user_id=user_id, limit=5)
    return [m.content for m in memories]

agent = Agent(
    model=model,
    db=db,
    dependencies={
        "user_preferences": lambda: get_user_preferences(current_user_id),
        "recent_memories": lambda: get_recent_memories(current_user_id),
    },
    instructions=[
        "User preferences: {user_preferences}",
        "Recent memories: {recent_memories}",
    ],
)
```

## Few-Shot Examples Dinámicos

```python
from agno.agent import Agent
from agno.vectordb.lancedb import LanceDb

def get_similar_examples(query: str) -> str:
    """Buscar ejemplos similares en vector DB."""
    db = LanceDb(uri="examples_db")
    results = db.search(query, limit=3)
    
    examples = []
    for r in results:
        examples.append(f"Q: {r.question}\nA: {r.answer}")
    
    return "\n\n".join(examples)

agent = Agent(
    model=model,
    dependencies={
        "similar_examples": get_similar_examples,
    },
    instructions=[
        "Here are similar examples for reference:",
        "{similar_examples}",
    ],
)
```

## Dependencies con RunContext

```python
from agno.agent import Agent
from agno.run import RunContext

def get_session_data(run_context: RunContext) -> dict:
    """Acceder a datos de sesión vía run_context."""
    return {
        "session_id": run_context.session_id,
        "user_id": run_context.user_id,
        "turn_count": len(run_context.messages),
    }

agent = Agent(
    model=model,
    dependencies={
        "session_data": get_session_data,
    },
    instructions="Session info: {session_data}",
)
```

## Dependencies Asíncronas

```python
import asyncio
from agno.agent import Agent

async def fetch_external_data() -> str:
    """Dependency asíncrona."""
    async with aiohttp.ClientSession() as session:
        async with session.get("https://api.example.com/data") as response:
            data = await response.json()
            return data["relevant_info"]

agent = Agent(
    model=model,
    dependencies={
        "external_data": fetch_external_data,  # Se ejecuta con await
    },
    instructions="External data: {external_data}",
)

# Ejecutar agente async
await agent.arun("Process this with external data")
```

## Dependencies con Caché

```python
from functools import lru_cache
from agno.agent import Agent

@lru_cache(maxsize=100)
def get_cached_config(config_key: str) -> dict:
    """Config cacheada para evitar llamadas repetidas."""
    return fetch_config_from_remote(config_key)

agent = Agent(
    model=model,
    dependencies={
        "config": lambda: get_cached_config("main_config"),
    },
)
```

## Orden de Resolución

Las dependencies se resuelven en este orden:

1. **Variables estáticas** - Se usan directamente
2. **Funciones sin parámetros** - Se ejecutan
3. **Funciones con run_context** - Reciben el contexto
4. **Funciones async** - Se ejecutan con await

```python
dependencies={
    "static_value": "hello",                      # 1. Directo
    "dynamic_value": lambda: compute_something(), # 2. Función simple
    "context_value": get_from_context,            # 3. Con run_context
    "async_value": fetch_async_data,              # 4. Async
}
```

## Combinando Dependencies y Session State

```python
from agno.agent import Agent
from agno.db.sqlite import SqliteDb

def enrich_with_history(run_context: RunContext) -> str:
    """Añadir contexto histórico."""
    history = run_context.session_state.get("history", [])
    return f"Previous topics: {', '.join(history[-5:])}"

agent = Agent(
    model=model,
    db=SqliteDb(db_file="agent.db"),
    session_state={"history": []},
    dependencies={
        "history_context": enrich_with_history,
    },
    instructions="Historical context: {history_context}",
)
```

## Mejores Prácticas

1. **Mantén dependencies livianas** - No hagas operaciones pesadas
2. **Usa caché cuando sea apropiado** - Evita llamadas repetidas
3. **Maneja errores** - Las dependencies pueden fallar
4. **Documenta las dependencies** - Especialmente las dinámicas
5. **Separa preocupaciones** - Una dependency por responsabilidad

```python
# ✅ Bueno: Dependencies separadas y claras
dependencies={
    "user_name": get_user_name,
    "user_preferences": get_user_preferences,
    "recent_history": get_recent_history,
}

# ❌ Malo: Una dependency que hace todo
dependencies={
    "everything": get_all_user_data_and_history_and_config,
}
```
