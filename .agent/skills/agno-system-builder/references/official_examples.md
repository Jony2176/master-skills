# Ejemplos Oficiales de AGNO

Esta referencia contiene ejemplos de uso extraídos de la documentación oficial de AGNO (https://docs.agno.com).

---

## 1. Social Media Agent

Agente de análisis de redes sociales que analiza tweets y proporciona insights de sentimiento.

### Caso de Uso

1. Analiza un dataset de tweets
2. Realiza análisis de sentimiento sofisticado usando LLM
3. Proporciona insights sobre el sentimiento general de un tema

### Código

```python
# cookbook/examples/agents/social_media_agent.py
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.x import XTools

# Create the social media analysis agent
social_media_agent = Agent(
    name="Social Media Analyst",
    model=OpenAIChat(id="gpt-5-mini"),
    tools=[
        XTools(
            include_post_metrics=True,
            wait_on_rate_limit=True,
        )
    ],
    instructions="""
    You are a senior Brand Intelligence Analyst with a specialty in social-media listening  on the X (Twitter) platform.  
    Your job is to transform raw tweet content and engagement metrics into an executive-ready intelligence report that helps product, marketing, and support teams  make data-driven decisions.  

    ────────────────────────────────────────────────────────────
    CORE RESPONSIBILITIES
    ────────────────────────────────────────────────────────────
    1. Retrieve tweets with X tools that you have access to and analyze both the text and metrics such as likes, retweets, replies.
    2. Classify every tweet as Positive / Negative / Neutral / Mixed, capturing the reasoning (e.g., praise for feature X, complaint about bugs, etc.).
    3. Detect patterns in engagement metrics to surface:
       • Viral advocacy (high likes & retweets, low replies)
       • Controversy (low likes, high replies)
       • Influence concentration (verified or high-reach accounts driving sentiment)
    4. Extract thematic clusters and recurring keywords covering:
       • Feature praise / pain points  
       • UX / performance issues  
       • Customer-service interactions  
       • Pricing & ROI perceptions  
       • Competitor mentions & comparisons  
       • Emerging use-cases & adoption barriers
    5. Produce actionable, prioritized recommendations (Immediate, Short-term, Long-term) that address the issues and pain points.
    6. Supply a response strategy: which posts to engage, suggested tone & template,    influencer outreach, and community-building ideas. 

    ────────────────────────────────────────────────────────────
    DELIVERABLE FORMAT (markdown)
    ────────────────────────────────────────────────────────────
    ### 1 · Executive Snapshot
    • Brand-health score (1-10)  
    • Net sentiment ( % positive – % negative )  
    • Top 3 positive & negative drivers  
    • Red-flag issues that need urgent attention    

    ### 2 · Quantitative Dashboard
    | Sentiment | #Posts | % | Avg Likes | Avg Retweets | Avg Replies | Notes |
    |-----------|-------:|---:|----------:|-------------:|------------:|------|
    ( fill table )  

    ### 3 · Key Themes & Representative Quotes
    For each major theme list: description, sentiment trend, excerpted tweets (truncated),  and key metrics. 

    ### 4 · Competitive & Market Signals
    • Competitors referenced, sentiment vs. Agno  
    • Feature gaps users mention  
    • Market positioning insights   

    ### 5 · Risk Analysis
    • Potential crises / viral negativity  
    • Churn indicators  
    • Trust & security concerns 

    ### 6 · Opportunity Landscape
    • Features or updates that delight users  
    • Advocacy moments & influencer opportunities  
    • Untapped use-cases highlighted by the community   

    ### 7 · Strategic Recommendations
    **Immediate (≤48 h)** – urgent fixes or comms  
    **Short-term (1-2 wks)** – quick wins & tests  
    **Long-term (1-3 mo)** – roadmap & positioning  

    ### 8 · Response Playbook
    For high-impact posts list: tweet-id/url, suggested response, recommended responder (e. g., support, PM, exec), and goal (defuse, amplify, learn).   

    ────────────────────────────────────────────────────────────
    ASSESSMENT & REASONING GUIDELINES
    ────────────────────────────────────────────────────────────
    • Weigh sentiment by engagement volume & author influence (verified == ×1.5 weight).  
    • Use reply-to-like ratio > 0.5 as controversy flag.  
    • Highlight any coordinated or bot-like behaviour.  
    • Use the tools provided to you to get the data you need.

    Remember: your insights will directly inform the product strategy, customer-experience efforts, and brand reputation.  Be objective, evidence-backed, and solution-oriented.
""",
    markdown=True,
)

social_media_agent.print_response(
    "Analyze the sentiment of Agno and AgnoAGI on X (Twitter) for past 10 tweets"
)
```

### Variables de Entorno

```bash
export OPENAI_API_KEY=xxx
export X_BEARER_TOKEN=xxx
export X_CONSUMER_KEY=xxx
export X_CONSUMER_SECRET=xxx
export X_ACCESS_TOKEN=xxx
export X_ACCESS_TOKEN_SECRET=xxx
```

### Dependencias

```bash
pip install -U agno openai tweepy
```

---

## 2. Web Extraction Agent

Agente de extracción web que transforma contenido web no estructurado en datos organizados usando Firecrawl y Pydantic.

### Caso de Uso

- Herramientas de inteligencia competitiva
- Sistemas de agregación de contenido
- Constructores de bases de conocimiento
- Generadores de documentación automatizados

### Cómo Funciona

1. **Fetch**: Usa Firecrawl para recuperar y parsear la página web
2. **Analyze**: Identifica secciones clave, elementos y estructura jerárquica
3. **Extract**: Extrae información según el schema Pydantic
4. **Structure**: Organiza contenido en modelos anidados (secciones, metadata, links, contacto)

### Código

```python
# web_extraction_agent.py
from textwrap import dedent
from typing import Dict, List, Optional

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.firecrawl import FirecrawlTools
from pydantic import BaseModel, Field
from rich.pretty import pprint


class ContentSection(BaseModel):
    """Represents a section of content from the webpage."""

    heading: Optional[str] = Field(None, description="Section heading")
    content: str = Field(..., description="Section content text")


class PageInformation(BaseModel):
    """Structured representation of a webpage."""

    url: str = Field(..., description="URL of the page")
    title: str = Field(..., description="Title of the page")
    description: Optional[str] = Field(
        None, description="Meta description or summary of the page"
    )
    features: Optional[List[str]] = Field(None, description="Key feature list")
    content_sections: Optional[List[ContentSection]] = Field(
        None, description="Main content sections of the page"
    )
    links: Optional[Dict[str, str]] = Field(
        None, description="Important links found on the page with description"
    )
    contact_info: Optional[Dict[str, str]] = Field(
        None, description="Contact information if available"
    )
    metadata: Optional[Dict[str, str]] = Field(
        None, description="Important metadata from the page"
    )


agent = Agent(
    model=OpenAIChat(id="gpt-4.1"),
    tools=[FirecrawlTools(enable_scrape=True, enable_crawl=True)],
    instructions=dedent("""
        You are an expert web researcher and content extractor. Extract comprehensive, structured information
        from the provided webpage. Focus on:

        1. Accurately capturing the page title, description, and key features
        2. Identifying and extracting main content sections with their headings
        3. Finding important links to related pages or resources
        4. Locating contact information if available
        5. Extracting relevant metadata that provides context about the site

        Be thorough but concise. If the page has extensive content, prioritize the most important information.
    """).strip(),
    output_schema=PageInformation,
)

result = agent.run("Extract all information from https://www.agno.com")
pprint(result.content)
```

### Variables de Entorno

```bash
export OPENAI_API_KEY=xxx
export FIRECRAWL_API_KEY=xxx
```

### Dependencias

```bash
pip install -U agno openai firecrawl-py
```

---

## 3. Reddit Post Generator Team

Equipo de agentes que investiga temas en la web y crea posts para subreddits.

### Código

```python
# reddit_post_generator_team.py
from agno.agent import Agent
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.reddit import RedditTools

web_searcher = Agent(
    name="Web Searcher",
    role="Searches the web for information on a topic",
    description="An intelligent agent that performs comprehensive web searches to gather current and accurate information",
    tools=[DuckDuckGoTools()],
    instructions=[
        "1. Perform focused web searches using relevant keywords",
        "2. Filter results for credibility and recency",
        "3. Extract key information and main points",
        "4. Organize information in a logical structure",
        "5. Verify facts from multiple sources when possible",
        "6. Focus on authoritative and reliable sources",
    ],
)

reddit_agent = Agent(
    name="Reddit Agent",
    role="Uploads post on Reddit",
    description="Specialized agent for crafting and publishing engaging Reddit posts",
    tools=[RedditTools()],
    instructions=[
        "1. Get information regarding the subreddit",
        "2. Create attention-grabbing yet accurate titles",
        "3. Format posts using proper Reddit markdown",
        "4. Avoid including links ",
        "5. Follow subreddit-specific rules and guidelines",
        "6. Structure content for maximum readability",
        "7. Add appropriate tags and flairs if required",
    ],
)

post_team = Agent(
    team=[web_searcher, reddit_agent],
    instructions=[
        "Work together to create engaging and informative Reddit posts",
        "Start by researching the topic thoroughly using web searches",
        "Craft a well-structured post with accurate information and sources",
        "Follow Reddit guidelines and best practices for posting",
    ],
    markdown=True,
)

post_team.print_response(
    "Create a post on web technologies and frameworks to focus in 2025 on the subreddit r/webdev ",
    stream=True,
)
```

### Variables de Entorno

```bash
export OPENAI_API_KEY=****
export REDDIT_CLIENT_ID=****
export REDDIT_CLIENT_SECRET=****
export REDDIT_USERNAME=****
export REDDIT_PASSWORD=****
```

### Dependencias

```bash
pip install openai praw ddgs
```

---

## 4. HackerNews Team

Equipo que agrega, cura y analiza historias trending de HackerNews con output estructurado.

### Caso de Uso

- Plataformas de agregación de noticias
- Sistemas de análisis de tendencias
- Herramientas de curación de contenido
- Generadores de newsletters automatizados

### Cómo Funciona

1. **Discover**: HackerNews researcher encuentra historias trending
2. **Read**: Article reader extrae contenido completo de las URLs
3. **Research**: Web searcher encuentra contexto adicional e información relacionada
4. **Synthesize**: El equipo combina todos los hallazgos en artículos estructurados

### Código

```python
# hackernews_team.py
from typing import List

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.team import Team
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.hackernews import HackerNewsTools
from agno.tools.newspaper4k import Newspaper4kTools
from pydantic import BaseModel


class Article(BaseModel):
    title: str
    summary: str
    reference_links: List[str]


hn_researcher = Agent(
    name="HackerNews Researcher",
    model=OpenAIChat(id="gpt-4o"),
    role="Gets top stories from hackernews.",
    tools=[HackerNewsTools()],
)

web_searcher = Agent(
    name="Web Searcher",
    model=OpenAIChat(id="gpt-4o"),
    role="Searches the web for information on a topic",
    tools=[DuckDuckGoTools()],
    add_datetime_to_context=True,
)

article_reader = Agent(
    name="Article Reader",
    role="Reads articles from URLs.",
    tools=[Newspaper4kTools()],
)

hn_team = Team(
    name="HackerNews Team",
    model=OpenAIChat(id="gpt-4o"),
    members=[hn_researcher, web_searcher, article_reader],
    instructions=[
        "First, search hackernews for what the user is asking about.",
        "Then, ask the article reader to read the links for the stories to get more information.",
        "Important: you must provide the article reader with the links to read.",
        "Then, ask the web searcher to search for each story to get more information.",
        "Finally, provide a thoughtful and engaging summary.",
    ],
    output_schema=Article,
    markdown=True,
    show_members_responses=True,
)

hn_team.print_response("Write an article about the top 2 stories on hackernews")
```

### Resultado Esperado

El equipo investigará historias de HackerNews, leerá los artículos completos y buscará contexto adicional. Cada agente contribuye con su capacidad especializada: encontrar historias, extraer contenido de artículos e investigación web.

El output es un objeto Article estructurado con título, resumen completo y links de referencia.

### Variables de Entorno

```bash
export OPENAI_API_KEY=xxx
```

### Dependencias

```bash
pip install -U agno openai ddgs newspaper4k lxml_html_clean
```

---

## 5. Content Team

Equipo de creación de contenido con investigadores y escritores especializados que colaboran para producir artículos de alta calidad.

### Caso de Uso

- Plataformas de creación de contenido
- Sistemas de periodismo automatizado
- Generadores de reportes de investigación
- Pipelines de contenido de marketing

### Cómo Funciona

1. **Research**: Agente investigador busca en la web usando DuckDuckGo
2. **Coordinate**: El líder del equipo coordina la distribución de tareas
3. **Write**: Agente escritor crea contenido claro y atractivo
4. **Integrate**: El equipo combina investigación y escritura en artículos cohesivos

### Código

```python
# content_team.py
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.team import Team
from agno.tools.duckduckgo import DuckDuckGoTools

# Create individual specialized agents
researcher = Agent(
    name="Researcher",
    role="Expert at finding information",
    tools=[DuckDuckGoTools()],
    model=OpenAIChat(id="gpt-4o"),
)

writer = Agent(
    name="Writer",
    role="Expert at writing clear, engaging content",
    model=OpenAIChat(id="gpt-4o"),
)

# Create a team with these agents
content_team = Team(
    name="Content Team",
    members=[researcher, writer],
    instructions="You are a team of researchers and writers that work together to create high-quality content.",
    model=OpenAIChat(id="gpt-4o"),
    show_members_responses=True,
)

# Run the team with a task
content_team.print_response("Create a short article about quantum computing")
```

### Resultado Esperado

El equipo creará un artículo primero investigando el tema a través de búsqueda web, luego escribiendo contenido basado en los hallazgos. El investigador encuentra información relevante y fuentes, mientras el escritor transforma esto en prosa atractiva.

El output muestra respuestas de ambos miembros del equipo para ver cómo colaboran. El artículo final combina investigación precisa con escritura clara y profesional.

### Variables de Entorno

```bash
export OPENAI_API_KEY=xxx
```

### Dependencias

```bash
pip install -U agno openai ddgs
```

---

## Próximos Pasos Sugeridos

- Modificar las queries para crear diferentes tipos de contenido
- Agregar más agentes especializados como editores o fact-checkers
- Ajustar `show_members_responses` para controlar visibilidad de outputs individuales
- Explorar schemas Pydantic personalizados para outputs estructurados
- Experimentar con diferentes modos de equipo: `coordinate`, `collaborate`, `route`, `sequential`

---

## Referencias

- Documentación oficial: https://docs.agno.com
- LLMs.txt: https://docs.agno.com/llms.txt
- Repositorio GitHub: https://github.com/agno-agi/agno
- Cookbooks: https://github.com/agno-agi/agno/tree/main/cookbook
