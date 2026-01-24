import asyncio
from stagehand import AsyncStagehand
import os

# Example: Extracting data from a site
# Ensure you have Chrome installed for local mode, 
# or set BROWSERBASE_API_KEY for cloud mode.

async def main():
    print("🚀 Starting Stagehand Session...")
    
    # Initialize client (checks env vars or defaults to local)
    async with AsyncStagehand() as client:
        
        # Start session (using a fast model for demo)
        # For local, you might not need a model if just navigating, 
        # but 'act'/'observe' need an LLM. 
        # Set OPENAI_API_KEY or similar in env.
        session = await client.sessions.create(
            model_name="openai/gpt-4o" 
        )
        print(f"✅ Session created: {session.id}")
        
        try:
            # Navigate
            url = "https://news.ycombinator.com"
            print(f"🧭 Navigating to {url}...")
            await session.navigate(url)
            
            # Observe
            print("👀 Observing page...")
            observation = await session.observe("find the top story link")
            actions = observation.data.result
            
            if actions:
                print(f"🎯 Action found: {actions[0].description}")
                # We could act here: await session.act(actions[0])
            else:
                print("❌ No actions found.")

            # Extract
            print("📝 Extracting data...")
            data = await session.extract(
                instruction="get the title and points of the top story",
                schema={
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "points": {"type": "integer"}
                    }
                }
            )
            print(f"📊 Extracted: {data.data.result}")
            
        except Exception as e:
            print(f"💥 Error: {e}")
            
        finally:
            await session.end()
            print("👋 Session ended.")

if __name__ == "__main__":
    # Ensure event loop is handled correctly
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
