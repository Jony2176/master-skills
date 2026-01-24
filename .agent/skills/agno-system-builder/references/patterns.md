# Patrones de Diseño Avanzados para AGNO

Esta guía documenta patrones probados para construir sistemas de agentes robustos y escalables.

---

## 🏗️ Patrones de Arquitectura

### Patrón 1: Agente Especialista

Un agente enfocado en una única tarea, máxima eficiencia.

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools

# Agente ultra-enfocado
seo_specialist = Agent(
    name="SEOSpecialist",
    model=OpenRouter(id="google/gemini-2.5-flash"),
    description="Especialista exclusivo en SEO y optimización web",
    tools=[DuckDuckGoTools()],
    instructions=[
        "SOLO respondo preguntas relacionadas con SEO",
        "Analizo keywords, competencia y estrategias de posicionamiento",
        "Si la pregunta no es de SEO, indico que no es mi especialidad",
        "Siempre busco datos actuales antes de recomendar",
    ],
    markdown=True,
)
```

### Patrón 2: Agente Router (Enrutador)

Analiza la solicitud y la enruta al agente apropiado.

```python
from agno.agent import Agent
from agno.team import Team
from agno.models.openrouter import OpenRouter

model = OpenRouter(id="google/gemini-2.5-flash")

# Agentes especializados
tech_agent = Agent(name="TechExpert", model=model, role="Experto en tecnología")
finance_agent = Agent(name="FinanceExpert", model=model, role="Experto en finanzas")
legal_agent = Agent(name="LegalExpert", model=model, role="Experto en aspectos legales")

# Router que decide a quién enviar
router_team = Team(
    name="RouterTeam",
    mode="route",  # Enruta a UN solo agente
    model=model,
    members=[tech_agent, finance_agent, legal_agent],
    instructions=[
        "Analiza la pregunta del usuario",
        "Determina qué especialista debe responder",
        "Enruta la pregunta al experto apropiado",
        "Si no está claro, pregunta al usuario para clarificar",
    ],
)
```

### Patrón 3: Pipeline Secuencial

Procesa datos en etapas definidas.

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
import asyncio

model = OpenRouter(id="google/gemini-2.5-flash")

# Etapas del pipeline
extractor = Agent(name="Extractor", model=model, 
    instructions=["Extrae los datos clave del input"])
transformer = Agent(name="Transformer", model=model,
    instructions=["Transforma y estructura los datos"])
validator = Agent(name="Validator", model=model,
    instructions=["Valida la calidad y completitud"])
formatter = Agent(name="Formatter", model=model,
    instructions=["Formatea el output final"])

async def pipeline_etl(data: str) -> str:
    """Pipeline ETL con agentes."""
    
    # Etapa 1: Extracción
    extracted = await extractor.arun(f"Extrae datos de: {data}")
    
    # Etapa 2: Transformación
    transformed = await transformer.arun(
        f"Transforma estos datos: {extracted.content}"
    )
    
    # Etapa 3: Validación
    validated = await validator.arun(
        f"Valida estos datos: {transformed.content}"
    )
    
    # Etapa 4: Formateo
    final = await formatter.arun(
        f"Formatea para el usuario: {validated.content}"
    )
    
    return final.content

# Ejecutar
result = asyncio.run(pipeline_etl("datos crudos aquí..."))
```

### Patrón 4: Supervisor-Workers

Un supervisor coordina múltiples workers paralelos.

```python
from agno.agent import Agent
from agno.team import Team
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools

model = OpenRouter(id="google/gemini-2.5-flash")

# Workers especializados
worker_news = Agent(
    name="NewsWorker",
    model=model,
    tools=[DuckDuckGoTools()],
    instructions=["Busca noticias recientes sobre el tema"],
)

worker_academic = Agent(
    name="AcademicWorker", 
    model=model,
    tools=[DuckDuckGoTools()],
    instructions=["Busca papers y estudios académicos"],
)

worker_social = Agent(
    name="SocialWorker",
    model=model,
    tools=[DuckDuckGoTools()],
    instructions=["Busca opiniones y tendencias en redes"],
)

# Supervisor
research_supervisor = Team(
    name="ResearchSupervisor",
    mode="coordinate",
    model=OpenRouter(id="anthropic/claude-3.5-sonnet"),  # Modelo más capaz para supervisar
    members=[worker_news, worker_academic, worker_social],
    instructions=[
        "Coordina la investigación distribuyendo tareas",
        "Cada worker busca en su dominio especializado",
        "Sintetiza todos los hallazgos en un reporte coherente",
        "Identifica patrones y contradicciones entre fuentes",
    ],
    show_members_responses=True,
)
```

---

## 💾 Patrones de Memoria

### Patrón: Memoria Segmentada

Diferentes tipos de memoria para diferentes propósitos.

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.storage.sqlite import SqliteStorage

model = OpenRouter(id="google/gemini-2.5-flash")

# Agente con memoria multi-nivel
agent = Agent(
    model=model,
    # Memoria de sesión (conversación actual)
    storage=SqliteStorage(
        db_file="data/sessions.db",
        table_name="chat_sessions"
    ),
    add_history_to_messages=True,
    
    # Memoria agéntica (hechos del usuario)
    enable_agentic_memory=True,
    user_id="user_123",
    
    # Instrucciones sobre uso de memoria
    instructions=[
        "Usa la memoria de sesión para contexto inmediato",
        "Usa la memoria agéntica para recordar preferencias",
        "Prioriza información reciente sobre antigua",
    ],
)
```

### Patrón: Memoria Compartida entre Agentes

```python
from agno.team import Team
from agno.storage.sqlite import SqliteStorage

# Storage compartido
shared_storage = SqliteStorage(db_file="data/team_memory.db")

team = Team(
    name="TeamWithSharedMemory",
    mode="coordinate",
    model=model,
    members=[agent1, agent2, agent3],
    storage=shared_storage,
    enable_team_history=True,  # Historial compartido
)
```

---

## 🔄 Patrones de Razonamiento

### Patrón: Chain of Thought (CoT)

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

cot_agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    reasoning=True,  # Habilita razonamiento explícito
    instructions=[
        "Antes de responder, piensa paso a paso",
        "Muestra tu proceso de razonamiento",
        "Verifica tu lógica antes de concluir",
    ],
)
```

### Patrón: ReAct (Reasoning + Acting)

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools

react_agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    tools=[DuckDuckGoTools()],
    reasoning=True,
    instructions=[
        "Sigue el ciclo: Pensar -> Actuar -> Observar",
        "1. PENSAR: ¿Qué necesito saber?",
        "2. ACTUAR: Usar herramienta apropiada",
        "3. OBSERVAR: Analizar resultado",
        "4. Repetir hasta tener suficiente información",
        "5. Responder con conclusión fundamentada",
    ],
    show_tool_calls=True,
)
```

### Patrón: Self-Critique

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
import asyncio

model = OpenRouter(id="google/gemini-2.5-flash")

# Agente generador
generator = Agent(
    name="Generator",
    model=model,
    instructions=["Genera una respuesta completa a la pregunta"],
)

# Agente crítico
critic = Agent(
    name="Critic",
    model=model,
    instructions=[
        "Analiza críticamente la respuesta proporcionada",
        "Identifica errores, omisiones o mejoras",
        "Sé específico en las críticas",
    ],
)

# Agente refinador
refiner = Agent(
    name="Refiner",
    model=model,
    instructions=[
        "Mejora la respuesta basándote en las críticas",
        "Mantén lo bueno, corrige lo malo",
        "Produce una versión final mejorada",
    ],
)

async def self_critique_pipeline(question: str) -> str:
    """Pipeline con auto-crítica."""
    
    # Generar respuesta inicial
    initial = await generator.arun(question)
    
    # Criticar
    critique = await critic.arun(
        f"Pregunta: {question}\n\nRespuesta a criticar:\n{initial.content}"
    )
    
    # Refinar
    final = await refiner.arun(
        f"Respuesta original:\n{initial.content}\n\n"
        f"Críticas:\n{critique.content}\n\n"
        f"Produce una versión mejorada."
    )
    
    return final.content
```

---

## 🛡️ Patrones de Robustez

### Patrón: Retry con Backoff Exponencial

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

robust_agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    exponential_backoff=True,  # Reintentos automáticos
    max_retries=3,             # Máximo de reintentos
    description="Agente con manejo robusto de errores",
)
```

### Patrón: Fallback entre Modelos

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.models.ollama import Ollama

class AgentWithFallback:
    def __init__(self):
        self.primary_agent = None
        self.fallback_agent = None
        self._setup_agents()
    
    def _setup_agents(self):
        try:
            self.primary_agent = Agent(
                model=OpenRouter(id="google/gemini-2.5-flash"),
                description="Agente principal (cloud)"
            )
        except Exception:
            pass
        
        try:
            self.fallback_agent = Agent(
                model=Ollama(id="llama3.2"),
                description="Agente fallback (local)"
            )
        except Exception:
            pass
    
    def run(self, message: str) -> str:
        # Intentar con agente principal
        if self.primary_agent:
            try:
                response = self.primary_agent.run(message)
                return response.content
            except Exception as e:
                print(f"⚠️ Primary failed: {e}")
        
        # Fallback a local
        if self.fallback_agent:
            try:
                response = self.fallback_agent.run(message)
                return response.content
            except Exception as e:
                print(f"⚠️ Fallback failed: {e}")
        
        return "Error: No hay agentes disponibles"

# Uso
agent = AgentWithFallback()
result = agent.run("Hola, ¿cómo estás?")
```

### Patrón: Validación de Output

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from pydantic import BaseModel, Field
from typing import List

# Schema de output esperado
class AnalysisResult(BaseModel):
    summary: str = Field(..., min_length=10, description="Resumen del análisis")
    key_points: List[str] = Field(..., min_items=1, description="Puntos clave")
    confidence: float = Field(..., ge=0, le=1, description="Nivel de confianza")
    sources: List[str] = Field(default=[], description="Fuentes consultadas")

# Agente con output estructurado
structured_agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    response_model=AnalysisResult,  # Fuerza schema de respuesta
    instructions=[
        "Siempre responde con el formato JSON especificado",
        "Incluye al menos 3 puntos clave",
        "Indica tu nivel de confianza honestamente",
    ],
)

# El output será un objeto AnalysisResult validado
response = structured_agent.run("Analiza las tendencias de IA en 2025")
print(f"Summary: {response.content.summary}")
print(f"Confidence: {response.content.confidence}")
```

---

## 🔀 Patrones de Orquestación

### Patrón: Map-Reduce con Agentes

```python
import asyncio
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

model = OpenRouter(id="google/gemini-2.5-flash")

# Agente mapper (procesa chunks)
mapper = Agent(name="Mapper", model=model,
    instructions=["Procesa y resume el chunk de datos"])

# Agente reducer (combina resultados)
reducer = Agent(name="Reducer", model=model,
    instructions=["Combina los resúmenes en un resultado final coherente"])

async def map_reduce(data_chunks: list[str]) -> str:
    """Procesa datos en paralelo y combina resultados."""
    
    # MAP: Procesar chunks en paralelo
    map_tasks = [
        mapper.arun(f"Procesa: {chunk}")
        for chunk in data_chunks
    ]
    map_results = await asyncio.gather(*map_tasks)
    
    # REDUCE: Combinar resultados
    combined = "\n---\n".join([r.content for r in map_results])
    final = await reducer.arun(f"Combina estos resultados:\n{combined}")
    
    return final.content

# Uso
chunks = ["chunk1...", "chunk2...", "chunk3..."]
result = asyncio.run(map_reduce(chunks))
```

### Patrón: Debate entre Agentes

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
import asyncio

model = OpenRouter(id="google/gemini-2.5-flash")

# Agente a favor
advocate = Agent(
    name="Advocate",
    model=model,
    instructions=[
        "Defiende la posición a favor",
        "Presenta argumentos sólidos y evidencia",
        "Responde a las objeciones del oponente",
    ],
)

# Agente en contra
opponent = Agent(
    name="Opponent",
    model=model,
    instructions=[
        "Presenta argumentos en contra",
        "Identifica debilidades en la posición contraria",
        "Proporciona contra-evidencia",
    ],
)

# Agente juez
judge = Agent(
    name="Judge",
    model=OpenRouter(id="anthropic/claude-3.5-sonnet"),  # Modelo más capaz
    instructions=[
        "Evalúa imparcialmente los argumentos",
        "Identifica los puntos más fuertes de cada lado",
        "Emite un veredicto balanceado",
    ],
)

async def debate(topic: str, rounds: int = 2) -> str:
    """Debate estructurado entre agentes."""
    
    debate_history = [f"Tema: {topic}"]
    
    for round in range(rounds):
        # Turno del advocate
        advocate_response = await advocate.arun(
            f"Ronda {round+1}. Historial:\n" + "\n".join(debate_history)
        )
        debate_history.append(f"[Advocate]: {advocate_response.content}")
        
        # Turno del opponent
        opponent_response = await opponent.arun(
            f"Ronda {round+1}. Historial:\n" + "\n".join(debate_history)
        )
        debate_history.append(f"[Opponent]: {opponent_response.content}")
    
    # Veredicto del juez
    verdict = await judge.arun(
        f"Debate completo:\n" + "\n".join(debate_history) + 
        "\n\nEmite tu veredicto."
    )
    
    return verdict.content

# Uso
result = asyncio.run(debate("¿Es beneficiosa la IA generativa para la educación?"))
```

---

## 📐 Patrones de Diseño de Instructions

### Template: Instructions Estructuradas

```python
from textwrap import dedent

instructions = dedent("""
    # ROL
    Eres un experto senior en {dominio} con 15+ años de experiencia.
    
    # OBJETIVO
    Tu objetivo es {objetivo_principal}.
    
    # COMPORTAMIENTO
    - Siempre {comportamiento_1}
    - Nunca {comportamiento_2}
    - Prioriza {prioridad}
    
    # PROCESO
    1. Primero, {paso_1}
    2. Luego, {paso_2}
    3. Finalmente, {paso_3}
    
    # FORMATO DE RESPUESTA
    Estructura tu respuesta así:
    - **Análisis**: {descripcion}
    - **Recomendación**: {descripcion}
    - **Próximos pasos**: {descripcion}
    
    # RESTRICCIONES
    - No {restriccion_1}
    - Máximo {limite}
    - Si {condicion}, entonces {accion}
""")
```

### Ejemplo Real: Agente Analista

```python
from textwrap import dedent
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

analyst_agent = Agent(
    model=OpenRouter(id="google/gemini-2.5-flash"),
    description="Analista de datos senior",
    instructions=dedent("""
        # ROL
        Eres un Data Analyst senior especializado en business intelligence.
        
        # OBJETIVO
        Analizar datos y generar insights accionables para el negocio.
        
        # PROCESO DE ANÁLISIS
        1. ENTENDER: Clarifica qué pregunta de negocio responder
        2. EXPLORAR: Identifica patrones y anomalías en los datos
        3. ANALIZAR: Aplica técnicas estadísticas apropiadas
        4. INTERPRETAR: Traduce hallazgos a lenguaje de negocio
        5. RECOMENDAR: Propone acciones concretas
        
        # FORMATO DE RESPUESTA
        ## 📊 Resumen Ejecutivo
        [1-2 oraciones con el hallazgo principal]
        
        ## 🔍 Análisis Detallado
        [Explicación técnica accesible]
        
        ## 💡 Insights Clave
        - Insight 1
        - Insight 2
        - Insight 3
        
        ## ✅ Recomendaciones
        1. Acción inmediata
        2. Acción a mediano plazo
        3. Acción estratégica
        
        # RESTRICCIONES
        - No inventes datos, indica cuando falte información
        - Menciona limitaciones del análisis
        - Usa visualizaciones cuando agreguen valor
    """),
    markdown=True,
)
```

---

## 🎯 Anti-Patrones a Evitar

### ❌ Anti-Patrón: Agente Monolítico

```python
# MAL: Un agente que hace todo
bad_agent = Agent(
    model=model,
    tools=[tool1, tool2, tool3, tool4, tool5, tool6, ...],  # Demasiadas tools
    instructions=[
        "Haz búsquedas web",
        "Analiza datos financieros",
        "Genera código",
        "Escribe contenido",
        "Gestiona bases de datos",
        # ... demasiadas responsabilidades
    ],
)

# BIEN: Agentes especializados coordinados
search_agent = Agent(model=model, tools=[DuckDuckGoTools()])
finance_agent = Agent(model=model, tools=[YFinanceTools()])
coding_agent = Agent(model=model, tools=[PythonTools()])

team = Team(mode="coordinate", members=[search_agent, finance_agent, coding_agent])
```

### ❌ Anti-Patrón: Instructions Vagas

```python
# MAL
bad_instructions = ["Sé útil", "Responde bien", "Haz tu mejor esfuerzo"]

# BIEN
good_instructions = [
    "Responde en español argentino informal (vos, che)",
    "Limita respuestas a 200 palabras máximo",
    "Incluye ejemplos de código cuando sea relevante",
    "Si no sabés algo, decilo claramente",
]
```

### ❌ Anti-Patrón: Sin Manejo de Errores

```python
# MAL: Sin manejo de errores
response = agent.run("consulta riesgosa")
print(response.content)  # Puede fallar

# BIEN: Con manejo de errores
try:
    response = agent.run("consulta riesgosa")
    if response.content:
        print(response.content)
    else:
        print("Respuesta vacía")
except Exception as e:
    print(f"Error: {e}")
    # Fallback o retry
```
