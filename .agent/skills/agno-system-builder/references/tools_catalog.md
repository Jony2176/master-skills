# Catálogo de Herramientas (Tools) para AGNO

Este catálogo documenta todas las herramientas disponibles en AGNO y cómo implementar herramientas personalizadas.

---

## 🔧 Herramientas Integradas

### DuckDuckGo - Búsqueda Web

```python
from agno.tools.duckduckgo import DuckDuckGoTools

# Instalación: pip install duckduckgo-search

agent = Agent(
    model=model,
    tools=[DuckDuckGoTools()],
    show_tool_calls=True,
)

# Funciones disponibles:
# - duckduckgo_search: Búsqueda general
# - duckduckgo_news: Búsqueda de noticias
```

### YFinance - Datos Financieros

```python
from agno.tools.yfinance import YFinanceTools

# Instalación: pip install yfinance

agent = Agent(
    model=model,
    tools=[YFinanceTools(
        stock_price=True,
        analyst_recommendations=True,
        company_info=True,
        company_news=True,
    )],
)

# Funciones disponibles:
# - get_stock_price: Precio actual de acciones
# - get_analyst_recommendations: Recomendaciones
# - get_company_info: Información de la empresa
# - get_company_news: Noticias recientes
```

### Python - Ejecución de Código

```python
from agno.tools.python import PythonTools

agent = Agent(
    model=model,
    tools=[PythonTools()],
    instructions=["Ejecuta código Python cuando sea necesario"],
)

# Funciones disponibles:
# - run_python_code: Ejecuta código Python
```

### Shell - Comandos de Terminal

```python
from agno.tools.shell import ShellTools

agent = Agent(
    model=model,
    tools=[ShellTools()],
)

# ⚠️ PRECAUCIÓN: Permite ejecución de comandos del sistema
# Funciones disponibles:
# - run_shell_command: Ejecuta comandos shell
```

### File - Operaciones de Archivos

```python
from agno.tools.file import FileTools

agent = Agent(
    model=model,
    tools=[FileTools(base_dir="./workspace")],
)

# Funciones disponibles:
# - read_file: Leer contenido de archivo
# - write_file: Escribir archivo
# - list_files: Listar archivos en directorio
```

### Requests - HTTP/APIs

```python
from agno.tools.requests import RequestsTools

agent = Agent(
    model=model,
    tools=[RequestsTools()],
)

# Funciones disponibles:
# - http_get: Petición GET
# - http_post: Petición POST
# - http_put: Petición PUT
# - http_delete: Petición DELETE
```

### Calculator - Cálculos Matemáticos

```python
from agno.tools.calculator import CalculatorTools

agent = Agent(
    model=model,
    tools=[CalculatorTools()],
)

# Funciones disponibles:
# - calculate: Evalúa expresiones matemáticas
```

### Wikipedia - Búsqueda de Información

```python
from agno.tools.wikipedia import WikipediaTools

# Instalación: pip install wikipedia

agent = Agent(
    model=model,
    tools=[WikipediaTools()],
)

# Funciones disponibles:
# - search_wikipedia: Busca artículos
# - get_wikipedia_summary: Obtiene resumen
```

### Arxiv - Papers Científicos

```python
from agno.tools.arxiv import ArxivTools

# Instalación: pip install arxiv

agent = Agent(
    model=model,
    tools=[ArxivTools()],
)

# Funciones disponibles:
# - search_arxiv: Busca papers en arXiv
```

### Newspaper - Extracción de Artículos

```python
from agno.tools.newspaper import NewspaperTools

# Instalación: pip install newspaper3k

agent = Agent(
    model=model,
    tools=[NewspaperTools()],
)

# Funciones disponibles:
# - get_article: Extrae contenido de URL de noticia
```

---

## 🛠️ Herramientas Personalizadas

### Método 1: Decorador @tool

```python
from agno.tools import tool

@tool
def obtener_clima(ciudad: str) -> str:
    """Obtiene el clima actual de una ciudad.
    
    Args:
        ciudad: Nombre de la ciudad a consultar (ej: "Madrid", "Buenos Aires")
        
    Returns:
        Información del clima actual incluyendo temperatura y condiciones
    """
    # Simulación - en producción conectar a API real
    import random
    temp = random.randint(15, 30)
    condiciones = random.choice(["soleado", "nublado", "lluvioso"])
    return f"El clima en {ciudad}: {temp}°C, {condiciones}"

# Usar en agente
agent = Agent(
    model=model,
    tools=[obtener_clima],
    show_tool_calls=True,
)
```

### Método 2: Clase Tool

```python
from agno.tools import Tool
from pydantic import BaseModel, Field

class BuscarProductoInput(BaseModel):
    """Schema de entrada para búsqueda de productos."""
    query: str = Field(..., description="Término de búsqueda")
    categoria: str = Field(default="todos", description="Categoría del producto")
    max_resultados: int = Field(default=5, description="Máximo de resultados")

class BuscarProductoTool(Tool):
    name: str = "buscar_producto"
    description: str = "Busca productos en el catálogo por nombre o categoría"
    args_schema: type[BaseModel] = BuscarProductoInput
    
    def _run(self, query: str, categoria: str = "todos", max_resultados: int = 5) -> str:
        # Implementación
        productos = [
            {"nombre": f"Producto {i}", "precio": 100 * i}
            for i in range(1, max_resultados + 1)
        ]
        return str(productos)

# Usar
agent = Agent(
    model=model,
    tools=[BuscarProductoTool()],
)
```

### Método 3: Toolkit (Colección de Tools)

```python
from agno.tools import Toolkit

class MiAPIToolkit(Toolkit):
    """Toolkit para interactuar con mi API personalizada."""
    
    def __init__(self, api_key: str, base_url: str = "https://api.ejemplo.com"):
        super().__init__(name="mi_api")
        self.api_key = api_key
        self.base_url = base_url
        
        # Registrar funciones como tools
        self.register(self.obtener_usuarios)
        self.register(self.crear_usuario)
        self.register(self.eliminar_usuario)
    
    def obtener_usuarios(self, limite: int = 10) -> str:
        """Obtiene lista de usuarios de la API.
        
        Args:
            limite: Número máximo de usuarios a retornar
        """
        import requests
        response = requests.get(
            f"{self.base_url}/users",
            headers={"Authorization": f"Bearer {self.api_key}"},
            params={"limit": limite}
        )
        return response.json()
    
    def crear_usuario(self, nombre: str, email: str) -> str:
        """Crea un nuevo usuario.
        
        Args:
            nombre: Nombre del usuario
            email: Email del usuario
        """
        import requests
        response = requests.post(
            f"{self.base_url}/users",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"nombre": nombre, "email": email}
        )
        return response.json()
    
    def eliminar_usuario(self, user_id: str) -> str:
        """Elimina un usuario por ID.
        
        Args:
            user_id: ID del usuario a eliminar
        """
        import requests
        response = requests.delete(
            f"{self.base_url}/users/{user_id}",
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        return f"Usuario {user_id} eliminado"

# Usar
agent = Agent(
    model=model,
    tools=[MiAPIToolkit(api_key="xxx")],
)
```

---

## 🔒 Herramientas con Confirmación (Human-in-the-Loop)

```python
from agno.tools import tool

@tool(requires_confirmation=True)
def eliminar_archivo(ruta: str) -> str:
    """Elimina permanentemente un archivo del sistema.
    
    ADVERTENCIA: Esta acción es irreversible.
    
    Args:
        ruta: Ruta completa al archivo a eliminar
    """
    import os
    os.remove(ruta)
    return f"Archivo {ruta} eliminado permanentemente"

@tool(requires_confirmation=True)
def ejecutar_query_sql(query: str) -> str:
    """Ejecuta una consulta SQL en la base de datos.
    
    ADVERTENCIA: Puede modificar datos.
    
    Args:
        query: Consulta SQL a ejecutar
    """
    # Implementación con conexión a DB
    return f"Query ejecutado: {query}"

# Uso con confirmación
agent = Agent(
    model=model,
    tools=[eliminar_archivo, ejecutar_query_sql],
)

response = agent.run("Elimina el archivo temp.txt")

if response.is_paused:
    print("⚠️ El agente quiere ejecutar una acción que requiere confirmación:")
    print(f"   Tool: {response.tools[0].name}")
    print(f"   Args: {response.tools[0].args}")
    
    confirm = input("¿Permitir? (s/n): ")
    if confirm.lower() == 's':
        response.tools[0].confirmed = True
        final_response = agent.continue_run(run_response=response)
        print(final_response.content)
    else:
        print("Acción cancelada por el usuario")
```

---

## 🔗 Integración con MCP (Model Context Protocol)

### Usar Servidor MCP Existente

```python
from agno.tools.mcp import MCPTools

# Conectar a servidor MCP
mcp_tools = MCPTools(
    command="npx",
    args=["-y", "@modelcontextprotocol/server-filesystem", "./workspace"],
)

agent = Agent(
    model=model,
    tools=[mcp_tools],
)
```

### MCP con Múltiples Servidores

```python
from agno.tools.mcp import MultiMCPTools

multi_mcp = MultiMCPTools(
    servers={
        "filesystem": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", "./"],
        },
        "github": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-github"],
            "env": {"GITHUB_TOKEN": "ghp_xxx"},
        },
    }
)

agent = Agent(
    model=model,
    tools=[multi_mcp],
)
```

---

## 📋 Mejores Prácticas para Tools

### 1. Docstrings Claros y Completos

```python
@tool
def buena_tool(parametro1: str, parametro2: int = 10) -> str:
    """Descripción clara de qué hace la herramienta.
    
    Esta herramienta se usa cuando el usuario quiere [caso de uso específico].
    
    Args:
        parametro1: Descripción detallada del primer parámetro.
                   Ejemplos: "valor1", "valor2"
        parametro2: Descripción del segundo parámetro.
                   Por defecto es 10. Rango válido: 1-100
                   
    Returns:
        Descripción de lo que retorna la herramienta.
        Formato: JSON con campos {campo1, campo2}
        
    Raises:
        ValueError: Si parametro1 está vacío
        ConnectionError: Si no hay conexión a la API
        
    Examples:
        >>> buena_tool("ejemplo", 20)
        "Resultado del ejemplo"
    """
    pass
```

### 2. Validación de Entradas

```python
from agno.tools import tool
from pydantic import BaseModel, Field, validator

class MiToolInput(BaseModel):
    email: str = Field(..., description="Email válido")
    edad: int = Field(..., ge=0, le=150, description="Edad en años")
    
    @validator('email')
    def validar_email(cls, v):
        if '@' not in v:
            raise ValueError('Email inválido')
        return v

@tool(args_schema=MiToolInput)
def mi_tool_validada(email: str, edad: int) -> str:
    """Tool con validación automática de inputs."""
    return f"Email: {email}, Edad: {edad}"
```

### 3. Manejo de Errores

```python
@tool
def tool_robusta(query: str) -> str:
    """Tool con manejo de errores robusto."""
    try:
        # Operación principal
        resultado = realizar_operacion(query)
        return f"Éxito: {resultado}"
    except ConnectionError as e:
        return f"Error de conexión: {str(e)}. Intente más tarde."
    except ValueError as e:
        return f"Error en los datos: {str(e)}. Verifique el formato."
    except Exception as e:
        return f"Error inesperado: {str(e)}. Contacte soporte."
```

### 4. Logging para Debugging

```python
import logging
from agno.tools import tool

logger = logging.getLogger(__name__)

@tool
def tool_con_logging(param: str) -> str:
    """Tool con logging detallado."""
    logger.info(f"Iniciando tool con param={param}")
    
    try:
        resultado = procesar(param)
        logger.info(f"Tool completada exitosamente: {resultado}")
        return resultado
    except Exception as e:
        logger.error(f"Error en tool: {e}", exc_info=True)
        raise
```

---

## 📊 Tabla de Herramientas por Caso de Uso

| Caso de Uso | Herramienta | Instalación Extra |
|-------------|-------------|-------------------|
| Búsqueda web | `DuckDuckGoTools` | `duckduckgo-search` |
| Datos financieros | `YFinanceTools` | `yfinance` |
| Ejecutar código | `PythonTools` | - |
| Comandos shell | `ShellTools` | - |
| Operaciones archivos | `FileTools` | - |
| Llamadas HTTP/API | `RequestsTools` | - |
| Cálculos matemáticos | `CalculatorTools` | - |
| Wikipedia | `WikipediaTools` | `wikipedia` |
| Papers científicos | `ArxivTools` | `arxiv` |
| Noticias | `NewspaperTools` | `newspaper3k` |
| Servidores MCP | `MCPTools` | - |

---

## 🎯 Ejemplo Completo: Agente Multi-Tool

```python
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.calculator import CalculatorTools
from agno.tools import tool

load_dotenv()

# Tool personalizada
@tool
def obtener_fecha_actual() -> str:
    """Obtiene la fecha y hora actual del sistema."""
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@tool
def convertir_moneda(cantidad: float, de: str, a: str) -> str:
    """Convierte una cantidad de una moneda a otra.
    
    Args:
        cantidad: Cantidad a convertir
        de: Código de moneda origen (USD, EUR, ARS, etc.)
        a: Código de moneda destino
    """
    # Tasas simuladas
    tasas = {"USD": 1, "EUR": 0.92, "ARS": 350, "MXN": 17}
    
    if de not in tasas or a not in tasas:
        return f"Moneda no soportada. Disponibles: {list(tasas.keys())}"
    
    en_usd = cantidad / tasas[de]
    resultado = en_usd * tasas[a]
    return f"{cantidad} {de} = {resultado:.2f} {a}"

# Agente con múltiples tools
agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    description="Asistente versátil con múltiples capacidades",
    tools=[
        DuckDuckGoTools(),      # Búsqueda web
        CalculatorTools(),      # Cálculos
        obtener_fecha_actual,   # Fecha actual
        convertir_moneda,       # Conversión de monedas
    ],
    instructions=[
        "Usa las herramientas apropiadas para cada tarea",
        "Para información actual, busca en la web",
        "Para cálculos, usa la calculadora",
        "Siempre verifica la fecha cuando sea relevante",
    ],
    show_tool_calls=True,
    markdown=True,
)

if __name__ == "__main__":
    agent.print_response(
        "¿Cuál es el precio del Bitcoin hoy y cuánto serían 0.5 BTC en pesos argentinos?",
        stream=True
    )
```
