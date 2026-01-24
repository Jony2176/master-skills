# Catálogo Extendido de Toolkits

> Referencia completa de todos los toolkits disponibles en AGNO

## Web Search & Scraping

### DuckDuckGo

```python
from agno.tools.duckduckgo import DuckDuckGoTools

agent = Agent(tools=[DuckDuckGoTools()])
agent.print_response("What's happening in France?", markdown=True)
```

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `enable_search` | `bool` | `True` | Habilitar búsqueda |
| `enable_news` | `bool` | `True` | Habilitar noticias |
| `modifier` | `str` | `None` | Modificador de búsqueda |
| `fixed_max_results` | `int` | `None` | Máximo de resultados |
| `proxy` | `str` | `None` | Proxy a usar |
| `timeout` | `int` | `10` | Timeout en segundos |
| `verify_ssl` | `bool` | `True` | Verificar SSL |

### Firecrawl

```python
from agno.tools.firecrawl import FirecrawlTools

agent = Agent(
    tools=[FirecrawlTools(api_key="your-key")],
)
agent.print_response("Scrape https://example.com and summarize")
```

### Spider

```python
from agno.tools.spider import SpiderTools

agent = Agent(tools=[SpiderTools()])
```

### Trafilatura

```python
from agno.tools.trafilatura import TrafilaturaTools

agent = Agent(tools=[TrafilaturaTools()])
agent.print_response("Extract text from https://example.com")
```

---

## Databases

### DuckDB

```python
from agno.tools.duckdb import DuckDbTools

agent = Agent(
    tools=[DuckDbTools(db_path="analytics.db")],
)
agent.print_response("Show me the top 10 customers by revenue")
```

### PostgreSQL

```python
from agno.tools.postgres import PostgresTools

agent = Agent(
    tools=[PostgresTools(
        db_url="postgresql://user:pass@localhost:5432/db",
        schema="public",
    )],
)
```

### Neo4j

```python
from agno.tools.neo4j import Neo4jTools

agent = Agent(
    tools=[Neo4jTools(
        uri="bolt://localhost:7687",
        user="neo4j",
        password="password",
    )],
)
```

### Google BigQuery

```python
from agno.tools.bigquery import BigQueryTools

agent = Agent(
    tools=[BigQueryTools(project_id="my-project")],
)
```

---

## Productivity

### Google Sheets

```python
from agno.tools.googlesheets import GoogleSheetsTools

agent = Agent(
    tools=[GoogleSheetsTools(
        spreadsheet_id="your-spreadsheet-id",
        spreadsheet_range="Sheet1!A1:E100",
    )],
)
```

| Función | Descripción |
|---------|-------------|
| `read_sheet` | Leer valores de una hoja |
| `create_sheet` | Crear nueva hoja |
| `update_sheet` | Actualizar datos |
| `create_duplicate_sheet` | Duplicar hoja |

### Google Calendar

```python
from agno.tools.googlecalendar import GoogleCalendarTools

agent = Agent(
    tools=[GoogleCalendarTools()],
)
agent.print_response("Schedule a meeting for tomorrow at 2pm")
```

### Slack

```python
from agno.tools.slack import SlackTools

agent = Agent(
    tools=[SlackTools(token="xoxb-your-token")],
)
agent.print_response("Send a message to #general channel")
```

### Discord

```python
from agno.tools.discord import DiscordTools

agent = Agent(
    tools=[DiscordTools(bot_token="your-token")],
)
agent.print_response("Send 'Hello!' to channel 123456789")
```

| Función | Descripción |
|---------|-------------|
| `send_message` | Enviar mensaje a canal |
| `get_channel_info` | Obtener info de canal |
| `list_channels` | Listar canales |
| `get_channel_messages` | Obtener historial |
| `delete_message` | Eliminar mensaje |

### Email

```python
from agno.tools.email import EmailTools

agent = Agent(
    tools=[EmailTools(
        sender_email="you@example.com",
        sender_name="Your Name",
        sender_passkey="your-passkey",
    )],
)
```

### Jira

```python
from agno.tools.jira import JiraTools

agent = Agent(
    tools=[JiraTools(
        jira_url="https://your-domain.atlassian.net",
        username="email@example.com",
        api_token="your-api-token",
    )],
)
```

### Linear

```python
from agno.tools.linear import LinearTools

agent = Agent(
    tools=[LinearTools(api_key="your-key")],
)
```

### Confluence

```python
from agno.tools.confluence import ConfluenceTools

agent = Agent(
    tools=[ConfluenceTools(
        base_url="https://your-domain.atlassian.net",
        username="email@example.com",
        api_token="your-token",
    )],
)
```

---

## Media Generation

### DALL-E

```python
from agno.tools.dalle import DalleTools

agent = Agent(
    tools=[DalleTools()],
)
agent.print_response("Generate an image of a sunset")
```

### Fal AI

```python
from agno.tools.fal import FalTools

agent = Agent(
    tools=[FalTools()],
)
agent.print_response("Generate a video of a cat playing")
```

| Función | Descripción |
|---------|-------------|
| `generate_image` | Generar imagen |
| `image_to_image` | Transformar imagen |
| `generate_video` | Generar video |

### Replicate

```python
from agno.tools.replicate import ReplicateTools

agent = Agent(
    tools=[ReplicateTools(
        model="stability-ai/sdxl:latest"
    )],
)
```

### ElevenLabs

```python
from agno.tools.elevenlabs import ElevenLabsTools

agent = Agent(
    tools=[ElevenLabsTools(api_key="your-key")],
)
agent.print_response("Generate speech: 'Hello, world!'")
```

### Cartesia

```python
from agno.tools.cartesia import CartesiaTools

agent = Agent(
    tools=[CartesiaTools()],
)
```

---

## Finance

### YFinance

```python
from agno.tools.yfinance import YFinanceTools

agent = Agent(
    tools=[YFinanceTools()],
    description="Investment analyst",
)
agent.print_response("Share NVDA stock price and analyst recommendations")
```

| Función | Descripción |
|---------|-------------|
| `get_current_stock_price` | Precio actual |
| `get_company_info` | Info de empresa |
| `get_historical_stock_prices` | Precios históricos |
| `get_stock_fundamentals` | Fundamentales |
| `get_income_statements` | Estados de resultados |
| `get_key_financial_ratios` | Ratios financieros |
| `get_analyst_recommendations` | Recomendaciones |
| `get_company_news` | Noticias |
| `get_technical_indicators` | Indicadores técnicos |

### Financial Datasets

```python
from agno.tools.financial_datasets import FinancialDatasetsTools

agent = Agent(
    tools=[FinancialDatasetsTools()],
)
```

---

## Maps & Location

### Google Maps

```python
from agno.tools.google_maps import GoogleMapTools

agent = Agent(tools=[GoogleMapTools()])
agent.print_response("Find coffee shops in San Francisco")
```

| Función | Descripción |
|---------|-------------|
| `search_places` | Buscar lugares |
| `get_directions` | Obtener direcciones |
| `geocode` | Geocodificar dirección |
| `reverse_geocode` | Geocodificación inversa |
| `get_distance_matrix` | Matriz de distancias |
| `get_elevation` | Obtener elevación |
| `get_timezone` | Obtener zona horaria |

---

## News & Research

### Hacker News

```python
from agno.tools.hackernews import HackerNewsTools

agent = Agent(
    tools=[HackerNewsTools()],
)
agent.print_response("What are the top stories on HackerNews?")
```

### Newspaper4k

```python
from agno.tools.newspaper4k import Newspaper4kTools

agent = Agent(
    tools=[Newspaper4kTools()],
)
agent.print_response("Read and summarize this article: https://...")
```

### Arxiv

```python
from agno.tools.arxiv import ArxivTools

agent = Agent(
    tools=[ArxivTools()],
)
agent.print_response("Find recent papers on transformer architectures")
```

### PubMed

```python
from agno.tools.pubmed import PubMedTools

agent = Agent(
    tools=[PubMedTools()],
)
agent.print_response("Find research on diabetes treatment")
```

---

## Local Tools

### Python

```python
from agno.tools.python import PythonTools

agent = Agent(tools=[PythonTools()])
agent.print_response("Write a script for fibonacci series")
```

| Función | Descripción |
|---------|-------------|
| `save_to_file_and_run` | Guardar y ejecutar |
| `run_python_file_return_variable` | Ejecutar y retornar variable |
| `read_file` | Leer archivo |
| `list_files` | Listar archivos |
| `run_python_code` | Ejecutar código |
| `pip_install_package` | Instalar paquete |

### Shell

```python
from agno.tools.shell import ShellTools

agent = Agent(tools=[ShellTools()])
agent.print_response("List files in current directory")
```

### File

```python
from agno.tools.file import FileTools

agent = Agent(tools=[FileTools(base_dir="/tmp")])
agent.print_response("Read the contents of config.json")
```

### Local File System

```python
from agno.tools.local_file_system import LocalFileSystemTools

agent = Agent(
    tools=[LocalFileSystemTools(
        target_directory="/tmp/output",
        default_extension="txt",
    )],
)
agent.print_response("Save this meeting summary to a file")
```

### Docker

```python
from agno.tools.docker import DockerTools

agent = Agent(tools=[DockerTools()])
agent.print_response("List running containers")
```

---

## YouTube

```python
from agno.tools.youtube import YouTubeTools

agent = Agent(
    tools=[YouTubeTools()],
)
agent.print_response(
    "Summarize this video https://www.youtube.com/watch?v=..."
)
```

| Función | Descripción |
|---------|-------------|
| `get_youtube_video_captions` | Obtener captions |
| `get_youtube_video_data` | Obtener metadata |
| `get_youtube_video_timestamps` | Obtener timestamps |

---

## Cloud Services

### AWS Lambda

```python
from agno.tools.aws_lambda import AWSLambdaTools

agent = Agent(
    tools=[AWSLambdaTools(region="us-east-1")],
)
```

### AWS SES

```python
from agno.tools.aws_ses import AWSSESTools

agent = Agent(
    tools=[AWSSESTools(region="us-east-1")],
)
```

### E2B

```python
from agno.tools.e2b import E2BTools

agent = Agent(
    tools=[E2BTools(api_key="your-key")],
)
agent.print_response("Run this Python code in a sandbox")
```

---

## Utilities

### Calculator

```python
from agno.tools.calculator import CalculatorTools

agent = Agent(tools=[CalculatorTools()])
agent.print_response("What is 15% of 250?")
```

### WebTools (URL Expander)

```python
from agno.tools.webtools import WebTools

agent = Agent(tools=[WebTools()])
agent.print_response("Expand this shortened URL: https://bit.ly/...")
```

### Sleep

```python
from agno.tools.sleep import SleepTools

agent = Agent(tools=[SleepTools()])
# Útil para rate limiting o esperas
```

---

## Custom API

```python
from agno.tools.custom_api import CustomAPITools

agent = Agent(
    tools=[CustomAPITools(
        base_url="https://api.example.com",
        headers={"Authorization": "Bearer token"},
    )],
)
```

---

## Seleccionar Tools Específicas

Usar `include_tools` o `exclude_tools` para controlar qué funciones están disponibles:

```python
from agno.tools.yfinance import YFinanceTools

# Solo incluir ciertas funciones
agent = Agent(
    tools=[YFinanceTools()],
    include_tools=["get_current_stock_price", "get_company_info"],
)

# Excluir funciones específicas
agent = Agent(
    tools=[YFinanceTools()],
    exclude_tools=["get_technical_indicators"],
)
```
