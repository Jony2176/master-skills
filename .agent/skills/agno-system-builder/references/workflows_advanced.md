# Workflows - Sequential and Conditional Execution

Workflows provide structured, multi-step execution with fine-grained control over each step.

## Basic Workflow

```python
from agno.agent import Agent
from agno.workflow import Workflow
from agno.workflow.step import Step
from agno.models.openai import OpenAIChat
from agno.db.sqlite import SqliteDb

db = SqliteDb(db_file="tmp/workflow.db")
model = OpenAIChat(id="gpt-4o")

# Define agents
researcher = Agent(
    name="Researcher",
    model=model,
    instructions=["Research the topic thoroughly"],
)

writer = Agent(
    name="Writer",
    model=model,
    instructions=["Write engaging content based on research"],
)

# Create steps
research_step = Step(
    name="Research",
    agent=researcher,
)

writing_step = Step(
    name="Writing",
    agent=writer,
)

# Create workflow
workflow = Workflow(
    id="content-workflow",
    name="Content Creation Workflow",
    steps=[research_step, writing_step],
    db=db,
)

# Run workflow
response = workflow.run("Create content about quantum computing")
print(response.content)
```

## Workflow with Custom Functions

```python
from agno.workflow.step import Step, StepInput, StepOutput

def analyze_data(step_input: StepInput) -> StepOutput:
    """Custom function step."""
    data = step_input.input
    # Process data
    analysis = f"Analysis of: {data}"
    return StepOutput(content=analysis)

def generate_report(step_input: StepInput) -> StepOutput:
    """Generate report from previous step."""
    previous = step_input.previous_output.content
    report = f"Report based on: {previous}"
    return StepOutput(content=report)

workflow = Workflow(
    name="AnalysisWorkflow",
    steps=[
        Step(name="Analyze", function=analyze_data),
        Step(name="Report", function=generate_report),
    ],
)
```

## Workflow History

Enable continuous execution with context from previous runs:

```python
workflow = Workflow(
    name="ContinuousWorkflow",
    steps=[research_step, writing_step],
    db=db,
    add_workflow_history_to_steps=True,  # All steps get history
    num_history_runs=5,  # Last 5 runs
)

# First run
workflow.run("Write about AI", session_id="session_123")

# Second run - has context from first
workflow.run("Expand on the previous content", session_id="session_123")
```

### Step-Level History Control

```python
# Only specific steps get history
writing_step = Step(
    name="Writing",
    agent=writer,
    add_workflow_history=True,  # Override workflow setting
    num_history_runs=3,
)

research_step = Step(
    name="Research",
    agent=researcher,
    add_workflow_history=False,  # No history for this step
)
```

### Access History in Functions

```python
def analyze_with_history(step_input: StepInput) -> StepOutput:
    # Get structured history
    history_tuples = step_input.get_workflow_history(num_runs=3)
    for user_input, workflow_output in history_tuples:
        print(f"Previous input: {user_input}")
        print(f"Previous output: {workflow_output}")
    
    # Get formatted context string
    context = step_input.get_workflow_history_context(num_runs=3)
    
    return StepOutput(content="Analysis complete")
```

## Conditional Steps

```python
from agno.workflow.step import Step, StepInput, StepOutput

def check_quality(step_input: StepInput) -> StepOutput:
    """Check if content meets quality standards."""
    content = step_input.previous_output.content
    
    if len(content) < 100:
        return StepOutput(
            content="Content too short",
            goto_step="Rewrite"  # Jump to rewrite step
        )
    
    return StepOutput(content=content)

workflow = Workflow(
    name="QualityWorkflow",
    steps=[
        Step(name="Draft", agent=writer),
        Step(name="QualityCheck", function=check_quality),
        Step(name="Rewrite", agent=rewriter),  # Only if quality check fails
        Step(name="Publish", agent=publisher),
    ],
)
```

## Parallel Steps

```python
import asyncio
from agno.workflow import Workflow
from agno.workflow.step import Step

async def parallel_research():
    workflow = Workflow(
        name="ParallelResearch",
        steps=[
            Step(name="WebResearch", agent=web_researcher),
            Step(name="DataAnalysis", agent=data_analyst),
        ],
        parallel=True,  # Run steps in parallel
    )
    
    response = await workflow.arun("Research market trends")
    return response

asyncio.run(parallel_research())
```

## Workflow with Teams

```python
research_team = Team(
    name="ResearchTeam",
    mode="collaborate",
    members=[web_researcher, academic_researcher],
)

writing_team = Team(
    name="WritingTeam",
    mode="coordinate",
    members=[writer, editor],
)

workflow = Workflow(
    name="TeamWorkflow",
    steps=[
        Step(name="Research", team=research_team),
        Step(name="Write", team=writing_team),
    ],
)
```

## Workflow State

Pass data between steps using session_state:

```python
from agno.workflow.step import StepInput, StepOutput

def collect_data(step_input: StepInput) -> StepOutput:
    # Store data in session state
    step_input.session_state["collected_data"] = {
        "items": ["item1", "item2"],
        "count": 2
    }
    return StepOutput(content="Data collected")

def process_data(step_input: StepInput) -> StepOutput:
    # Retrieve from session state
    data = step_input.session_state.get("collected_data", {})
    items = data.get("items", [])
    return StepOutput(content=f"Processed {len(items)} items")

workflow = Workflow(
    name="StatefulWorkflow",
    steps=[
        Step(name="Collect", function=collect_data),
        Step(name="Process", function=process_data),
    ],
)

# Run with initial state
workflow.run("Start", session_state={"user_id": "123"})
```

## Workflow Dependencies

```python
def step_with_deps(step_input: StepInput) -> StepOutput:
    # Access dependencies
    api_key = step_input.dependencies.get("api_key")
    base_url = step_input.dependencies.get("base_url")
    
    # Use dependencies
    return StepOutput(content=f"Using API at {base_url}")

workflow = Workflow(
    name="DependencyWorkflow",
    steps=[Step(name="APIStep", function=step_with_deps)],
)

workflow.run(
    "Process data",
    dependencies={
        "api_key": "sk-xxx",
        "base_url": "https://api.example.com"
    }
)
```

## Error Handling

```python
from agno.workflow.step import StepOutput

def safe_step(step_input: StepInput) -> StepOutput:
    try:
        # Risky operation
        result = external_api_call()
        return StepOutput(content=result)
    except Exception as e:
        return StepOutput(
            content=f"Error: {e}",
            error=True,
            goto_step="ErrorHandler"
        )

def error_handler(step_input: StepInput) -> StepOutput:
    error = step_input.previous_output.content
    # Log error, notify, retry, etc.
    return StepOutput(content=f"Handled error: {error}")

workflow = Workflow(
    name="RobustWorkflow",
    steps=[
        Step(name="RiskyStep", function=safe_step),
        Step(name="NextStep", agent=processor),
        Step(name="ErrorHandler", function=error_handler),
    ],
)
```

## Streaming Workflows

```python
async def stream_workflow():
    workflow = Workflow(
        name="StreamWorkflow",
        steps=[research_step, writing_step],
    )
    
    async for event in workflow.arun("Topic", stream=True):
        if event.step_name:
            print(f"\n[{event.step_name}]")
        print(event.content, end="")

asyncio.run(stream_workflow())
```

## Workflow in AgentOS

```python
from agno.os import AgentOS

workflow = Workflow(
    id="content-workflow",  # Required for AgentOS
    name="Content Workflow",
    steps=[research_step, writing_step],
    db=db,
)

agent_os = AgentOS(
    workflows=[workflow],
)

app = agent_os.get_app()

# Available at: POST /workflows/content-workflow/runs
```

## Complete Example

```python
from agno.agent import Agent
from agno.workflow import Workflow
from agno.workflow.step import Step, StepInput, StepOutput
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.db.postgres import PostgresDb
from pydantic import BaseModel

# Database
db = PostgresDb(db_url="postgresql+psycopg://ai:ai@localhost:5432/ai")
model = OpenAIChat(id="gpt-4o")

# Output schema
class BlogPost(BaseModel):
    title: str
    content: str
    tags: list[str]

# Agents
researcher = Agent(
    name="Researcher",
    model=model,
    tools=[DuckDuckGoTools()],
    instructions=["Find accurate, current information"],
)

writer = Agent(
    name="Writer",
    model=model,
    instructions=["Write engaging blog posts"],
    output_schema=BlogPost,
)

# Quality check function
def quality_check(step_input: StepInput) -> StepOutput:
    post = step_input.previous_output.content
    
    if isinstance(post, BlogPost):
        if len(post.content) < 500:
            return StepOutput(
                content="Content too short, needs expansion",
                goto_step="Expand"
            )
        if len(post.tags) < 3:
            post.tags.extend(["blog", "article"])
    
    return StepOutput(content=post)

# Expansion agent
expander = Agent(
    name="Expander",
    model=model,
    instructions=["Expand and enrich the content"],
    output_schema=BlogPost,
)

# Workflow
content_workflow = Workflow(
    id="blog-workflow",
    name="Blog Creation Workflow",
    steps=[
        Step(name="Research", agent=researcher),
        Step(name="Write", agent=writer),
        Step(name="QualityCheck", function=quality_check),
        Step(name="Expand", agent=expander),
    ],
    db=db,
    add_workflow_history_to_steps=True,
    num_history_runs=3,
)

# Run
response = content_workflow.run(
    "Write a blog post about sustainable technology",
    session_id="blog_session_1"
)

if isinstance(response.content, BlogPost):
    print(f"Title: {response.content.title}")
    print(f"Tags: {response.content.tags}")
    print(f"Content: {response.content.content[:200]}...")
```
