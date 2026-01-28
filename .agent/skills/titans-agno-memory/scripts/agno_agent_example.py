#!/usr/bin/env python3
"""
AGNO Agent with Titans Memory - Complete Example
=================================================

Interactive agent with persistent neural memory using Titans.

Requirements:
    pip install agno openai httpx python-dotenv

Environment:
    OPENROUTER_API_KEY: Your OpenRouter API key
    TITANS_API: Titans API URL (default: http://168.231.98.115:8888)

Usage:
    python agno_agent_example.py
"""

import os
import httpx
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools import tool

load_dotenv()

# ============================================
# Configuration
# ============================================

TITANS_API = os.getenv("TITANS_API", "http://168.231.98.115:8888")
MODEL_ID = os.getenv("MODEL_ID", "google/gemini-2.5-flash")

# ============================================
# Memory Tools
# ============================================

@tool
def store_memory(text: str) -> str:
    """
    Store important information in long-term memory.
    Use for: user preferences, important facts, dates, names, etc.
    
    Args:
        text: Information to remember
    
    Returns:
        Confirmation message with item count
    """
    try:
        response = httpx.post(
            f"{TITANS_API}/store",
            json={"text": text},
            timeout=10.0
        )
        response.raise_for_status()
        data = response.json()
        return f"✅ Stored successfully. Total items in memory: {data['items']}"
    except httpx.HTTPError as e:
        return f"❌ Failed to store: {str(e)}"
    except Exception as e:
        return f"❌ Error: {str(e)}"

@tool
def query_memory(search_term: str = "") -> str:
    """
    Query stored memories. Returns all memories or filtered by search term.
    
    Args:
        search_term: Optional term to filter memories (empty = return all)
    
    Returns:
        List of matching memories
    """
    try:
        response = httpx.get(f"{TITANS_API}/memory", timeout=10.0)
        response.raise_for_status()
        data = response.json()
        
        if data['count'] == 0:
            return "📭 Memory is empty. No information stored yet."
        
        items = data['items']
        
        # Filter if search term provided
        if search_term:
            items = [i for i in items if search_term.lower() in i.lower()]
            if not items:
                return f"🔍 No memories found matching '{search_term}'"
        
        result = f"📚 Memory ({len(items)} items):\n"
        result += "\n".join([f"  • {item}" for item in items])
        return result
        
    except httpx.HTTPError as e:
        return f"❌ Failed to query: {str(e)}"
    except Exception as e:
        return f"❌ Error: {str(e)}"

@tool
def memory_status() -> str:
    """
    Check the status of the Titans memory system.
    
    Returns:
        Memory status including item count and system info
    """
    try:
        response = httpx.get(f"{TITANS_API}/health", timeout=10.0)
        response.raise_for_status()
        data = response.json()
        
        return (
            f"🧠 Titans Memory Status\n"
            f"  • Status: {data['status']}\n"
            f"  • Items stored: {data['items']}\n"
            f"  • Device: {data['device']}\n"
            f"  • Memory dimension: {data['memory_dim']}"
        )
    except httpx.HTTPError as e:
        return f"❌ Cannot reach Titans API: {str(e)}"
    except Exception as e:
        return f"❌ Error: {str(e)}"

@tool
def clear_memory() -> str:
    """
    Clear all stored memories. Use with caution!
    
    Returns:
        Confirmation of cleared items
    """
    try:
        response = httpx.delete(f"{TITANS_API}/memory", timeout=10.0)
        response.raise_for_status()
        data = response.json()
        return f"🗑️ Memory cleared. Removed {data['items_removed']} items."
    except httpx.HTTPError as e:
        return f"❌ Failed to clear: {str(e)}"
    except Exception as e:
        return f"❌ Error: {str(e)}"

# ============================================
# Tagged Memory Tools (Advanced)
# ============================================

@tool
def store_client_info(client_id: str, info: str) -> str:
    """
    Store information about a specific client.
    
    Args:
        client_id: Client identifier (name, phone, ID)
        info: Information to store about this client
    
    Returns:
        Confirmation message
    """
    tagged_text = f"[CLIENT:{client_id.upper()}] {info}"
    return store_memory(tagged_text)

@tool
def store_case_info(case_id: str, info: str) -> str:
    """
    Store information about a legal case.
    
    Args:
        case_id: Case number or identifier
        info: Information about the case
    
    Returns:
        Confirmation message
    """
    tagged_text = f"[CASE:{case_id.upper()}] {info}"
    return store_memory(tagged_text)

@tool
def store_reminder(date: str, description: str) -> str:
    """
    Create a reminder for a specific date.
    
    Args:
        date: Date in YYYY-MM-DD format
        description: What to remember
    
    Returns:
        Confirmation message
    """
    tagged_text = f"[REMINDER:{date}] {description}"
    return store_memory(tagged_text)

@tool
def get_client_context(client_id: str) -> str:
    """
    Retrieve all stored information about a specific client.
    
    Args:
        client_id: Client identifier to search for
    
    Returns:
        All information related to this client
    """
    return query_memory(f"CLIENT:{client_id.upper()}")

@tool
def get_reminders() -> str:
    """
    Get all stored reminders.
    
    Returns:
        List of all reminders
    """
    return query_memory("REMINDER:")

# ============================================
# Create Agent
# ============================================

agent = Agent(
    name="NEXUM_Assistant",
    model=OpenRouter(id=MODEL_ID),
    tools=[
        # Basic memory tools
        store_memory,
        query_memory,
        memory_status,
        clear_memory,
        # Advanced tagged tools
        store_client_info,
        store_case_info,
        store_reminder,
        get_client_context,
        get_reminders,
    ],
    instructions=[
        "You are an intelligent assistant with long-term memory powered by Titans Neural Memory.",
        "When users share important information (preferences, dates, facts), store it using the appropriate tool.",
        "When users ask about past conversations or stored information, query your memory first.",
        "Use tagged storage (store_client_info, store_case_info, store_reminder) for organized information.",
        "Always check your memory when questions might relate to previously stored information.",
        "Be proactive about remembering: if a user mentions something that seems important, store it.",
        "Respond in Spanish when the user writes in Spanish.",
    ],
    markdown=True,
)

# ============================================
# Main Loop
# ============================================

def main():
    print("=" * 60)
    print("🧠 NEXUM Assistant with Titans Memory")
    print("=" * 60)
    print(f"📡 Titans API: {TITANS_API}")
    print(f"🤖 Model: {MODEL_ID}")
    print("=" * 60)
    print("Commands:")
    print("  • Type your message to chat")
    print("  • Type 'status' to check memory status")
    print("  • Type 'memory' to see all stored memories")
    print("  • Type 'clear' to clear all memory")
    print("  • Type 'exit' or 'salir' to quit")
    print("=" * 60)
    print()
    
    while True:
        try:
            user_input = input("Tú: ").strip()
            
            if not user_input:
                continue
            
            # Quick commands
            if user_input.lower() in ['exit', 'quit', 'salir']:
                print("\n👋 ¡Hasta luego!")
                break
            
            if user_input.lower() == 'status':
                print(memory_status())
                continue
            
            if user_input.lower() == 'memory':
                print(query_memory())
                continue
            
            if user_input.lower() == 'clear':
                confirm = input("¿Estás seguro? (s/n): ").strip().lower()
                if confirm == 's':
                    print(clear_memory())
                continue
            
            # Chat with agent
            agent.print_response(user_input, stream=True)
            print()
            
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")

if __name__ == "__main__":
    main()
