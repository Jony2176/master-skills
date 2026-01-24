# Browserbase Tools - AGNO Integration

> Documentación para integrar AGNO con Browserbase para automatización de navegador con IA.

## 🔑 Credenciales Configuradas

```bash
BROWSERBASE_API_KEY=bb_live_uyHSRbZ7_5XT0kNvltt1xJfxfcQ
BROWSERBASE_PROJECT_ID=35743d70-110d-427b-adad-1e8fb780bfd3
```

---

## Método 1: Stagehand MCP Agent (Recomendado)

Un agente de web scraping que usa el servidor MCP de Stagehand para automatizar interacciones del navegador.

### Características Clave

* **Navegación Segura**: Secuencia de inicialización adecuada previene errores comunes
* **Extracción de Datos Estructurados**: Enfoque metódico para extraer y organizar contenido web
* **Salida Flexible**: Crea resúmenes estructurados con titulares, sumarios e insights

### Prerequisitos

* **Cuenta Browserbase**: API credentials desde [Browserbase](https://browserbase.com)
* **OpenAI API Key** o **OpenRouter API Key** para el LLM

### Setup

#### 1. Clonar y Compilar Stagehand MCP Server

```bash
git clone https://github.com/browserbase/mcp-server-browserbase
cd mcp-server-browserbase/stagehand
npm install
npm run build
```

#### 2. Instalar Dependencias Python

```bash
pip install agno mcp openai
```

#### 3. Variables de Entorno

```bash
export BROWSERBASE_API_KEY=bb_live_uyHSRbZ7_5XT0kNvltt1xJfxfcQ
export BROWSERBASE_PROJECT_ID=35743d70-110d-427b-adad-1e8fb780bfd3
export OPENAI_API_KEY=your_openai_api_key
# O usar OpenRouter:
export OPENROUTER_API_KEY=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
```

### Código de Ejemplo

```python
import asyncio
from os import environ
from textwrap import dedent

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.mcp import MCPTools
from mcp import StdioServerParameters


async def run_agent(message: str) -> None:
    server_params = StdioServerParameters(
        command="node",
        # Actualiza esta ruta a donde clonaste el repositorio
        args=["mcp-server-browserbase/stagehand/dist/index.js"],
        env=environ.copy(),
    )

    async with MCPTools(server_params=server_params, timeout_seconds=60) as mcp_tools:
        agent = Agent(
            model=OpenAIChat(id="gpt-4o-mini"),
            tools=[mcp_tools],
            instructions=dedent("""\
                Eres un asistente de web scraping que crea resúmenes concisos.

                REGLAS CRÍTICAS DE INICIALIZACIÓN - SEGUIR EXACTAMENTE:
                1. NUNCA uses screenshot tool hasta DESPUÉS de navegación exitosa
                2. SIEMPRE empieza con stagehand_navigate primero
                3. Espera mensaje de éxito de navegación antes de otras acciones
                4. Si ves errores de inicialización, reinicia solo con navegación
                5. Usa stagehand_observe y stagehand_extract para explorar páginas

                Herramientas disponibles y orden seguro de uso:
                - stagehand_navigate: Usa PRIMERO para inicializar navegador
                - stagehand_extract: Usa para extraer datos estructurados
                - stagehand_observe: Usa para encontrar elementos y entender estructura
                - stagehand_act: Usa para hacer clic y navegar
                - screenshot: Usa SOLO después de que navegación tenga éxito

                Sé metódico, extrae datos estructurados y proporciona insights valiosos.
            """),
            markdown=True,
        )
        await agent.aprint_response(message, stream=True)


if __name__ == "__main__":
    asyncio.run(
        run_agent(
            "Crea un resumen de las noticias principales de https://news.ycombinator.com"
        )
    )
```

### Herramientas Disponibles

| Herramienta | Propósito | Notas de Uso |
|-------------|-----------|--------------|
| `stagehand_navigate` | Navegar a páginas web | **Usar primero** para inicialización |
| `stagehand_extract` | Extraer datos estructurados | Seguro para extracción de contenido |
| `stagehand_observe` | Encontrar elementos y entender estructura | Bueno para exploración |
| `stagehand_act` | Interactuar con elementos | Clic, escribir, scroll |
| `screenshot` | Tomar capturas | **Usar solo después** de navegación exitosa |

---

## Método 2: WebBrowser Tools (Simple)

Para casos simples donde solo necesitas abrir URLs en un navegador.

```python
from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.webbrowser import WebBrowserTools

agent = Agent(
    model=Gemini("gemini-2.0-flash"),
    tools=[WebBrowserTools(), DuckDuckGoTools()],
    instructions=[
        "Encuentra sitios relacionados usando DuckDuckGo",
        "Usa el navegador web para abrir el sitio"
    ],
    markdown=True,
)
agent.print_response("Encuentra un artículo explicando MCP y ábrelo en el navegador.")
```

### Parámetros del Toolkit

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `enable_open_page` | `bool` | `True` | Habilita funcionalidad de abrir URLs |
| `all` | `bool` | `False` | Habilita toda la funcionalidad |

### Funciones del Toolkit

| Función | Descripción |
|---------|-------------|
| `open_page` | Abre una URL en el navegador web |

---

## Método 3: Enfoque Híbrido (Playwright + IA Vision)

Para flujos **repetitivos y conocidos**, combinar scripts Playwright directos con IA para partes complejas:

### Cuándo usar cada método:

| Tarea | Método |
|-------|--------|
| Login, navegación, selección de producto | **Playwright directo** (scripts fijos) |
| Interacción con canvas/editor gráfico | **IA Vision** (Gemini analiza screenshots) |
| Extracción de datos estructurados | **Playwright + selectores CSS** |
| UI dinámica/cambiante | **IA Vision** |

### Ejemplo de Servicio Híbrido

```python
from playwright.sync_api import sync_playwright
from browserbase import Browserbase
import httpx
import base64

class HybridBrowserService:
    def __init__(self):
        self.bb = Browserbase(api_key="bb_live_...")
        
    def login_playwright(self):
        """Parte fija con Playwright"""
        session = self.bb.sessions.create(project_id="...")
        playwright = sync_playwright().start()
        browser = playwright.chromium.connect_over_cdp(session.connect_url)
        page = browser.contexts[0].pages[0]
        
        page.goto("https://example.com/login")
        page.fill("#email", "user@example.com")
        page.fill("#password", "password")
        page.click("#submit")
        
        return page
    
    def interactuar_canvas_con_ia(self, page, instruccion: str):
        """Parte dinámica con IA Vision"""
        screenshot = page.screenshot()
        screenshot_b64 = base64.b64encode(screenshot).decode()
        
        # Llamar a Gemini Vision para analizar y sugerir acción
        response = httpx.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": "Bearer sk-or-v1-..."},
            json={
                "model": "google/gemini-2.0-flash-exp:free",
                "messages": [{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"Instrucción: {instruccion}. Dame coordenadas X,Y para hacer clic."},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{screenshot_b64}"}}
                    ]
                }]
            }
        )
        
        # Parsear coordenadas y ejecutar clic
        coords = parse_coordinates(response.json())
        if coords:
            page.mouse.click(coords[0], coords[1])
```

---

## Comparación de Métodos

| Criterio | Stagehand MCP | WebBrowser Tools | Híbrido |
|----------|---------------|------------------|---------|
| **Complejidad** | Media | Baja | Alta |
| **Flexibilidad** | Alta (IA decide) | Baja | Alta |
| **Velocidad** | Media | Alta | Alta |
| **Costo LLM** | Alto | Bajo | Bajo |
| **Fiabilidad** | Media | Alta | Alta |
| **Setup** | Node.js + MCP | Solo pip | Playwright + API |

---

## Referencias

- [Browserbase Dashboard](https://browserbase.com)
- [MCP Server Browserbase](https://github.com/browserbase/mcp-server-browserbase)
- [AGNO Documentation](https://docs.agno.com)
