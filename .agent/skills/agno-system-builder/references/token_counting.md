# Token Counting

> Estima tokens para planificación de contexto y compresión basada en tokens.

**Estado:** Beta

Token counting ayuda a estimar el conteo de tokens del contexto para una ejecución de Agent. Se usa para features como compresión de contexto basada en tokens y optimización de memoria.

---

## ¿Qué se Cuenta?

El contexto puede incluir:

### Messages
- **Contenido del mensaje**: Incluye system message, user message, y contenido de respuesta del asistente
- **Argumentos y resultados de tool calls**
- **Contenido de reasoning opcional**
- **Bloques de contenido multimodal**

### Tools
- Las definiciones de tools pueden ser una parte significativa del conteo total de tokens, especialmente con schemas de parámetros grandes o descripciones largas

### Output Schema
- Si usas un Output Schema, el schema se incluye en el conteo de tokens

### Attachments Multimodales
- Imágenes, audio, video, y archivos adjuntos a mensajes se cuentan usando estimaciones conservadoras

> **Advertencia:** Los conteos de tokens son **estimaciones**. La facturación del proveedor y la tokenización exacta pueden diferir debido al comportamiento del modelo/proveedor, prompts ocultos/del sistema, y cómo se serializan internamente los tools/schemas.

---

## Dependencias Opcionales (Recomendadas)

Para mejores estimaciones locales de conteo de tokens, instala tokenizers:

```bash
pip install -U tiktoken tokenizers
```

| Librería | Uso |
|----------|-----|
| `tiktoken` | Usado cuando está disponible para tokenización estilo OpenAI |
| `tokenizers` | Usado para ciertos tokenizadores open-source cuando está disponible |

Si ninguno está disponible para el modelo dado, se usan estimaciones heurísticas.

---

## Ejemplo: Contar Tokens

```python
from pydantic import BaseModel
from agno.models.message import Message
from agno.models.openai import OpenAIChat


class Answer(BaseModel):
    answer: str


model = OpenAIChat(id="gpt-4o")

messages = [
    Message(role="system", content="You are a concise assistant."),
    Message(role="user", content="Summarize context compression in 2 sentences."),
]

# Definiciones de tools pueden pasarse como dicts estilo OpenAI
tools = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search the web for a query.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    }
]

# Contar tokens
tokens = model.count_tokens(messages=messages, tools=tools, output_schema=Answer)
print(f"Estimated tokens: {tokens}")
```

---

## Token Counting en Compresión de Contexto

Cuando configuras `compress_token_limit`, AGNO verifica el conteo estimado de tokens durante el run loop y activa la compresión cuando se alcanza el umbral.

Porque el conteo de tokens puede incluir **historial de mensajes**, **definiciones de tools**, y el **output schema/response format**, coincide más cercanamente con el tamaño "real" del request que contar solo el texto de mensajes.

```python
from agno.compression.manager import CompressionManager
from agno.models.openai import OpenAIChat

compression_manager = CompressionManager(
    model=OpenAIChat(id="gpt-4o-mini"),
    compress_token_limit=5000,  # Usa token counting para trigger
)
```

---

## Estimaciones Multimodales

AGNO usa estimaciones conservadoras para inputs multimodales para soportar planificación de contexto:

| Tipo | Método de Estimación |
|------|----------------------|
| **Imágenes** | Enfoque basado en tiles (conteo estilo vision) |
| **Audio** | Estimado usando tokens-por-segundo |
| **Video** | Estimado como frames contados similarmente a imágenes (con defaults conservadores si fps/dimensiones son desconocidos) |
| **Archivos** | Estimado basado en tipo/tamaño de archivo |

---

## Ejemplo Práctico: Monitorear Uso de Tokens

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.models.message import Message
from agno.tools.duckduckgo import DuckDuckGoTools

model = OpenAIChat(id="gpt-4o")

# Crear agente
agent = Agent(
    model=model,
    tools=[DuckDuckGoTools()],
)

# Simular mensajes
messages = [
    Message(role="system", content="You are a helpful research assistant."),
    Message(role="user", content="Find information about the latest AI developments."),
]

# Estimar tokens antes de ejecutar
estimated_tokens = model.count_tokens(
    messages=messages,
    tools=agent.get_tools(),  # Obtener definiciones de tools del agente
)

print(f"Estimated tokens before run: {estimated_tokens}")

# Ejecutar agente
response = agent.run("Find information about the latest AI developments")

# Los tokens reales se pueden ver en response.metrics si está disponible
```

---

## Conteo de Tokens por Proveedor

| Proveedor | Método | Precisión |
|-----------|--------|-----------|
| OpenAI | `tiktoken` | Alta (usando tokenizador oficial) |
| Anthropic | API endpoint | Exacta (endpoint dedicado) |
| Google | Estimación heurística | Aproximada |
| OpenRouter | Varía por modelo | Depende del modelo subyacente |
| Ollama | `tokenizers` o heurística | Aproximada |

> **Nota:** Para algunos proveedores como Claude podemos llamar el endpoint exacto y obtener un conteo exacto de tokens. Esto no está soportado para todos los proveedores aún.

---

## Notas Importantes

- Token counting está todavía en **Beta**
- Hacemos nuestro mejor esfuerzo para proporcionar una estimación pero no garantizamos 100% de precisión en todos los proveedores y modelos
- **No uses este conteo de tokens para calcular costos** - usa la facturación del proveedor
- Las estimaciones son útiles para:
  - Planificación de contexto
  - Triggers de compresión
  - Prevenir exceder límites de contexto
  - Optimización general

---

## Integración con Context Compression

Token counting trabaja junto con Context Compression:

```python
from agno.agent import Agent
from agno.compression.manager import CompressionManager
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools

# El CompressionManager usa token counting internamente
compression_manager = CompressionManager(
    model=OpenAIChat(id="gpt-4o-mini"),
    compress_token_limit=8000,  # Basado en token counting
)

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[DuckDuckGoTools()],
    compression_manager=compression_manager,
)

# Durante la ejecución, AGNO:
# 1. Cuenta tokens después de cada tool call
# 2. Cuando excede 8000, activa compresión
# 3. Resume resultados de tools anteriores
# 4. Continúa con contexto más pequeño
agent.print_response("Research OpenAI, Anthropic, Google, and Meta AI companies")
```

---

## Referencias

- [Context Compression](context_compression.md)
- [CompressionManager Reference](https://docs.agno.com/reference/compression/compression-manager)
