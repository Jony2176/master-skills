# Teams - Multi-Agent Orchestration

Teams enable multiple agents to collaborate on complex tasks with different coordination strategies.

## Team Modes

### 1. Coordinate Mode (Default)
A leader agent coordinates and delegates tasks to members:

```python
from agno.agent import Agent
from agno.team import Team
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools

model = OpenAIChat(id="gpt-4o")

researcher = Agent(
    name="Researcher",
    role="Research specialist who gathers information",
    model=model,
    tools=[DuckDuckGoTools()],
)

writer = Agent(
    name="Writer",
    role="Content writer who creates engaging articles",
    model=model,
)

editor = Agent(
    name="Editor",
    role="Editor who reviews and improves content",
    model=model,
)

team = Team(
    name="ContentTeam",
    mode="coordinate",
    model=model,  # Leader model
    members=[researcher, writer, editor],
    instructions=[
        "Coordinate the team to complete content tasks",
        "1. Have Researcher gather information first",
        "2. Then have Writer create the content",
        "3. Finally have Editor review and polish",
    ],
    show_members_responses=True,
    markdown=True,
)

team.print_response("Write a blog post about AI in healthcare", stream=True)
```

### 2. Route Mode
Routes the request to the single best agent:

```python
from agno.team import Team

tech_expert = Agent(name="TechExpert", role="Technology specialist")
finance_expert = Agent(name="FinanceExpert", role="Finance specialist")
legal_expert = Agent(name="LegalExpert", role="Legal specialist")

router_team = Team(
    name="ExpertRouter",
    mode="route",
    model=model,
    members=[tech_expert, finance_expert, legal_expert],
    instructions=[
        "Analyze the question and route to the best expert",
        "Tech questions go to TechExpert",
        "Finance questions go to FinanceExpert",
        "Legal questions go to LegalExpert",
    ],
)

# Routes to TechExpert
router_team.print_response("How does blockchain work?")

# Routes to FinanceExpert  
router_team.print_response("Should I invest in index funds?")
```

### 3. Collaborate Mode
All agents work together and contribute:

```python
team = Team(
    name="BrainstormTeam",
    mode="collaborate",
    model=model,
    members=[creative_agent, analytical_agent, practical_agent],
    instructions=[
        "All members should contribute their perspectives",
        "Build on each other's ideas",
        "Reach a consensus",
    ],
    show_members_responses=True,
)

team.print_response("Brainstorm marketing strategies for our new product")
```

## Team Configuration

### Basic Parameters

```python
team = Team(
    # Identity
    name="MyTeam",
    id="my-team",  # Required for AgentOS
    description="A team that does X",
    
    # Mode
    mode="coordinate",  # coordinate | route | collaborate
    
    # Model (for leader/coordinator)
    model=OpenAIChat(id="gpt-4o"),
    
    # Members
    members=[agent1, agent2, agent3],
    
    # Instructions
    instructions=[
        "Instruction 1",
        "Instruction 2",
    ],
    
    # Output
    markdown=True,
    show_members_responses=True,  # Show individual member responses
    
    # Persistence
    db=PostgresDb(db_url="..."),
    
    # Retry logic
    retries=3,
    exponential_backoff=True,
)
```

### Advanced Parameters

```python
team = Team(
    # History
    add_history_to_context=True,
    num_history_runs=5,
    
    # Structured output
    output_schema=MyOutputModel,  # Pydantic model
    
    # Context
    add_datetime_to_context=True,
    additional_context="Extra context here",
    
    # Hooks
    pre_hooks=[validate_input],
    post_hooks=[format_output],
    run_pre_hooks_in_background=False,
    run_post_hooks_in_background=True,
    
    # Debug
    debug_mode=True,
    show_tool_calls=True,
)
```

## Team with Memory

```python
from agno.db.postgres import PostgresDb

db = PostgresDb(db_url="postgresql+psycopg://ai:ai@localhost:5432/ai")

team = Team(
    name="MemoryTeam",
    mode="coordinate",
    model=model,
    members=[researcher, writer],
    db=db,
    add_history_to_context=True,
    num_history_runs=5,
)

# First conversation
team.print_response("Research AI trends", session_id="session_123")

# Continues from previous context
team.print_response("Now write a summary based on that research", session_id="session_123")
```

## Team with Shared Knowledge

```python
from agno.knowledge.pdf import PDFKnowledgeBase
from agno.vectordb.pgvector import PgVector

knowledge = PDFKnowledgeBase(
    path="docs/",
    vector_db=PgVector(
        db_url="postgresql+psycopg://ai:ai@localhost:5432/ai",
        table_name="team_knowledge",
    ),
)

team = Team(
    name="KnowledgeTeam",
    mode="coordinate",
    model=model,
    members=[analyst, advisor],
    knowledge=knowledge,
    search_knowledge=True,
)

knowledge.load()  # Index documents
team.print_response("What are our Q3 revenue projections?")
```

## Nested Teams

```python
# Sub-team for research
research_team = Team(
    name="ResearchTeam",
    mode="collaborate",
    model=model,
    members=[web_researcher, data_analyst],
)

# Sub-team for writing
writing_team = Team(
    name="WritingTeam",
    mode="coordinate",
    model=model,
    members=[writer, editor],
)

# Master team that coordinates sub-teams
master_team = Team(
    name="MasterTeam",
    mode="coordinate",
    model=OpenAIChat(id="gpt-4o"),  # More capable model for coordination
    members=[research_team, writing_team],
    instructions=[
        "First, have ResearchTeam gather and analyze data",
        "Then, have WritingTeam create the final content",
    ],
)

master_team.print_response("Create a comprehensive report on renewable energy")
```

## Team CLI App

```python
team = Team(
    name="AssistantTeam",
    mode="coordinate",
    model=model,
    members=[researcher, advisor],
)

# Interactive CLI
team.cli_app(
    input="Hello! How can we help you today?",
    user="User",
    emoji="👥",
    stream=True,
)
```

## Team with Guardrails

```python
from agno.run.team import RunOutput

def input_validation(message: str) -> str:
    """Validate user input before processing."""
    if len(message) < 10:
        raise ValueError("Message too short")
    return message

def output_formatting(run_output: RunOutput) -> None:
    """Format the team's output."""
    run_output.content = f"📋 Team Response:\n\n{run_output.content}"

team = Team(
    name="SafeTeam",
    mode="coordinate",
    model=model,
    members=[agent1, agent2],
    pre_hooks=[input_validation],
    post_hooks=[output_formatting],
)
```

## Async Teams

```python
import asyncio

async def run_team():
    team = Team(
        name="AsyncTeam",
        mode="coordinate",
        model=model,
        members=[researcher, writer],
    )
    
    # Non-streaming
    response = await team.arun("Research AI trends")
    print(response.content)
    
    # Streaming
    async for event in team.arun("Write a report", stream=True):
        print(event.content, end="")

asyncio.run(run_team())
```

## Team Patterns

### Research & Report Pattern

```python
research_team = Team(
    name="ResearchReportTeam",
    mode="coordinate",
    model=model,
    members=[
        Agent(name="Researcher", tools=[DuckDuckGoTools()], 
              instructions=["Find relevant, current information"]),
        Agent(name="Analyst", 
              instructions=["Analyze and synthesize findings"]),
        Agent(name="Writer", 
              instructions=["Create clear, structured reports"]),
    ],
    instructions=[
        "1. Researcher gathers information on the topic",
        "2. Analyst processes and identifies key insights",
        "3. Writer creates the final report",
    ],
)
```

### Review & Approval Pattern

```python
review_team = Team(
    name="ReviewTeam",
    mode="coordinate",
    model=model,
    members=[
        Agent(name="Reviewer1", instructions=["Review for accuracy"]),
        Agent(name="Reviewer2", instructions=["Review for completeness"]),
        Agent(name="Approver", instructions=["Make final decision"]),
    ],
    instructions=[
        "All reviewers analyze the content independently",
        "Approver considers all feedback and makes final call",
    ],
)
```

### Debate & Consensus Pattern

```python
debate_team = Team(
    name="DebateTeam",
    mode="collaborate",
    model=model,
    members=[
        Agent(name="Advocate", instructions=["Argue for the position"]),
        Agent(name="Critic", instructions=["Challenge and critique"]),
        Agent(name="Moderator", instructions=["Synthesize and find consensus"]),
    ],
    instructions=[
        "Advocate presents supporting arguments",
        "Critic raises counterpoints",
        "Moderator synthesizes into balanced conclusion",
    ],
)
```

## Running Teams in AgentOS

```python
from agno.os import AgentOS

agent_os = AgentOS(
    agents=[researcher, writer],
    teams=[content_team, review_team],
)

app = agent_os.get_app()

# Teams available at:
# POST /teams/content-team/runs
# POST /teams/review-team/runs
```
