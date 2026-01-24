# Knowledge & RAG - Retrieval Augmented Generation

AGNO provides a complete RAG system with multiple knowledge sources, vector databases, and embedding providers.

## Quick Start

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.knowledge.pdf import PDFKnowledgeBase
from agno.vectordb.pgvector import PgVector
from agno.embedder.openai import OpenAIEmbedder

# Create knowledge base
knowledge = PDFKnowledgeBase(
    path="documents/",
    vector_db=PgVector(
        db_url="postgresql+psycopg://ai:ai@localhost:5432/ai",
        table_name="pdf_documents",
        embedder=OpenAIEmbedder(id="text-embedding-3-small"),
    ),
)

# Load documents (run once)
knowledge.load()

# Create agent with knowledge
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    knowledge=knowledge,
    search_knowledge=True,  # Auto-search before responding
    markdown=True,
)

agent.print_response("What does the document say about revenue?")
```

## Knowledge Sources

### PDF Knowledge Base
```python
from agno.knowledge.pdf import PDFKnowledgeBase

knowledge = PDFKnowledgeBase(
    path="docs/pdfs/",  # Directory or single file
    vector_db=vector_db,
)
```

### Text/Markdown Files
```python
from agno.knowledge.text import TextKnowledgeBase

knowledge = TextKnowledgeBase(
    path="docs/markdown/",
    vector_db=vector_db,
)
```

### Website/URL
```python
from agno.knowledge.website import WebsiteKnowledgeBase

knowledge = WebsiteKnowledgeBase(
    urls=["https://docs.example.com"],
    max_links=50,
    vector_db=vector_db,
)
```

### JSON
```python
from agno.knowledge.json import JSONKnowledgeBase

knowledge = JSONKnowledgeBase(
    path="data/records.json",
    vector_db=vector_db,
)
```

### CSV
```python
from agno.knowledge.csv import CSVKnowledgeBase

knowledge = CSVKnowledgeBase(
    path="data/sales.csv",
    vector_db=vector_db,
)
```

### Docx
```python
from agno.knowledge.docx import DocxKnowledgeBase

knowledge = DocxKnowledgeBase(
    path="documents/",
    vector_db=vector_db,
)
```

### Combined Knowledge
```python
from agno.knowledge.combined import CombinedKnowledgeBase

knowledge = CombinedKnowledgeBase(
    sources=[
        PDFKnowledgeBase(path="pdfs/", vector_db=vector_db),
        TextKnowledgeBase(path="docs/", vector_db=vector_db),
        WebsiteKnowledgeBase(urls=["https://docs.example.com"], vector_db=vector_db),
    ],
)
```

## Vector Databases

### PgVector (PostgreSQL)
```python
from agno.vectordb.pgvector import PgVector

vector_db = PgVector(
    db_url="postgresql+psycopg://user:pass@localhost:5432/db",
    table_name="documents",
    embedder=OpenAIEmbedder(),
)
```

### LanceDB (Local)
```python
from agno.vectordb.lancedb import LanceDb

vector_db = LanceDb(
    uri="tmp/lancedb",
    table_name="documents",
    embedder=OpenAIEmbedder(),
)
```

### Qdrant
```python
from agno.vectordb.qdrant import Qdrant

vector_db = Qdrant(
    collection="documents",
    url="http://localhost:6333",
    embedder=OpenAIEmbedder(),
)
```

### Pinecone
```python
from agno.vectordb.pinecone import Pinecone

vector_db = Pinecone(
    name="documents",
    api_key="xxx",
    embedder=OpenAIEmbedder(),
)
```

### Weaviate
```python
from agno.vectordb.weaviate import Weaviate

vector_db = Weaviate(
    collection="Documents",
    url="http://localhost:8080",
    embedder=OpenAIEmbedder(),
)
```

## Embedders

### OpenAI
```python
from agno.embedder.openai import OpenAIEmbedder

embedder = OpenAIEmbedder(
    id="text-embedding-3-small",  # or text-embedding-3-large
    dimensions=1536,
)
```

### Cohere
```python
from agno.embedder.cohere import CohereEmbedder

embedder = CohereEmbedder(
    id="embed-english-v3.0",
)
```

### Ollama (Local)
```python
from agno.embedder.ollama import OllamaEmbedder

embedder = OllamaEmbedder(
    id="nomic-embed-text",
)
```

### Google
```python
from agno.embedder.google import GoogleEmbedder

embedder = GoogleEmbedder(
    id="text-embedding-004",
)
```

## Knowledge Filters

Enable agents to filter knowledge searches based on metadata:

```python
# Add metadata when loading
knowledge.load(
    metadata={
        "department": "sales",
        "year": 2024,
    }
)

# Enable agentic filtering
agent = Agent(
    model=model,
    knowledge=knowledge,
    search_knowledge=True,
    enable_agentic_knowledge_filters=True,  # Agent chooses filters
)

# Agent will automatically filter based on query
agent.print_response("Show me sales documents from 2024")
```

### Manual Filtering
```python
# Search with filters
results = knowledge.search(
    query="revenue projections",
    filters={"department": "finance", "year": 2024},
    limit=5,
)
```

## Chunking Strategies

```python
from agno.document.chunking.fixed import FixedSizeChunking
from agno.document.chunking.semantic import SemanticChunking

# Fixed size chunks
knowledge = PDFKnowledgeBase(
    path="docs/",
    vector_db=vector_db,
    chunking_strategy=FixedSizeChunking(
        chunk_size=1000,
        overlap=200,
    ),
)

# Semantic chunking
knowledge = PDFKnowledgeBase(
    path="docs/",
    vector_db=vector_db,
    chunking_strategy=SemanticChunking(
        embedder=OpenAIEmbedder(),
        threshold=0.8,
    ),
)
```

## Agentic RAG

Let the agent decide when and how to search:

```python
agent = Agent(
    model=model,
    knowledge=knowledge,
    search_knowledge=True,  # Auto-search
    
    # Or manual control via tools
    tools=[knowledge.as_tool()],  # Agent calls search explicitly
    
    # Advanced options
    num_documents=5,  # Number of results
    enable_agentic_knowledge_filters=True,  # Agent-controlled filters
)
```

## Knowledge in Teams

```python
from agno.team import Team

# Shared knowledge for team
team = Team(
    name="ResearchTeam",
    mode="coordinate",
    model=model,
    members=[analyst, advisor],
    knowledge=knowledge,
    search_knowledge=True,
)
```

## Knowledge Management

### Loading Documents
```python
# Initial load
knowledge.load()

# Incremental load (add new docs)
knowledge.load(upsert=True)

# Recreate from scratch
knowledge.load(recreate=True)
```

### Document Operations
```python
# Add single document
knowledge.add_document(document)

# Search
results = knowledge.search("query", limit=5)

# Get stats
stats = knowledge.get_stats()
print(f"Documents: {stats['document_count']}")
```

## Complete Example

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.knowledge.combined import CombinedKnowledgeBase
from agno.knowledge.pdf import PDFKnowledgeBase
from agno.knowledge.website import WebsiteKnowledgeBase
from agno.vectordb.pgvector import PgVector
from agno.embedder.openai import OpenAIEmbedder
from agno.db.postgres import PostgresDb

# Vector database
vector_db = PgVector(
    db_url="postgresql+psycopg://ai:ai@localhost:5432/ai",
    table_name="company_knowledge",
    embedder=OpenAIEmbedder(id="text-embedding-3-small"),
)

# Combined knowledge sources
knowledge = CombinedKnowledgeBase(
    sources=[
        PDFKnowledgeBase(
            path="company_docs/",
            vector_db=vector_db,
        ),
        WebsiteKnowledgeBase(
            urls=["https://company.com/docs"],
            max_links=100,
            vector_db=vector_db,
        ),
    ],
)

# Load once
knowledge.load()

# Agent database
db = PostgresDb(db_url="postgresql+psycopg://ai:ai@localhost:5432/ai")

# Knowledge-powered agent
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    knowledge=knowledge,
    search_knowledge=True,
    enable_agentic_knowledge_filters=True,
    db=db,
    add_history_to_context=True,
    instructions=[
        "Use the knowledge base to answer questions",
        "Always cite your sources",
        "If information is not found, say so clearly",
    ],
    markdown=True,
)

# Interactive use
agent.print_response("What is our refund policy?")
agent.print_response("Summarize the Q3 financial report")
```

## Knowledge in AgentOS

```python
from agno.os import AgentOS

# Knowledge is automatically managed
agent_os = AgentOS(
    agents=[agent],
    knowledge_bases=[knowledge],  # Expose in UI
)

app = agent_os.get_app()

# Knowledge management endpoints available at:
# GET /knowledge
# POST /knowledge/upload
# DELETE /knowledge/{id}
```

## Best Practices

1. **Choose appropriate chunk sizes:**
   - Small chunks (500 tokens): Better precision, more API calls
   - Large chunks (2000 tokens): More context, may include noise

2. **Use metadata for filtering:**
   - Add department, date, type metadata
   - Enable agentic filtering for natural queries

3. **Hybrid search:**
   - Combine vector similarity with keyword search
   - Use reranking for better results

4. **Regular updates:**
   - Schedule knowledge.load(upsert=True) for new docs
   - Monitor knowledge freshness

5. **Test retrieval quality:**
   - Evaluate search results before production
   - Adjust chunk size and overlap as needed
