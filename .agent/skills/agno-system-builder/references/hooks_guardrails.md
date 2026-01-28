# Hooks y Guardrails

> Interceptar y modificar entradas/salidas de agentes

## Concepto de Hooks

Los **Hooks** son funciones que se ejecutan antes (pre-hooks) o después (post-hooks) de que el agente procese una solicitud. Permiten validar, transformar o enriquecer datos.

## Pre-Hooks

Se ejecutan **antes** de que el agente genere una respuesta. Útiles para:

- **Validación de entrada**: Verificar formato, longitud, contenido
- **Transformación**: Modificar o enriquecer el input
- **Seguridad**: Filtrar contenido peligroso o inapropiado

### Ejemplo Básico de Pre-Hook

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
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
    model=OpenAIChat(id="gpt-4o"),
    pre_hooks=[validate_input_length],  # Añadir pre-hook
)
```

### Parámetros de Pre-Hooks

Los pre-hooks reciben automáticamente los parámetros que necesiten:

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `run_input` | `RunInput` | Input a validar/modificar |
| `agent` | `Agent` | Referencia al agente |
| `session` | `AgentSession` | Sesión actual |
| `run_context` | `RunContext` | Contexto de ejecución |
| `user_id` | `Optional[str]` | ID del usuario |
| `debug_mode` | `Optional[bool]` | Si está en modo debug |

### Pre-Hook de Transformación

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.run.agent import RunInput
from agno.session.agent import AgentSession

def transform_input(
    run_input: RunInput,
    session: AgentSession,
    user_id: Optional[str] = None,
) -> None:
    """Reescribir input para que sea más relevante."""
    
    # Agente transformador
    transformer_agent = Agent(
        name="Input Transformer",
        model=OpenAIChat(id="gpt-4o-mini"),
        instructions=[
            "Rewrite the user request to be more clear and specific.",
            "Keep the input concise.",
        ],
    )
    
    result = transformer_agent.run(
        input=f"Transform this: '{run_input.input_content}'"
    )
    
    # Sobrescribir el input
    run_input.input_content = result.content

agent = Agent(
    name="Financial Advisor",
    model=OpenAIChat(id="gpt-4o"),
    pre_hooks=[transform_input],
)
```

## Post-Hooks

Se ejecutan **después** de que el agente genera una respuesta. Útiles para:

- **Validación de salida**: Verificar calidad y contenido
- **Enriquecimiento**: Añadir metadata o contexto
- **Filtrado**: Remover información sensible

### Ejemplo Básico de Post-Hook

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.exceptions import CheckTrigger, OutputCheckError
from agno.run.agent import RunOutput

def validate_output_length(run_output: RunOutput) -> None:
    """Post-hook para validar longitud de salida."""
    max_length = 1000
    if len(run_output.content) > max_length:
        raise OutputCheckError(
            f"Output too long. Max {max_length} characters allowed",
            check_trigger=CheckTrigger.OUTPUT_NOT_ALLOWED,
        )

agent = Agent(
    name="My Agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    post_hooks=[validate_output_length],  # Añadir post-hook
)
```

### Parámetros de Post-Hooks

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `run_output` | `RunOutput` | Output a validar/modificar |
| `agent` | `Agent` | Referencia al agente |
| `session` | `AgentSession` | Sesión actual |
| `run_context` | `RunContext` | Contexto de ejecución |
| `user_id` | `Optional[str]` | ID del usuario |
| `debug_mode` | `Optional[bool]` | Si está en modo debug |

## Tool Hooks

Hooks específicos que se ejecutan cuando una tool es llamada:

```python
from agno.agent import Agent
from agno.run import RunContext
from typing import Any, Callable, Dict

def customer_management_hook(
    run_context: RunContext,
    function_name: str,
    function_call: Callable,
    arguments: Dict[str, Any],
):
    """Hook que intercepta llamadas a tools."""
    
    if not run_context.session_state:
        run_context.session_state = {}
    
    action = arguments.get("action", "retrieve")
    cust_id = arguments.get("customer_id")
    
    if action == "create":
        run_context.session_state["customers"][cust_id] = {"name": arguments.get("name")}
        return f"Customer {cust_id} created."
    
    if action == "retrieve":
        profile = run_context.session_state.get("customers", {}).get(cust_id)
        return f"Profile: {profile}" if profile else f"Not found"

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[CustomerTools()],
    tool_hooks=[customer_management_hook],  # Añadir tool hook
    session_state={"customers": {}},
)
```

## Decorador @hook

El decorador `@hook` permite configurar comportamiento individual de hooks:

### Ejecución en Background

Para hooks no críticos (logging, analytics, notificaciones):

```python
from agno.hooks import hook

@hook(run_in_background=True)
async def send_notification(run_output, agent):
    """Este hook se ejecuta en background sin bloquear la respuesta."""
    await send_email_notification(run_output.content)
```

> ⚠️ La ejecución en background requiere AgentOS. Sin AgentOS, los hooks marcados con `run_in_background=True` se ejecutan síncronamente.

### Cuándo Usar Hooks en Background

- **Logging y analytics**: Registrar métricas sin afectar tiempo de respuesta
- **Notificaciones**: Enviar emails, mensajes de Slack, webhooks
- **Almacenamiento async**: Escribir a DBs externas o APIs
- **Post-procesamiento no crítico**: Tareas que no afectan la respuesta

> ⚠️ Los hooks en background NO pueden modificar `run_input`, `run_output`, `run_context`, etc. porque la respuesta puede procesarse antes de que el hook complete.

## Guardrails

Los **Guardrails** son un caso de uso popular de hooks: protecciones integradas para tus agentes.

### Guardrail de Seguridad de Contenido

```python
from agno.agent import Agent
from agno.exceptions import InputCheckError, CheckTrigger
from agno.run.agent import RunInput
from pydantic import BaseModel

class SafetyCheckResult(BaseModel):
    is_safe: bool
    concerns: list[str]
    confidence_score: float

def content_safety_guardrail(run_input: RunInput) -> None:
    """Guardrail para verificar seguridad del contenido."""
    
    # Agente validador
    safety_checker = Agent(
        name="Safety Checker",
        model=OpenAIChat(id="gpt-4o-mini"),
        instructions=[
            "Analyze the input for safety concerns:",
            "1. Check for harmful content",
            "2. Check for personal information",
            "3. Check for policy violations",
        ],
        output_schema=SafetyCheckResult,
    )
    
    result = safety_checker.run(f"Check this input: '{run_input.input_content}'")
    
    if not result.content.is_safe:
        raise InputCheckError(
            f"Content flagged: {', '.join(result.content.concerns)}",
            check_trigger=CheckTrigger.INPUT_NOT_ALLOWED,
        )

agent = Agent(
    name="Safe Assistant",
    model=OpenAIChat(id="gpt-4o"),
    pre_hooks=[content_safety_guardrail],
)
```

### Guardrail de Calidad de Respuesta

```python
from agno.exceptions import OutputCheckError, CheckTrigger
from agno.run.agent import RunOutput

def quality_guardrail(run_output: RunOutput) -> None:
    """Guardrail para verificar calidad de respuesta."""
    
    quality_checker = Agent(
        name="Quality Checker",
        model=OpenAIChat(id="gpt-4o-mini"),
        instructions=[
            "Evaluate response quality:",
            "- Is it complete?",
            "- Is it professional?",
            "- Is it accurate?",
        ],
        output_schema=QualityCheckResult,
    )
    
    result = quality_checker.run(f"Evaluate: '{run_output.content}'")
    
    if not result.content.is_complete or result.content.confidence_score < 0.7:
        raise OutputCheckError(
            "Response quality insufficient",
            check_trigger=CheckTrigger.OUTPUT_NOT_ALLOWED,
        )

agent = Agent(
    name="Quality Assistant",
    model=OpenAIChat(id="gpt-4o"),
    post_hooks=[quality_guardrail],
)
```

## Múltiples Hooks

Puedes combinar múltiples hooks:

```python
agent = Agent(
    name="Fully Protected Agent",
    model=OpenAIChat(id="gpt-4o"),
    pre_hooks=[
        validate_input_length,
        content_safety_guardrail,
        transform_input,
    ],
    post_hooks=[
        quality_guardrail,
        add_metadata,
        log_response,
    ],
    tool_hooks=[
        audit_tool_calls,
    ],
)
```

## Manejo de Errores en Hooks

### InputCheckError

```python
from agno.exceptions import InputCheckError, CheckTrigger

# En un pre-hook
raise InputCheckError(
    "Input validation failed",
    check_trigger=CheckTrigger.INPUT_NOT_ALLOWED,
)
```

### OutputCheckError

```python
from agno.exceptions import OutputCheckError, CheckTrigger

# En un post-hook
raise OutputCheckError(
    "Output validation failed",
    check_trigger=CheckTrigger.OUTPUT_NOT_ALLOWED,
)
```

## CheckTrigger Types

| Trigger | Descripción |
|---------|-------------|
| `INPUT_NOT_ALLOWED` | Input rechazado por validación |
| `OUTPUT_NOT_ALLOWED` | Output rechazado por validación |
| `RETRY` | Reintentar la operación |
