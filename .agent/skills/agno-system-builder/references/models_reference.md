# Referencia Completa de Modelos LLM para AGNO

Esta referencia documenta todos los modelos LLM soportados por AGNO y cómo configurarlos.

---

## 🔑 Configuración de API Keys

### Archivo .env

```bash
# OpenAI
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Anthropic (Claude)
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxx

# OpenRouter (acceso a múltiples proveedores)
OPENROUTER_API_KEY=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

# Google (Gemini directo)
GOOGLE_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxxx

# Groq
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxx

# Together AI
TOGETHER_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxx

# Mistral
MISTRAL_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxx
```

---

## 📦 OpenAI

### Instalación
```bash
pip install agno openai
```

### Uso Básico
```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    description="Agente con OpenAI"
)
```

### Modelos Disponibles

| Modelo | ID | Descripción | Contexto |
|--------|-------|-------------|----------|
| GPT-4o | `gpt-4o` | Más capaz, multimodal | 128K |
| GPT-4o Mini | `gpt-4o-mini` | Rápido y económico | 128K |
| GPT-4 Turbo | `gpt-4-turbo` | Balance rendimiento/costo | 128K |
| GPT-4 | `gpt-4` | Modelo estable | 8K |
| GPT-3.5 Turbo | `gpt-3.5-turbo` | Económico, rápido | 16K |
| o1 Preview | `o1-preview` | Razonamiento avanzado | 128K |
| o1 Mini | `o1-mini` | Razonamiento compacto | 128K |

### Configuración Avanzada
```python
from agno.models.openai import OpenAIChat

model = OpenAIChat(
    id="gpt-4o",
    temperature=0.7,        # Creatividad (0-2)
    max_tokens=4096,        # Máximo de tokens de salida
    top_p=0.9,              # Nucleus sampling
    frequency_penalty=0.0,  # Penalización por repetición
    presence_penalty=0.0,   # Penalización por presencia
)
```

---

## 🟣 Anthropic (Claude)

### Instalación
```bash
pip install agno anthropic
```

### Uso Básico
```python
from agno.agent import Agent
from agno.models.anthropic import Claude

agent = Agent(
    model=Claude(id="claude-sonnet-4-20250514"),
    description="Agente con Claude"
)
```

### Modelos Disponibles

| Modelo | ID | Descripción | Contexto |
|--------|-------|-------------|----------|
| Claude Sonnet 4 | `claude-sonnet-4-20250514` | Recomendado general | 200K |
| Claude 3.5 Sonnet | `claude-3-5-sonnet-20241022` | Muy capaz | 200K |
| Claude 3.5 Haiku | `claude-3-5-haiku-20241022` | Rápido | 200K |
| Claude 3 Opus | `claude-3-opus-20240229` | Máxima capacidad | 200K |
| Claude 3 Sonnet | `claude-3-sonnet-20240229` | Balance | 200K |
| Claude 3 Haiku | `claude-3-haiku-20240307` | Económico | 200K |

### Configuración Avanzada
```python
from agno.models.anthropic import Claude

model = Claude(
    id="claude-sonnet-4-20250514",
    temperature=0.7,
    max_tokens=4096,
)
```

---

## 🌐 OpenRouter (Multi-Proveedor)

OpenRouter proporciona acceso unificado a múltiples proveedores de LLM con una sola API key.

### Instalación
```bash
pip install agno openai  # OpenRouter usa el cliente de OpenAI
```

### Uso Básico
```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    description="Agente con Gemini vía OpenRouter"
)
```

### Modelos Populares en OpenRouter

#### Google Gemini
| Modelo | ID | Descripción |
|--------|-------|-------------|
| Gemini 2.5 Flash | `google/gemini-2.5-flash` | Rápido, económico |
| Gemini 3 Pro Preview | `google/gemini-3-pro-preview` | Más capaz |
| Gemini 2.0 Flash | `google/gemini-2.0-flash-001` | Estable |
| Gemini 1.5 Pro | `google/gemini-pro-1.5` | Contexto largo |

#### Meta Llama
| Modelo | ID | Descripción |
|--------|-------|-------------|
| Llama 3.3 70B | `meta-llama/llama-3.3-70b-instruct` | Muy capaz |
| Llama 3.1 405B | `meta-llama/llama-3.1-405b-instruct` | Máxima capacidad |
| Llama 3.1 70B | `meta-llama/llama-3.1-70b-instruct` | Balance |
| Llama 3.1 8B | `meta-llama/llama-3.1-8b-instruct` | Ligero |

#### Mistral
| Modelo | ID | Descripción |
|--------|-------|-------------|
| Mistral Large | `mistralai/mistral-large-latest` | Más capaz |
| Mistral Medium | `mistralai/mistral-medium` | Balance |
| Mixtral 8x22B | `mistralai/mixtral-8x22b-instruct` | MoE grande |
| Mixtral 8x7B | `mistralai/mixtral-8x7b-instruct` | MoE eficiente |

#### DeepSeek
| Modelo | ID | Descripción |
|--------|-------|-------------|
| DeepSeek V3 | `deepseek/deepseek-chat` | Chat general |
| DeepSeek Coder | `deepseek/deepseek-coder` | Especializado en código |
| DeepSeek R1 | `deepseek/deepseek-r1` | Razonamiento |

#### Qwen
| Modelo | ID | Descripción |
|--------|-------|-------------|
| Qwen 2.5 72B | `qwen/qwen-2.5-72b-instruct` | Muy capaz |
| Qwen 2.5 Coder | `qwen/qwen-2.5-coder-32b-instruct` | Código |

### Configuración Avanzada OpenRouter
```python
from agno.models.openrouter import OpenRouter

model = OpenRouter(
    id="google/gemini-2.5-flash",
    temperature=0.7,
    max_tokens=4096,
    # Headers opcionales
    app_name="mi-aplicacion",  # Aparece en dashboard de OpenRouter
)
```

---

## 🦙 Ollama (Modelos Locales)

### Instalación
```bash
# Instalar Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Descargar modelo
ollama pull llama3.2
ollama pull mistral
ollama pull codellama

# Instalar dependencia Python
pip install agno ollama
```

### Uso Básico
```python
from agno.agent import Agent
from agno.models.ollama import Ollama

agent = Agent(
    model=Ollama(id="llama3.2"),
    description="Agente con modelo local"
)
```

### Modelos Populares en Ollama

| Modelo | Comando Pull | Descripción | RAM Requerida |
|--------|--------------|-------------|---------------|
| Llama 3.2 3B | `ollama pull llama3.2` | Ligero | ~4GB |
| Llama 3.2 1B | `ollama pull llama3.2:1b` | Muy ligero | ~2GB |
| Llama 3.1 8B | `ollama pull llama3.1` | Balance | ~8GB |
| Mistral 7B | `ollama pull mistral` | Rápido | ~8GB |
| CodeLlama | `ollama pull codellama` | Código | ~8GB |
| Phi-3 | `ollama pull phi3` | Microsoft, ligero | ~4GB |
| Gemma 2 | `ollama pull gemma2` | Google | ~8GB |
| Qwen 2.5 | `ollama pull qwen2.5` | Alibaba | ~8GB |

### Configuración Avanzada Ollama
```python
from agno.models.ollama import Ollama

model = Ollama(
    id="llama3.2",
    host="http://localhost:11434",  # URL del servidor Ollama
    temperature=0.7,
    num_ctx=4096,  # Tamaño del contexto
)
```

---

## ⚡ Groq (Inferencia Ultra-Rápida)

### Instalación
```bash
pip install agno groq
```

### Uso Básico
```python
from agno.agent import Agent
from agno.models.groq import Groq

agent = Agent(
    model=Groq(id="llama-3.3-70b-versatile"),
    description="Agente ultra-rápido con Groq"
)
```

### Modelos Disponibles
| Modelo | ID | Descripción |
|--------|-------|-------------|
| Llama 3.3 70B | `llama-3.3-70b-versatile` | Más capaz |
| Llama 3.1 8B | `llama-3.1-8b-instant` | Muy rápido |
| Mixtral 8x7B | `mixtral-8x7b-32768` | MoE |
| Gemma 2 9B | `gemma2-9b-it` | Google |

---

## 🔧 Patrones de Selección de Modelo

### Por Caso de Uso

```python
# Chatbot general (económico)
model = OpenRouter(id="google/gemini-2.5-flash")

# Análisis complejo
model = OpenRouter(id="anthropic/claude-3.5-sonnet")

# Generación de código
model = OpenRouter(id="deepseek/deepseek-coder")

# Razonamiento matemático
model = OpenAIChat(id="o1-mini")

# Privacidad total (local)
model = Ollama(id="llama3.2")

# Velocidad extrema
model = Groq(id="llama-3.1-8b-instant")
```

### Fallback entre Modelos

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.models.ollama import Ollama

def create_agent_with_fallback():
    """Intenta OpenRouter, fallback a Ollama local."""
    try:
        return Agent(
            model=OpenRouter(id="google/gemini-2.5-flash"),
            description="Agente con fallback"
        )
    except Exception:
        print("⚠️ OpenRouter no disponible, usando modelo local")
        return Agent(
            model=Ollama(id="llama3.2"),
            description="Agente local"
        )
```

---

## 📊 Comparativa de Costos (Aproximado)

| Proveedor | Modelo | Input (1M tokens) | Output (1M tokens) |
|-----------|--------|-------------------|---------------------|
| OpenAI | gpt-4o-mini | $0.15 | $0.60 |
| OpenAI | gpt-4o | $2.50 | $10.00 |
| Anthropic | claude-3-haiku | $0.25 | $1.25 |
| Anthropic | claude-3.5-sonnet | $3.00 | $15.00 |
| OpenRouter | gemini-2.5-flash | $0.075 | $0.30 |
| OpenRouter | llama-3.3-70b | $0.35 | $0.40 |
| Groq | llama-3.1-8b | Gratis (límites) | Gratis |
| Ollama | Cualquiera | Gratis (local) | Gratis |

---

## 🔗 Enlaces Útiles

- [OpenRouter Models](https://openrouter.ai/models)
- [OpenAI Models](https://platform.openai.com/docs/models)
- [Anthropic Models](https://docs.anthropic.com/claude/docs/models-overview)
- [Ollama Library](https://ollama.ai/library)
- [Groq Console](https://console.groq.com/)
