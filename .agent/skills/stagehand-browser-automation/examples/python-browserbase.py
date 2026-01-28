"""
Stagehand Python - Browserbase Cloud Example

The Python SDK connects to Browserbase cloud or a local Stagehand server.

Run with: python python-browserbase.py

Requirements:
- pip install stagehand
- BROWSERBASE_API_KEY in environment
- BROWSERBASE_PROJECT_ID in environment  
- MODEL_API_KEY in environment (OpenAI, Gemini, etc.)
"""

import asyncio
import os
from stagehand import AsyncStagehand


async def main():
    # Create client - uses environment variables by default
    client = AsyncStagehand(
        browserbase_api_key=os.getenv("BROWSERBASE_API_KEY"),
        browserbase_project_id=os.getenv("BROWSERBASE_PROJECT_ID"),
        model_api_key=os.getenv("MODEL_API_KEY"),
    )

    # Start a browser session
    session = await client.sessions.create(
        model_name="openai/gpt-4o"  # or "google/gemini-2.0-flash"
    )
    
    print(f"Session started: {session.id}")

    try:
        # Navigate to a page
        await session.navigate(url="https://news.ycombinator.com")
        print("Navigated to Hacker News")

        # Observe available actions
        observe_response = await session.observe(
            instruction="find the link to the first story"
        )
        
        results = observe_response.data.result
        print(f"Found {len(results)} actions")

        if results:
            # Act on the first result
            action = results[0].to_dict(exclude_none=True)
            print(f"Acting on: {action.get('description')}")
            
            act_response = await session.act(input=action)
            print(f"Act result: {act_response.data.result.message}")

        # Extract data
        extract_response = await session.extract(
            instruction="extract the page title and main heading",
            schema={
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "heading": {"type": "string"},
                },
            },
        )
        
        print(f"Extracted: {extract_response.data.result}")

        # Run autonomous agent for complex tasks
        execute_response = await session.execute(
            execute_options={
                "instruction": "Go back to the homepage and find the 'new' link",
                "max_steps": 5,
            },
            agent_config={"model": "openai/gpt-4o"},
            timeout=120.0,
        )
        
        print(f"Agent result: {execute_response.data.result.message}")

    finally:
        # Always end the session
        await session.end()
        print("Session ended")


if __name__ == "__main__":
    asyncio.run(main())
