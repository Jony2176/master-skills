# Context Engineering

AGNO provides comprehensive control over how context is built for agents, including system messages, history, knowledge, and user messages.

## System Message

### Auto-Generated Components

The system message is automatically built from:

1. **Description** - Agent's identity
2. **Instructions** - Behavioral guidelines
3. **Additional Context** - Extra information
4. **Tool Instructions** - When tools are present
5. **Agentic Memory Instructions** - When memory is enabled
6. **Knowledge Filter Instructions** - When knowledge filters are enabled

```python
agent = Agent(
    model=model,
    description="You are a financial advisor",
    instructions=[
        "Always provide balanced advice",
        "Cite sources when possible",
        "Recommend consulting professionals for major decisions",
    ],
    additional_context="Today's date is 2025-01-15",
)
```

### Manual System Message

Override automatic generation:

```python
agent = Agent(
    model=model,
    system_message="You are a helpful assistant. Be concise.",
)
```

### Disable System Message

For models that don't support system messages:

```python
agent = Agent(
    model=model,
    build_context=False,
    system_message=None,
    markdown=False,  # markdown=True adds system message
)
```

## Datetime Context

```python
agent = Agent(
    model=model,
    add_datetime_to_context=True,  # Adds current date/time
)

# System message includes:
# "The current time is 2025-01-15 14:30:00 UTC"
```

## Chat History

### Enable History from Database

```python
from agno.db.sqlite import SQLiteDb

agent = Agent(
    model=model,
    db=SQLiteDb(db_file="tmp/agent.db"),
    add_history_to_context=True,
    num_history_runs=5,  # Last 5 exchanges
)

# Conversation with history
agent.print_response("My name is John", session_id="user_123")
agent.print_response("What's my name?", session_id="user_123")  # Remembers!
```

### Managing Tool Calls in History

Limit tool calls to reduce context size:

```python
agent = Agent(
    model=model,
    db=db,
    add_history_to_context=True,
    max_tool_calls_from_history=3,  # Only last 3 tool calls
)
```

## User Message Context

### Knowledge in User Message

```python
agent = Agent(
    model=model,
    knowledge=knowledge_base,
    add_knowledge_to_context=True,  # Add to user message
)

# User message includes:
# "What is the refund policy?
# 
# Use the following references from the knowledge base if it helps:
# <references>
# - Reference 1: Refunds are processed within 7 days...
# - Reference 2: To request a refund, contact support...
# </references>"
```

### Dependencies in User Message

```python
agent = Agent(
    model=model,
    add_dependencies_to_context=True,
)

response = agent.run(
    "Process the order",
    dependencies={"user_id": "123", "order_id": "456"}
)

# User message includes:
# "Process the order
# 
# <additional context>
# {"user_id": "123", "order_id": "456"}
# </additional context>"
```

## Tool Instructions

Automatically added when tools are present:

```python
from agno.tools.slack import SlackTools

slack_tools = SlackTools(
    instructions=[
        "Use send_message for new messages",
        "Use send_message_thread for replies",
    ],
    add_instructions=True,
)

agent = Agent(
    model=model,
    tools=[slack_tools],
)

# System message includes tool-specific instructions
```

## Agentic Memory Instructions

When agentic memory is enabled:

```python
agent = Agent(
    model=model,
    db=db,
    enable_agentic_memory=True,
)

# System message includes:
# "<updating_user_memories>
# - You have access to the `update_user_memory` tool...
# - If the user's message includes information that should be captured...
# </updating_user_memories>"
```

## Knowledge Filter Instructions

When agentic knowledge filters are enabled:

```python
agent = Agent(
    model=model,
    knowledge=knowledge_base,
    search_knowledge=True,
    enable_agentic_knowledge_filters=True,
)

# System message includes:
# "The knowledge base contains documents with these metadata filters: [filter1, filter2]
# Always use filters when the user query indicates specific metadata.
# Examples:
# 1. If the user asks about a specific person..."
```

## Context Structure

Example of full context structure:

```
SYSTEM MESSAGE:
├── Description: "You are a financial advisor..."
├── Instructions: "1. Always provide balanced advice..."
├── Additional Context: "Current date: 2025-01-15"
├── Datetime: "The current time is..."
├── Tool Instructions: "Use search_knowledge to find..."
├── Memory Instructions: "<updating_user_memories>..."
└── Knowledge Instructions: "The knowledge base contains..."

USER MESSAGE:
├── User Input: "What's the best investment strategy?"
├── Knowledge References: "<references>...</references>"
└── Dependencies: "<additional context>{"user_id": "123"}</additional context>"

HISTORY (from database):
├── [User]: "My risk tolerance is moderate"
├── [Assistant]: "Based on your moderate risk..."
├── [User]: "I have $10,000 to invest"
└── [Assistant]: "With $10,000 and moderate risk..."
```

## Best Practices

### 1. Structured Instructions

```python
from textwrap import dedent

instructions = dedent("""
    # ROLE
    You are a senior financial advisor with 15+ years experience.
    
    # OBJECTIVE
    Help users make informed investment decisions.
    
    # BEHAVIOR
    - Always explain risks
    - Cite sources for data
    - Recommend professional consultation for large amounts
    
    # RESPONSE FORMAT
    1. Analysis
    2. Recommendations
    3. Risk considerations
    4. Next steps
""")

agent = Agent(
    model=model,
    instructions=[instructions],
)
```

### 2. Context Size Management

```python
agent = Agent(
    model=model,
    db=db,
    add_history_to_context=True,
    num_history_runs=3,  # Limit history
    max_tool_calls_from_history=2,  # Limit tool calls
    num_documents=3,  # Limit knowledge results
)
```

### 3. Dynamic Context

```python
def get_dynamic_context() -> str:
    """Generate context based on current state."""
    return f"""
    Current user: {get_current_user()}
    Account balance: ${get_balance()}
    Active orders: {get_active_orders()}
    """

agent = Agent(
    model=model,
    additional_context=get_dynamic_context(),
)
```

### 4. Session-Specific Context

```python
def run_with_context(user_input: str, user_data: dict):
    return agent.run(
        user_input,
        session_state={
            "user_tier": user_data["tier"],
            "preferences": user_data["prefs"],
        },
        dependencies={
            "account_id": user_data["id"],
        }
    )
```

## Complete Example

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.db.postgres import PostgresDb
from agno.knowledge.pdf import PDFKnowledgeBase
from agno.vectordb.pgvector import PgVector
from agno.tools.duckduckgo import DuckDuckGoTools
from textwrap import dedent

# Database
db = PostgresDb(db_url="postgresql+psycopg://ai:ai@localhost:5432/ai")

# Knowledge
knowledge = PDFKnowledgeBase(
    path="company_docs/",
    vector_db=PgVector(db_url="...", table_name="docs"),
)

# Fully configured agent
agent = Agent(
    # Model
    model=OpenAIChat(id="gpt-4o"),
    
    # Identity
    description="You are a senior customer support specialist",
    instructions=dedent("""
        # ROLE
        Expert customer support for TechCorp products.
        
        # PROCESS
        1. Understand the customer's issue
        2. Search knowledge base for solutions
        3. If needed, search web for additional info
        4. Provide clear, step-by-step resolution
        
        # TONE
        - Professional but friendly
        - Patient and empathetic
        - Solution-focused
    """),
    
    # Tools
    tools=[DuckDuckGoTools()],
    
    # Knowledge
    knowledge=knowledge,
    search_knowledge=True,
    add_knowledge_to_context=True,
    enable_agentic_knowledge_filters=True,
    num_documents=5,
    
    # Memory
    db=db,
    add_history_to_context=True,
    num_history_runs=5,
    max_tool_calls_from_history=3,
    enable_agentic_memory=True,
    
    # Context
    add_datetime_to_context=True,
    additional_context="Company: TechCorp | Support Hours: 9-5 EST",
    add_dependencies_to_context=True,
    
    # Output
    markdown=True,
    show_tool_calls=True,
)

# Use with full context
agent.print_response(
    "I can't connect to my device",
    session_id="ticket_12345",
    dependencies={
        "customer_id": "C-789",
        "product": "SmartHub Pro",
        "warranty_status": "active",
    }
)
```
