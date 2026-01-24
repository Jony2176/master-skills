# Context Compression

> Comprime resultados de tool calls para ahorrar espacio de contexto preservando información crítica.

**Versión:** v2.2.3+

## El Problema: Resultados Verbose de Tools

Sin compresión, los resultados de tools consumen rápidamente tu ventana de contexto:

| Componente | Tokens Acumulados | Notas |
|------------|-------------------|-------|
| System Prompt | 1,200 tokens | |
| User Message | 1,300 tokens | |
| LLM Response | 1,500 tokens | |
| Tool Call 1 | 2,500 tokens | |
| Tool Call 2 | 5,700 tokens | 2,500 + 3,200 nuevos |
| Tool Call 3 | 8,500 tokens | 5,700 + 2,800 nuevos |
| Tool Call 4 | 12,000 tokens | 8,500 + 3,500 nuevos |

Esto rápidamente se vuelve costoso y alcanza límites de contexto en workflows complejos.

---

## La Solución: Compresión Automática

Context compression resume los resultados de tools después de un umbral:

```
Tool Call 1: 2,500 tokens
Tool Call 2: 5,700 tokens
Tool Call 3: 8,500 tokens
[Compresión activada]
Tool Call 4: 1,300 tokens (800 comprimidos + 500 nuevos)
```

**Beneficios:**
- Reducción dramática de costos de tokens
- Mantenerse dentro de límites de contexto
- Preservar hechos y datos críticos
- Compresión automática

---

## Cómo Funciona

1. **Habilitar Compresión**: Configura `compress_tool_results=True` en tu agente o team
2. **Umbral Alcanzado**: Después de alcanzar el umbral, se activa la compresión
3. **Resumen Inteligente**: El modelo de compresión preserva hechos clave (números, fechas, entidades, URLs) mientras elimina boilerplate y redundancia
4. **Loop LLM Continúa**: Los resultados comprimidos se usan en las siguientes ejecuciones

> **Nota:** Cuando usas `arun` en `Agent` o `Team`, la compresión se maneja asincrónicamente y los resultados se resumen concurrentemente.

---

## Habilitar Compresión

### Compresión Básica

Activa `compress_tool_results=True` para comprimir automáticamente. Viene con un umbral por defecto de 3 tool calls.

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[DuckDuckGoTools()],
    compress_tool_results=True,  # Habilitar compresión
)

agent.print_response("Research each of the following topics: AI, Crypto, Web3, and Blockchain")
```

### Compresión en Teams

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.team import Team
from agno.tools.duckduckgo import DuckDuckGoTools

web_agent = Agent(
    name="Web Researcher",
    tools=[DuckDuckGoTools()],
)

team = Team(
    model=OpenAIChat(id="gpt-4o"),
    members=[web_agent],
    compress_tool_results=True,  # Compresión a nivel de team
)

team.print_response("Research each of the following topics: AI, Crypto, Web3, and Blockchain")
```

> **Tip:** También puedes habilitar `compress_tool_results=True` en miembros individuales del team para comprimir sus resultados independientemente.

---

## Compresión Personalizada

Proporciona un `CompressionManager` para personalizar el comportamiento:

```python
from agno.agent import Agent
from agno.compression.manager import CompressionManager
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools

compression_manager = CompressionManager(
    model=OpenAIChat(id="gpt-4o-mini"),  # Usar modelo más rápido para compresión
    compress_tool_results_limit=2,        # Comprimir después de 2 tool calls (default: 3)
    compress_tool_call_instructions="Your custom compression prompt here...",
)

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[DuckDuckGoTools()],
    compression_manager=compression_manager,
)

agent.print_response("Find recent funding rounds for AI startups")
```

> **Tip:** Usa un modelo más rápido y barato como `gpt-4o-mini` para compresión para reducir latencia y costo mientras usas un modelo más capaz como modelo principal del agente.

---

## Triggers de Compresión

El `CompressionManager` soporta dos tipos de umbrales:

| Modo | Parámetro | Caso de Uso |
|------|-----------|-------------|
| **Count-Based** | `compress_tool_results_limit` | Patrones predecibles de tool calls. Se activa después de N resultados sin comprimir. |
| **Token-Based** | `compress_token_limit` | Tamaños variables de resultados o límites estrictos de contexto. Se activa cuando el contexto excede un umbral de tokens. |

> **Nota:** Si ningún umbral está configurado, `compress_tool_results_limit` tiene valor por defecto de `3`.

### Compresión Basada en Tools

Usa `compress_tool_results_limit` cuando tienes patrones predecibles de tool calls:

```python
compression_manager = CompressionManager(
    model=OpenAIChat(id="gpt-4o-mini"),
    compress_tool_results_limit=2,  # Comprimir después de 2 tool calls
)
```

### Compresión Basada en Tokens

Usa `compress_token_limit` cuando necesitas control preciso sobre el tamaño del contexto:

```python
from agno.agent import Agent
from agno.compression.manager import CompressionManager
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools

compression_manager = CompressionManager(
    model=OpenAIChat(id="gpt-4o-mini"),
    compress_tool_results=True,
    compress_token_limit=5000,  # Comprimir cuando contexto exceda 5000 tokens
)

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[DuckDuckGoTools()],
    compression_manager=compression_manager,
)

agent.print_response("Research AI companies: OpenAI, Anthropic, Google DeepMind, Meta AI")
```

> **Info:** El conteo de tokens incluye mensajes, definiciones de tools, y output schemas. Ver `token_counting.md` para detalles.

---

## Cuándo Usar Context Compression

**Perfecto para:**
- Agentes con tools que retornan resultados verbose (web search, APIs)
- Workflows multi-step con muchos tool calls
- Sesiones de larga duración donde el contexto se acumula
- Sistemas de producción donde el costo importa

**No tan necesario para:**
- Agentes simples con pocas tool calls
- Tools que retornan respuestas cortas
- Sesiones de una sola interacción

---

## Parámetros de CompressionManager

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `model` | `Model` | Requerido | Modelo LLM para realizar la compresión |
| `compress_tool_results` | `bool` | `False` | Habilitar compresión de resultados |
| `compress_tool_results_limit` | `int` | `3` | Número de tool calls antes de comprimir |
| `compress_token_limit` | `int` | `None` | Límite de tokens para trigger |
| `compress_tool_call_instructions` | `str` | `None` | Prompt personalizado para compresión |

---

## Ejemplo Completo: Team con Compresión

```python
from agno.agent import Agent
from agno.compression.manager import CompressionManager
from agno.models.openai import OpenAIChat
from agno.team import Team
from agno.tools.duckduckgo import DuckDuckGoTools

# Configurar compresión personalizada
compression_manager = CompressionManager(
    model=OpenAIChat(id="gpt-4o-mini"),
    compress_tool_results=True,
    compress_token_limit=5000,
)

# Agente de investigación
web_agent = Agent(
    name="Web Researcher",
    tools=[DuckDuckGoTools()],
)

# Team con compresión
team = Team(
    model=OpenAIChat(id="gpt-4o"),
    members=[web_agent],
    compression_manager=compression_manager,
    instructions="Research thoroughly and provide comprehensive analysis",
)

# Ejecutar - compresión es automática
team.print_response("Research AI companies: OpenAI, Anthropic, Google DeepMind, Meta AI")
```

---

## Referencias

- [CompressionManager Reference](https://docs.agno.com/reference/compression/compression-manager)
- [Agent Reference](https://docs.agno.com/reference/agents/agent)
- [Team Reference](https://docs.agno.com/reference/teams/team)
- [Cookbook Examples](https://github.com/agno-agi/agno/tree/main/cookbook/03_agents/context_compression)
