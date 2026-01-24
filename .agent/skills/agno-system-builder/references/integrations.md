# Integraciones de Plataformas

> Desplegar agentes en Discord, WhatsApp, Telegram, Slack y FastAPI

## Discord Bot

Host agentes como Discord Bots usando discord.py.

### Instalación

```bash
pip install agno discord.py
export DISCORD_BOT_TOKEN="your-discord-bot-token"
```

### Ejemplo Básico

```python
from agno.agent import Agent
from agno.integrations.discord import DiscordClient
from agno.models.openai import OpenAIChat

basic_agent = Agent(
    name="Basic Agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    add_history_to_context=True,
    num_history_runs=3,
    add_datetime_to_context=True,
)

discord_agent = DiscordClient(basic_agent)
if __name__ == "__main__":
    discord_agent.serve()
```

### Agente con Media

```python
from agno.agent import Agent
from agno.integrations.discord import DiscordClient
from agno.models.google import Gemini

media_agent = Agent(
    name="Media Agent",
    model=Gemini(id="gemini-2.0-flash"),
    description="A Media processing agent",
    instructions="Analyze images, audios and videos sent by the user",
    add_history_to_context=True,
    num_history_runs=3,
    markdown=True,
)

discord_agent = DiscordClient(media_agent)
if __name__ == "__main__":
    discord_agent.serve()
```

### Agente con User Memory

```python
from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.integrations.discord import DiscordClient
from agno.models.google import Gemini
from agno.tools.duckduckgo import DuckDuckGoTools

db = SqliteDb(db_file="tmp/discord_client.db")

personal_agent = Agent(
    name="Personal Agent",
    model=Gemini(id="gemini-2.0-flash"),
    tools=[DuckDuckGoTools()],
    add_history_to_context=True,
    num_history_runs=3,
    markdown=True,
    db=db,
    enable_agentic_memory=True,
    instructions="""
        You are a personal AI friend. First introduce yourself and ask for their name,
        then ask about themselves, their hobbies, what they like to do.
    """,
)

discord_agent = DiscordClient(personal_agent)
if __name__ == "__main__":
    discord_agent.serve()
```

### Características de Discord

| Feature | Descripción |
|---------|-------------|
| Automatic Thread Creation | Crea threads para cada conversación |
| Media Support | Images, Videos, Audio, Files |
| Message Splitting | Divide mensajes >1500 caracteres |
| Reasoning Display | Muestra reasoning en itálicas |

### Parámetros de DiscordClient

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `agent` | `Optional[Agent]` | `None` | Instancia de Agent |
| `team` | `Optional[Team]` | `None` | Instancia de Team |

*Proveer `agent` o `team`, no ambos.*

---

## WhatsApp (Evolution API)

Host agentes en WhatsApp usando Evolution API.

### Instalación

```bash
pip install agno httpx
export EVOLUTION_API_URL="https://your-evolution-instance.com"
export EVOLUTION_API_KEY="your-api-key"
export WHATSAPP_INSTANCE_NAME="my-instance"
```

### Ejemplo Básico

```python
from agno.agent import Agent
from agno.integrations.whatsapp import WhatsAppClient
from agno.models.openai import OpenAIChat

agent = Agent(
    name="WhatsApp Bot",
    model=OpenAIChat(id="gpt-4o-mini"),
    add_history_to_context=True,
    num_history_runs=5,
)

whatsapp_client = WhatsAppClient(agent=agent)

if __name__ == "__main__":
    whatsapp_client.serve()
```

### Enviar Mensajes

```python
# Enviar mensaje de texto
whatsapp_client.send_text(
    to="5511999999999",  # Número con código de país
    text="Hola desde AGNO!"
)

# Enviar imagen
whatsapp_client.send_media(
    to="5511999999999",
    media_type="image",
    url="https://example.com/image.jpg",
    caption="Una imagen de ejemplo"
)
```

### Webhook Handler

```python
from fastapi import FastAPI, Request
from agno.integrations.whatsapp import WhatsAppClient

app = FastAPI()
whatsapp_client = WhatsAppClient(agent=agent)

@app.post("/webhook/whatsapp")
async def webhook_handler(request: Request):
    data = await request.json()
    return await whatsapp_client.handle_webhook(data)
```

---

## Telegram

Host agentes como Telegram Bots.

### Instalación

```bash
pip install agno python-telegram-bot
export TELEGRAM_BOT_TOKEN="your-telegram-bot-token"
```

### Ejemplo Básico

```python
from agno.agent import Agent
from agno.integrations.telegram import TelegramClient
from agno.models.openai import OpenAIChat

agent = Agent(
    name="Telegram Bot",
    model=OpenAIChat(id="gpt-4o-mini"),
    add_history_to_context=True,
    markdown=True,
)

telegram_client = TelegramClient(agent=agent)

if __name__ == "__main__":
    telegram_client.serve()
```

### Características de Telegram

| Feature | Descripción |
|---------|-------------|
| Inline Keyboards | Botones interactivos |
| Media Support | Fotos, Videos, Audio, Documents |
| Reply Markup | Respuestas formateadas |
| Group Chat Support | Funciona en grupos |

---

## Slack

Host agentes como Slack Apps.

### Instalación

```bash
pip install agno slack-sdk slack-bolt
export SLACK_BOT_TOKEN="xoxb-your-bot-token"
export SLACK_SIGNING_SECRET="your-signing-secret"
export SLACK_APP_TOKEN="xapp-your-app-token"  # Para Socket Mode
```

### Ejemplo Básico

```python
from agno.agent import Agent
from agno.integrations.slack import SlackClient
from agno.models.openai import OpenAIChat

agent = Agent(
    name="Slack Bot",
    model=OpenAIChat(id="gpt-4o-mini"),
    add_history_to_context=True,
    num_history_runs=5,
)

slack_client = SlackClient(agent=agent)

if __name__ == "__main__":
    slack_client.serve()  # Socket Mode
```

### Modos de Deployment

**Socket Mode** (desarrollo):
```python
slack_client.serve()  # Usa WebSocket
```

**HTTP Mode** (producción):
```python
from fastapi import FastAPI
app = FastAPI()

@app.post("/slack/events")
async def slack_events(request: Request):
    return await slack_client.handle_event(request)

@app.post("/slack/actions")
async def slack_actions(request: Request):
    return await slack_client.handle_action(request)
```

### Características de Slack

| Feature | Descripción |
|---------|-------------|
| Thread Support | Respuestas en hilos |
| Block Kit | UI rica con blocks |
| Slash Commands | Comandos personalizados |
| App Mentions | @mentions del bot |
| Direct Messages | Mensajes privados |

---

## FastAPI

Exponer agentes como APIs REST.

### Ejemplo Básico

```python
from fastapi import FastAPI
from agno.agent import Agent
from agno.models.openai import OpenAIChat

app = FastAPI()

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    add_history_to_context=True,
)

@app.post("/chat")
async def chat(request: ChatRequest):
    response = await agent.arun(
        input=request.message,
        session_id=request.session_id,
        user_id=request.user_id,
    )
    return {"response": response.content}

@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    from fastapi.responses import StreamingResponse
    
    async def generate():
        async for chunk in agent.arun_stream(request.message):
            yield f"data: {chunk}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")
```

### Con AgentOS

AgentOS proporciona una API REST automática para tus agentes:

```python
from agno.agentos import AgentOS
from agno.agent import Agent

agent = Agent(
    name="My Assistant",
    model=OpenAIChat(id="gpt-4o"),
)

# AgentOS expone automáticamente endpoints
agentos = AgentOS(agents=[agent])
agentos.serve(port=7777)
```

Endpoints disponibles:
- `POST /v1/chat` - Chat simple
- `POST /v1/chat/stream` - Chat con streaming
- `GET /v1/agents` - Listar agentes
- `GET /v1/sessions/{session_id}` - Obtener sesión

---

## Configuración Multi-Plataforma

Puedes exponer el mismo agente en múltiples plataformas:

```python
from agno.agent import Agent
from agno.db.postgres import PostgresDb
from agno.models.openai import OpenAIChat
from agno.integrations.discord import DiscordClient
from agno.integrations.telegram import TelegramClient
from agno.integrations.slack import SlackClient

# Agente compartido con DB para persistir estado
db = PostgresDb(db_url="postgresql://...")

agent = Agent(
    name="Multi-Platform Agent",
    model=OpenAIChat(id="gpt-4o"),
    db=db,
    add_history_to_context=True,
    enable_agentic_memory=True,
)

# Crear clientes para cada plataforma
discord_client = DiscordClient(agent)
telegram_client = TelegramClient(agent)
slack_client = SlackClient(agent)

# Iniciar cada uno en su propio proceso/thread
```

---

## Variables de Entorno por Plataforma

```bash
# Discord
DISCORD_BOT_TOKEN=your-discord-token

# WhatsApp (Evolution API)
EVOLUTION_API_URL=https://your-instance.com
EVOLUTION_API_KEY=your-api-key
WHATSAPP_INSTANCE_NAME=my-instance

# Telegram
TELEGRAM_BOT_TOKEN=your-telegram-token

# Slack
SLACK_BOT_TOKEN=xoxb-your-bot-token
SLACK_SIGNING_SECRET=your-signing-secret
SLACK_APP_TOKEN=xapp-your-app-token

# General
OPENAI_API_KEY=your-openai-key
DATABASE_URL=postgresql://user:pass@localhost:5432/db
```
