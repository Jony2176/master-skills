"""
Human-in-the-Loop (HITL) Agent Template
=======================================
Agent with user confirmation and input required patterns.

Usage:
    python hitl_agent.py
"""

import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools import tool
from agno.tools.function import UserInputField
from agno.db.sqlite import SQLiteDb
from typing import List

load_dotenv()

# Configuration
MODEL_ID = os.getenv("MODEL_ID", "google/gemini-2.5-flash")

# Database for state persistence
db = SQLiteDb(db_file="tmp/hitl_agent.db")

# Model
model = OpenRouter(id=MODEL_ID)

# ============================================
# Tools with Confirmation
# ============================================

@tool(requires_confirmation=True)
def send_email(to: str, subject: str, body: str) -> str:
    """
    Send an email to a recipient.
    
    Args:
        to: Email address of recipient
        subject: Email subject line
        body: Email body content
        
    Returns:
        Confirmation message
    """
    # In production, actually send the email
    return f"Email sent to {to} with subject: {subject}"


@tool(requires_confirmation=True)
def delete_file(filename: str) -> str:
    """
    Permanently delete a file.
    
    WARNING: This action cannot be undone.
    
    Args:
        filename: Path to file to delete
        
    Returns:
        Confirmation message
    """
    import os
    if os.path.exists(filename):
        os.remove(filename)
        return f"Deleted: {filename}"
    return f"File not found: {filename}"


@tool(requires_confirmation=True)
def transfer_funds(amount: float, from_account: str, to_account: str) -> str:
    """
    Transfer funds between accounts.
    
    Args:
        amount: Amount to transfer
        from_account: Source account
        to_account: Destination account
        
    Returns:
        Transaction confirmation
    """
    # In production, process the transfer
    return f"Transferred ${amount:.2f} from {from_account} to {to_account}"


# ============================================
# Tools with User Input Required
# ============================================

@tool(requires_user_input=True, user_input_fields=["password"])
def login_to_system(username: str, password: str) -> str:
    """
    Login to external system.
    
    Args:
        username: Username (can be inferred from context)
        password: Password (requires user input)
        
    Returns:
        Login status
    """
    # In production, authenticate
    return f"Successfully logged in as {username}"


@tool(requires_user_input=True, user_input_fields=["otp_code"])
def verify_transaction(transaction_id: str, otp_code: str) -> str:
    """
    Verify a transaction with OTP.
    
    Args:
        transaction_id: Transaction to verify
        otp_code: One-time password (requires user input)
        
    Returns:
        Verification status
    """
    # In production, verify OTP
    return f"Transaction {transaction_id} verified with OTP"


@tool(requires_user_input=True)  # All fields require input
def book_appointment(date: str, time: str, service: str, notes: str = "") -> str:
    """
    Book an appointment.
    
    Args:
        date: Appointment date
        time: Appointment time
        service: Service requested
        notes: Additional notes
        
    Returns:
        Booking confirmation
    """
    return f"Appointment booked: {service} on {date} at {time}"


# ============================================
# Create Agent
# ============================================

agent = Agent(
    model=model,
    tools=[
        send_email,
        delete_file,
        transfer_funds,
        login_to_system,
        verify_transaction,
        book_appointment,
    ],
    db=db,
    instructions=[
        "You are a helpful assistant with access to sensitive operations",
        "Always explain what you're about to do before executing",
        "Respect user's decisions when they decline confirmations",
    ],
    markdown=True,
    show_tool_calls=True,
)


# ============================================
# Interactive Handler
# ============================================

def handle_confirmation(requirement) -> bool:
    """Handle user confirmation for a tool call."""
    tool_call = requirement.tool
    print(f"\n⚠️  CONFIRMATION REQUIRED")
    print(f"Tool: {tool_call.tool_name}")
    print(f"Arguments: {tool_call.tool_args}")
    print("-" * 40)
    
    response = input("Do you approve this action? (y/n): ").strip().lower()
    return response == "y"


def handle_user_input(requirement) -> None:
    """Handle user input for required fields."""
    print(f"\n📝 INPUT REQUIRED")
    print("-" * 40)
    
    schema: List[UserInputField] = requirement.user_input_schema
    
    for field in schema:
        if field.value is None:
            print(f"Field: {field.name}")
            print(f"Description: {field.description}")
            print(f"Type: {field.field_type}")
            
            # Get input (mask sensitive fields)
            if "password" in field.name.lower() or "otp" in field.name.lower():
                import getpass
                value = getpass.getpass(f"Enter {field.name}: ")
            else:
                value = input(f"Enter {field.name}: ")
            
            field.value = value
        else:
            print(f"{field.name}: {field.value}")


def interactive_run(message: str):
    """Run agent with interactive HITL handling."""
    print(f"\n{'='*50}")
    print(f"User: {message}")
    print("="*50)
    
    response = agent.run(message)
    
    while response.is_paused:
        for requirement in response.active_requirements:
            if requirement.needs_confirmation:
                requirement.confirmed = handle_confirmation(requirement)
            
            if requirement.needs_user_input:
                handle_user_input(requirement)
        
        # Continue execution
        response = agent.continue_run(
            run_id=response.run_id,
            requirements=response.requirements,
            updated_tools=response.tools,
        )
    
    print(f"\n✅ Assistant: {response.content}")


# ============================================
# Main
# ============================================

if __name__ == "__main__":
    print("=" * 60)
    print("HITL Agent Demo")
    print("=" * 60)
    
    # Example 1: Email with confirmation
    print("\n📧 Example 1: Send Email (requires confirmation)")
    interactive_run("Send an email to john@example.com about the meeting tomorrow")
    
    # Example 2: Transfer with confirmation
    print("\n💰 Example 2: Fund Transfer (requires confirmation)")
    interactive_run("Transfer $100 from my checking to savings account")
    
    # Example 3: Login with password input
    print("\n🔐 Example 3: Login (requires password input)")
    interactive_run("Log me into the admin system as user 'admin'")
    
    # Example 4: Booking with all inputs
    print("\n📅 Example 4: Book Appointment (requires all inputs)")
    interactive_run("I need to book a dentist appointment")
