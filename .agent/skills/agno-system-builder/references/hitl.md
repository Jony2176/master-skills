# Human-in-the-Loop (HITL)

AGNO provides two HITL mechanisms: **User Confirmation** for approving tool calls, and **User Input Required** for collecting additional information.

## User Confirmation

Pause execution and require explicit approval before executing tool calls.

### Basic Example

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools import tool

@tool(requires_confirmation=True)
def delete_file(filename: str) -> str:
    """Delete a file from the system."""
    import os
    os.remove(filename)
    return f"Deleted {filename}"

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[delete_file],
)

# Run agent
response = agent.run("Delete the file temp.txt")

# Check if paused for confirmation
if response.is_paused:
    for requirement in response.active_requirements:
        if requirement.needs_confirmation:
            tool_call = requirement.tool
            print(f"Tool: {tool_call.tool_name}")
            print(f"Args: {tool_call.tool_args}")
            
            # Get user confirmation
            confirmed = input("Confirm? (y/n): ").lower() == "y"
            requirement.confirmed = confirmed
    
    # Continue execution
    final_response = agent.continue_run(
        run_id=response.run_id,
        requirements=response.requirements
    )
    print(final_response.content)
```

### Toolkit-Level Confirmation

Require confirmation for specific tools in a toolkit:

```python
from agno.tools.duckduckgo import DuckDuckGoTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[
        DuckDuckGoTools(requires_confirmation_tools=["duckduckgo_search"])
    ],
)
```

### Streaming with Confirmation

```python
async def process_with_confirmation(message: str):
    async for event in agent.arun(message, stream=True):
        if event.is_paused:
            for req in event.active_requirements:
                if req.needs_confirmation:
                    print(f"Confirm {req.tool.tool_name}? (y/n)")
                    req.confirmed = input().lower() == "y"
            
            # Continue streaming
            async for resp in agent.acontinue_run(
                run_id=event.run_id,
                updated_tools=event.tools,
                stream=True
            ):
                print(resp.content, end="")
```

## User Input Required

Collect additional information from users before executing tools.

### Basic Example

```python
from agno.tools import tool
from agno.tools.function import UserInputField

@tool(requires_user_input=True, user_input_fields=["recipient_email"])
def send_email(subject: str, body: str, recipient_email: str) -> str:
    """Send an email."""
    return f"Email sent to {recipient_email}"

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[send_email],
)

response = agent.run("Send an email about the meeting")

if response.is_paused:
    for requirement in response.active_requirements:
        if requirement.needs_user_input:
            # Get input schema
            schema = requirement.user_input_schema
            
            for field in schema:
                print(f"Field: {field.name}")
                print(f"Description: {field.description}")
                print(f"Type: {field.field_type}")
                
                # Collect user input
                user_value = input(f"Enter {field.name}: ")
                field.value = user_value
    
    # Continue with user input
    final_response = agent.continue_run(
        run_id=response.run_id,
        updated_tools=response.tools
    )
```

### All Fields Required

Leave `user_input_fields` empty to require all fields:

```python
@tool(requires_user_input=True)  # All params require user input
def book_appointment(date: str, time: str, service: str) -> str:
    """Book an appointment."""
    return f"Booked {service} on {date} at {time}"
```

### Async Streaming

```python
import asyncio
from typing import List
from agno.tools.function import UserInputField

@tool(requires_user_input=True, user_input_fields=["recipient"])
def send_message(content: str, recipient: str) -> str:
    """Send a message."""
    return f"Message sent to {recipient}"

async def main():
    agent = Agent(
        model=OpenAIChat(id="gpt-4o"),
        tools=[send_message],
        db=SqliteDb(db_file="tmp/agent.db"),  # Required for state
    )
    
    async for event in agent.arun(
        "Send a hello message",
        stream=True
    ):
        if event.is_paused:
            for req in event.active_requirements:
                if req.needs_user_input:
                    schema: List[UserInputField] = req.user_input_schema
                    
                    for field in schema:
                        print(f"\nField: {field.name}")
                        print(f"Type: {field.field_type}")
                        
                        if field.value is None:
                            field.value = input(f"Enter {field.name}: ")
                        else:
                            print(f"Value: {field.value}")
            
            async for resp in agent.acontinue_run(
                run_id=event.run_id,
                updated_tools=event.tools,
                stream=True
            ):
                print(resp.content, end="")

asyncio.run(main())
```

## Combined Example

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools import tool
from agno.db.sqlite import SqliteDb

@tool(requires_confirmation=True)
def transfer_funds(amount: float, from_account: str, to_account: str) -> str:
    """Transfer funds between accounts."""
    return f"Transferred ${amount} from {from_account} to {to_account}"

@tool(requires_user_input=True, user_input_fields=["otp_code"])
def verify_transaction(transaction_id: str, otp_code: str) -> str:
    """Verify a transaction with OTP."""
    return f"Transaction {transaction_id} verified"

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[transfer_funds, verify_transaction],
    db=SqliteDb(db_file="tmp/bank.db"),
)

def interactive_session(message: str):
    response = agent.run(message)
    
    while response.is_paused:
        for req in response.active_requirements:
            if req.needs_confirmation:
                print(f"\n⚠️ Confirm: {req.tool.tool_name}({req.tool.tool_args})")
                req.confirmed = input("Approve? (y/n): ").lower() == "y"
            
            if req.needs_user_input:
                print(f"\n📝 Input required:")
                for field in req.user_input_schema:
                    if field.value is None:
                        field.value = input(f"  {field.name}: ")
        
        response = agent.continue_run(
            run_id=response.run_id,
            requirements=response.requirements,
            updated_tools=response.tools
        )
    
    print(f"\n✅ {response.content}")

interactive_session("Transfer $100 from checking to savings, then verify")
```

## Web Application Integration

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agno.agent import Agent
from agno.os import AgentOS

app = FastAPI()
agent = Agent(id="bank-agent", model=model, tools=[transfer_funds])
agent_os = AgentOS(agents=[agent], base_app=app)

# Store pending confirmations
pending_runs = {}

class ConfirmationRequest(BaseModel):
    run_id: str
    confirmed: bool

@app.post("/confirm")
async def confirm_action(req: ConfirmationRequest):
    if req.run_id not in pending_runs:
        raise HTTPException(404, "Run not found")
    
    stored = pending_runs[req.run_id]
    for requirement in stored["requirements"]:
        requirement.confirmed = req.confirmed
    
    response = agent.continue_run(
        run_id=req.run_id,
        requirements=stored["requirements"]
    )
    
    del pending_runs[req.run_id]
    return {"content": response.content}

# Custom run endpoint that handles pauses
@app.post("/chat")
async def chat(message: str):
    response = agent.run(message)
    
    if response.is_paused:
        pending_runs[response.run_id] = {
            "requirements": response.requirements
        }
        
        # Extract confirmation details for frontend
        confirmations = []
        for req in response.active_requirements:
            if req.needs_confirmation:
                confirmations.append({
                    "tool": req.tool.tool_name,
                    "args": req.tool.tool_args
                })
        
        return {
            "status": "pending_confirmation",
            "run_id": response.run_id,
            "confirmations": confirmations
        }
    
    return {"status": "complete", "content": response.content}
```

## Best Practices

1. **Use confirmation for destructive actions:**
   - File deletions
   - Database modifications
   - Financial transactions
   - Sending communications

2. **Use input required for sensitive data:**
   - Passwords/OTPs
   - Personal identifiers
   - Account numbers

3. **Provide clear context:**
```python
@tool(requires_confirmation=True)
def delete_user(user_id: str) -> str:
    """
    Permanently delete a user account.
    
    WARNING: This action cannot be undone and will:
    - Delete all user data
    - Cancel all subscriptions
    - Remove all associated content
    """
    ...
```

4. **Persist state for async workflows:**
```python
agent = Agent(
    db=SqliteDb(db_file="tmp/agent.db"),  # Required for continue_run
    ...
)
```
