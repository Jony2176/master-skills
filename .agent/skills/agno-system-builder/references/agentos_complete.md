# AgentOS - Referencia Completa

## Configuración Básica

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.os import AgentOS

# Crear agente
agent = Agent(
    name="my-agent",
    model=OpenRouter(id="google/gemini-2.5-flash"),
    description="Agente de ejemplo",
    markdown=True,
)

# Configurar AgentOS
agent_os = AgentOS(
    id="my-agent-os",
    description="Mi AgentOS de producción",
    agents=[agent],
)

# Obtener app FastAPI
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="main:app", reload=True)
```

---

## RBAC con JWT (Autenticación)

AgentOS usa Role-Based Access Control (RBAC) con tokens JWT para seguridad.

### Estructura del Token JWT

```json
{
  "sub": "user_123",
  "iat": 1699999999,
  "exp": 1700003599,
  "aud": "my-agent-os",
  "scopes": ["agent:run", "knowledge:read"]
}
```

### Claims Requeridos

| Claim    | Descripción |
|----------|-------------|
| `sub`    | ID del usuario |
| `aud`    | DEBE coincidir con el `id` de AgentOS |
| `scopes` | Array de permisos |
| `exp`    | Tiempo de expiración |

### Scopes Disponibles

| Scope | Descripción |
|-------|-------------|
| `agent_os:admin` | Acceso administrativo completo |
| `agent:run` | Ejecutar agentes |
| `agent:read` | Leer información de agentes |
| `team:run` | Ejecutar teams |
| `team:read` | Leer información de teams |
| `workflow:run` | Ejecutar workflows |
| `workflow:read` | Leer información de workflows |
| `knowledge:read` | Leer knowledge base |
| `knowledge:write` | Modificar knowledge base |
| `memory:read` | Leer memorias |
| `memory:write` | Modificar memorias |
| `session:read` | Leer sesiones |
| `session:write` | Modificar sesiones |

### Habilitar RBAC

```python
agent_os = AgentOS(
    id="my-agent-os",
    agents=[agent],
    rbac_enabled=True,
    jwt_secret="your-secret-key",  # O usar variable de entorno
)
```

### Headers de Request

```bash
curl -X POST http://localhost:7777/agents/my-agent/runs \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIs..." \
  -H "Content-Type: application/json" \
  -d '{"message": "Hola"}'
```

### Errores de Autenticación

| Código | Causa |
|--------|-------|
| `401 Unauthorized` | Token JWT faltante o inválido |
| `401 Unauthorized` | Audience incorrecto (no coincide con AgentOS ID) |
| `403 Forbidden` | Scopes insuficientes |

---

## API Endpoints

### Ejecutar Agente

```bash
POST /agents/{agent_id}/runs
```

**Body:**
```json
{
  "message": "Tu mensaje aquí",
  "stream": true,
  "session_id": "optional-session-id",
  "user_id": "optional-user-id"
}
```

### Ejecutar Team

```bash
POST /teams/{team_id}/runs
```

### Ejecutar Workflow

```bash
POST /workflows/{workflow_id}/runs
```

### Pasar Dependencias

```python
from agno.os import AgentOS

# Agente con dependencias
agent = Agent(
    name="agent-with-deps",
    model=model,
    dependencies=["api_key", "user_context"],
)

agent_os = AgentOS(
    agents=[agent],
)
```

**Request con dependencias:**
```json
{
  "message": "Hola",
  "dependencies": {
    "api_key": "sk-xxx",
    "user_context": {"name": "John", "plan": "premium"}
  }
}
```

### Output Schema

```json
{
  "message": "Extrae los datos del usuario",
  "output_schema": {
    "type": "object",
    "properties": {
      "name": {"type": "string"},
      "email": {"type": "string"}
    },
    "required": ["name", "email"]
  }
}
```

### Cancelar Ejecución

```bash
POST /agents/{agent_id}/runs/{run_id}/cancel
POST /teams/{team_id}/runs/{run_id}/cancel
POST /workflows/{workflow_id}/runs/{run_id}/cancel
```

---

## Background Hooks

### Por Agente

```python
from agno.hooks import hook

@hook(run_in_background=True)
async def send_notification(run_output, agent):
    await notify_slack(run_output.content)

agent = Agent(
    model=model,
    post_hooks=[send_notification],
)
```

### Global en AgentOS

```python
agent_os = AgentOS(
    agents=[agent],
    teams=[team],
    workflows=[workflow],
    run_hooks_in_background=True,  # Todos los hooks en background
)
```

**Efectos de `run_hooks_in_background=True`:**
- Todos los agentes y sus hooks
- Todos los teams y sus agentes miembros
- Todos los workflows y los agentes/teams en sus steps

**Consideraciones:**
- Los hooks en background NO pueden modificar request/response
- Los errores en hooks no afectan la respuesta
- Ideal para: logging, analytics, notificaciones

---

## AgentOS Client

### Instalación

```bash
pip install agno
```

### Conectar al AgentOS

```python
from agno.os.client import AgentOSClient

client = AgentOSClient(
    base_url="http://localhost:7777",
    api_key="your-jwt-token",  # Opcional si RBAC está habilitado
)
```

### Ejecutar Agente (Streaming)

```python
async for chunk in client.run_agent(
    agent_id="my-agent",
    message="Hola, ¿cómo estás?",
    stream=True,
):
    print(chunk.content, end="")
```

### Ejecutar Agente (Sin Streaming)

```python
response = await client.run_agent(
    agent_id="my-agent",
    message="Resume este documento",
    stream=False,
)
print(response.content)
```

### Ejecutar Team

```python
async for chunk in client.run_team(
    team_id="research-team",
    message="Investiga sobre IA",
    stream=True,
):
    print(chunk.content, end="")
```

### Ejecutar Workflow

```python
response = await client.run_workflow(
    workflow_id="content-pipeline",
    inputs={"topic": "Machine Learning"},
)
```

### Buscar en Knowledge

```python
results = await client.search_knowledge(
    knowledge_id="my-kb",
    query="¿Qué es Python?",
    top_k=5,
)

for doc in results:
    print(doc.content)
```

### Operaciones de Memoria

```python
# Listar memorias
memories = await client.list_memories(user_id="user_123")

# Crear memoria
await client.create_memory(
    user_id="user_123",
    memory="El usuario prefiere respuestas cortas",
    topics=["preferences"],
)

# Eliminar memoria
await client.delete_memory(memory_id="mem_xxx")
```

---

## Custom FastAPI App

### Integrar con App Existente

```python
from fastapi import FastAPI
from agno.os import AgentOS

# Tu app FastAPI existente
custom_app = FastAPI(title="Mi API")

@custom_app.get("/health")
def health():
    return {"status": "healthy"}

@custom_app.get("/custom-endpoint")
def custom():
    return {"data": "custom response"}

# Crear AgentOS
agent_os = AgentOS(
    agents=[agent],
    base_app=custom_app,  # Integrar con tu app
)

app = agent_os.get_app()
```

### Manejar Conflictos de Rutas

```python
agent_os = AgentOS(
    agents=[agent],
    base_app=custom_app,
    on_route_conflict="preserve_base_app",  # Tu app tiene prioridad
)
```

**Opciones:**
- `preserve_base_app`: Rutas de tu app tienen prioridad
- `preserve_agent_os`: Rutas de AgentOS tienen prioridad (default)

---

## Configuración YAML

```yaml
# config.yaml
id: my-agent-os
description: Production AgentOS

agents:
  - name: assistant
    model: google/gemini-2.5-flash
    description: General assistant

knowledge:
  display_name: "Knowledge Base"
  
memory:
  display_name: "User Memory Store"
  
chat:
  display_name: "AI Chat"
  
sessions:
  display_name: "Sessions"
```

---

## Errores Comunes

| Error | Causa | Solución |
|-------|-------|----------|
| `401 Unauthorized` | Token JWT inválido | Verificar token y audience |
| `404 Not Found` | Agent/Team/Workflow no existe | Verificar ID en AgentOS |
| `422 Unprocessable Entity` | Payload inválido | Verificar schema del request |
| `500 Internal Server Error` | Error en el agente | Revisar logs del servidor |

---

## Checklist de Deployment

1. ✅ Configurar `OPENROUTER_API_KEY` o credenciales del modelo
2. ✅ Habilitar RBAC en producción
3. ✅ Configurar JWT secret seguro
4. ✅ Configurar CORS si es necesario
5. ✅ Configurar logging
6. ✅ Deshabilitar `reload=True` en producción
7. ✅ Si usas MCPTools, NO usar `reload=True`
8. ✅ Configurar health checks
9. ✅ Configurar rate limiting si es necesario
