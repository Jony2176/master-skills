---
name: stagehand-v3
description: Expert knowledge for using Stagehand v3 - the AI-driven programmable web browser framework. Use this skill when the user wants to build robust, self-healing web automation or scraping agents that mix code and AI.
---

# Stagehand v3

Stagehand is an SDK that allows you to control web browsers with both natural language (AI) and standard code. It is designed to be robust ("self-healing") and works with local browsers or cloud infrastructure (Browserbase).

## 📦 Installation

```bash
uv pip install stagehand
# or
pip install stagehand
```

## 🚀 Core Concepts

1.  **Navigate**: Go to a URL.
2.  **Observe**: Ask the AI to find possible actions on the page (e.g., "find the login button").
3.  **Act**: Perform an action (click, type) using natural language or an action object from `observe`.
4.  **Extract**: Get structured data from the page using a schema.
5.  **Execute**: Run a high-level autonomous agent for multi-step tasks.

## 📝 Usage Pattern

Stagehand is **async** by default. You should use `AsyncStagehand` inside an `asyncio` loop.

### Basic Skeleton

```python
import asyncio
from stagehand import AsyncStagehand

async def main():
    # 1. Initialize Client (uses env vars BROWSERBASE_API_KEY, etc. or local)
    async with AsyncStagehand() as client:
        
        # 2. Start Session (can specify model like 'openai/gpt-4o' or 'google/gemini-2.0-flash')
        session = await client.sessions.create(model_name="openai/gpt-4o")
        
        try:
            # 3. Navigate
            await session.navigate("https://example.com")
            
            # 4. Act (Direct instruction)
            await session.act("click the 'About' link")
            
            # 5. Extract (Structured Data)
            data = await session.extract(
                instruction="extract the company mission",
                schema={
                    "type": "object",
                    "properties": {
                        "mission": {"type": "string"}
                    }
                }
            )
            print(data.data.result)
            
        finally:
            # Always close the session
            await session.end()

if __name__ == "__main__":
    asyncio.run(main())
```

## ⚙️ Configuration

You can run Stagehand locally (Chrome) or remotely (Browserbase).

### Local Mode (Default if no Browserbase keys)
Just ensure Chrome is installed.
```python
client = AsyncStagehand() # Checks for local chrome automatically
```

### Browserbase Cloud Mode
Set environment variables:
- `BROWSERBASE_API_KEY`
- `BROWSERBASE_PROJECT_ID`
- `MODEL_API_KEY` (OpenAI, Anthropic, etc.)

Or pass them explicitly:
```python
client = AsyncStagehand(
    browserbase_api_key="...",
    browserbase_project_id="...",
    model_api_key="..."
)
```

### Supported Models
Stagehand works with any LLM supported by the provider mechanism. Common formats:
- `openai/gpt-4o`
- `anthropic/claude-3-5-sonnet-20240620`
- `google/gemini-1.5-pro-latest`
- `google/gemini-2.0-flash-exp`

## 🧠 Advanced: Observe & Act Loop

For more complex logic, inspect the page first:

```python
# Create session
session = await client.sessions.create(model_name="openai/gpt-4o")

# Observe
observation = await session.observe("find the 'Next Page' button")
actions = observation.data.result

if actions:
    # Use the first found action
    target_action = actions[0]
    print(f"Clicking: {target_action.description}")
    
    # Pass the concrete action object (more reliable than re-prompting)
    await session.act(target_action)
```

## 🔍 Advanced: Execute (Autonomous Agent)

Give the AI a high-level goal and let it figure out the steps:

```python
result = await session.execute(
    execute_options={
        "instruction": "Find the CEO's name on this site",
        "max_steps": 5
    },
    agent_config={
        "model": "openai/gpt-4o" # Agent model can differ from session model
    }
)
print(result.data.result.message)
```

## 🛠 Troubleshooting

- **429 Errors**: Rate limits from the LLM provider. Stagehand retries automatically but handle `stagehand.RateLimitError` if needed.
- **Chrome Not Found**: Set `CHROME_PATH` env var to your local chrome executable.
- **Debug Logs**: Set `STAGEHAND_LOG=debug` env var to see what's happening under the hood.
