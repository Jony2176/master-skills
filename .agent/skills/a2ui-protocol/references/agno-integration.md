# Agno Framework Integration with A2UI

A2UI works seamlessly with Agno AGI agents. Here are the integration patterns.

## Option 1: A2UI Generator Tool

Create a tool that generates A2UI responses:

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools import tool
import json

@tool
def generate_form_ui(title: str, fields: list[dict]) -> str:
    """Generate A2UI form interface.
    
    Args:
        title: Form title
        fields: List of {name, label, type} dicts
    """
    components = [
        {"id": "root", "component": {"Column": {"children": {"explicitList": ["header", "form-card"]}}}},
        {"id": "header", "component": {"Text": {"text": {"literalString": title}, "usageHint": "h1"}}},
        {"id": "form-card", "component": {"Card": {"child": "form-fields"}}},
    ]
    
    field_ids = []
    for f in fields:
        fid = f["name"] + "-field"
        field_ids.append(fid)
        if f["type"] == "text":
            components.append({"id": fid, "component": {"TextField": {
                "label": {"literalString": f["label"]},
                "text": {"path": f"/form/{f['name']}"}
            }}})
        elif f["type"] == "date":
            components.append({"id": fid, "component": {"DateTimeInput": {
                "value": {"path": f"/form/{f['name']}"},
                "enableDate": True
            }}})
        elif f["type"] == "longText":
            components.append({"id": fid, "component": {"TextField": {
                "label": {"literalString": f["label"]},
                "text": {"path": f"/form/{f['name']}"},
                "textFieldType": "longText"
            }}})
    
    field_ids.append("submit-btn")
    components.append({"id": "form-fields", "component": {"Column": {"children": {"explicitList": field_ids}}}})
    components.append({"id": "submit-btn", "component": {"Button": {"child": "submit-text", "primary": True, "action": {"name": "submit_form"}}}})
    components.append({"id": "submit-text", "component": {"Text": {"text": {"literalString": "Submit"}}}})
    
    messages = [
        {"surfaceUpdate": {"surfaceId": "form", "components": components}},
        {"dataModelUpdate": {"surfaceId": "form", "contents": [
            {"key": "form", "valueMap": [{"key": f["name"], "valueString": ""} for f in fields]}
        ]}},
        {"beginRendering": {"surfaceId": "form", "root": "root"}}
    ]
    return "\n".join(json.dumps(m) for m in messages)

# Use with any OpenRouter model
agent = Agent(
    id="form-agent",
    model=OpenRouter(id="anthropic/claude-sonnet-4-20250514"),
    tools=[generate_form_ui],
    instructions="When users need forms, use generate_form_ui to create interactive UIs."
)
```

## Option 2: Direct A2UI Generation via Instructions

Train your agent to generate A2UI directly:

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

A2UI_INSTRUCTIONS = """
When generating interactive UIs, output A2UI JSON messages.
Format: One JSON object per line (JSONL).

Message order:
1. surfaceUpdate - define components
2. dataModelUpdate - set initial data
3. beginRendering - signal render

Example for a confirmation dialog:
{"surfaceUpdate": {"surfaceId": "confirm", "components": [...]}}
{"dataModelUpdate": {"surfaceId": "confirm", "contents": [...]}}
{"beginRendering": {"surfaceId": "confirm", "root": "root"}}
"""

agent = Agent(
    id="ui-agent",
    model=OpenRouter(id="openai/gpt-4o"),
    instructions=[A2UI_INSTRUCTIONS],
    markdown=False  # Return raw JSON, not markdown
)
```

## Option 3: AgentOS with A2UI Endpoint

Expose A2UI responses via AgentOS API:

```python
from agno.os import AgentOS
from fastapi import FastAPI, Response
import json

app = FastAPI()

@app.post("/api/a2ui/chat")
async def a2ui_chat(message: str, session_id: str = None):
    """Endpoint that returns A2UI JSONL responses"""
    result = await agent.arun(message, session_id=session_id)
    
    # Check if response contains A2UI
    if "surfaceUpdate" in result.content:
        return Response(
            content=result.content,
            media_type="application/x-ndjson"
        )
    
    # Fallback to text response wrapped in A2UI Text component
    text_ui = {"surfaceUpdate": {"surfaceId": "chat", "components": [
        {"id": "response", "component": {"Text": {"text": {"literalString": result.content}}}}
    ]}}
    return Response(
        content=json.dumps(text_ui),
        media_type="application/x-ndjson"
    )

agent_os = AgentOS(
    agents=[agent],
    base_app=app
)
```

## Connecting to A2UI Client

Your Agno agent's A2UI responses can be rendered by:

1. **Lit/Web client**: The A2UI renderer library (`@a2ui/lit`)
2. **Flutter**: GenUI SDK (uses A2UI under the hood)
3. **Angular**: A2UI Angular renderer
4. **React**: via AG-UI/CopilotKit integration

Example client fetch:

```javascript
const response = await fetch('/api/a2ui/chat', {
  method: 'POST',
  body: JSON.stringify({ message: userInput })
});

const reader = response.body.getReader();
const decoder = new TextDecoder();

while (true) {
  const { done, value } = await reader.read();
  if (done) break;
  
  const lines = decoder.decode(value).split('\n');
  for (const line of lines) {
    if (line.trim()) {
      const a2uiMessage = JSON.parse(line);
      renderer.handleMessage(a2uiMessage);
    }
  }
}
```

## A2UI Helper Class for Agno

```python
from agno.tools import tool
import json

class A2UIBuilder:
    """Helper class to build A2UI responses programmatically."""
    
    def __init__(self, surface_id: str):
        self.surface_id = surface_id
        self.components = []
        self.data_model = []
        self._id_counter = 0
    
    def _gen_id(self, prefix: str) -> str:
        self._id_counter += 1
        return f"{prefix}-{self._id_counter}"
    
    def add_text(self, text: str, hint: str = None, component_id: str = None) -> str:
        cid = component_id or self._gen_id("text")
        component = {"Text": {"text": {"literalString": text}}}
        if hint:
            component["Text"]["usageHint"] = hint
        self.components.append({"id": cid, "component": component})
        return cid
    
    def add_button(self, label: str, action_name: str, primary: bool = False, component_id: str = None) -> str:
        cid = component_id or self._gen_id("btn")
        label_id = f"{cid}-label"
        self.components.append({"id": label_id, "component": {"Text": {"text": {"literalString": label}}}})
        self.components.append({"id": cid, "component": {"Button": {
            "child": label_id,
            "primary": primary,
            "action": {"name": action_name}
        }}})
        return cid
    
    def add_text_field(self, label: str, data_path: str, field_type: str = "shortText", component_id: str = None) -> str:
        cid = component_id or self._gen_id("field")
        self.components.append({"id": cid, "component": {"TextField": {
            "label": {"literalString": label},
            "text": {"path": data_path},
            "textFieldType": field_type
        }}})
        return cid
    
    def add_column(self, children: list[str], component_id: str = None) -> str:
        cid = component_id or self._gen_id("col")
        self.components.append({"id": cid, "component": {"Column": {
            "children": {"explicitList": children}
        }}})
        return cid
    
    def add_row(self, children: list[str], distribution: str = "start", component_id: str = None) -> str:
        cid = component_id or self._gen_id("row")
        self.components.append({"id": cid, "component": {"Row": {
            "children": {"explicitList": children},
            "distribution": distribution
        }}})
        return cid
    
    def add_card(self, child: str, component_id: str = None) -> str:
        cid = component_id or self._gen_id("card")
        self.components.append({"id": cid, "component": {"Card": {"child": child}}})
        return cid
    
    def set_data(self, key: str, value):
        if isinstance(value, str):
            self.data_model.append({"key": key, "valueString": value})
        elif isinstance(value, bool):
            self.data_model.append({"key": key, "valueBoolean": value})
        elif isinstance(value, (int, float)):
            self.data_model.append({"key": key, "valueNumber": value})
        elif isinstance(value, dict):
            self.data_model.append({"key": key, "valueMap": [
                {"key": k, "valueString": str(v)} for k, v in value.items()
            ]})
    
    def build(self, root_id: str) -> str:
        messages = [
            {"surfaceUpdate": {"surfaceId": self.surface_id, "components": self.components}},
            {"dataModelUpdate": {"surfaceId": self.surface_id, "contents": self.data_model}},
            {"beginRendering": {"surfaceId": self.surface_id, "root": root_id}}
        ]
        return "\n".join(json.dumps(m) for m in messages)


# Usage example as Agno tool
@tool
def create_confirmation_ui(title: str, message: str, confirm_action: str) -> str:
    """Create a confirmation dialog UI."""
    builder = A2UIBuilder("confirm")
    
    title_id = builder.add_text(title, hint="h2")
    msg_id = builder.add_text(message)
    cancel_btn = builder.add_button("Cancel", "cancel")
    confirm_btn = builder.add_button("Confirm", confirm_action, primary=True)
    
    btn_row = builder.add_row([cancel_btn, confirm_btn], distribution="end")
    root = builder.add_column([title_id, msg_id, btn_row], component_id="root")
    
    return builder.build("root")
```

## Handling A2UI Actions in Agno

When a user interacts with A2UI buttons, the client sends action events back:

```python
from agno.agent import Agent
from agno.tools import tool

@tool
def handle_ui_action(action_name: str, context: dict = None) -> str:
    """Process UI action from A2UI client.
    
    Args:
        action_name: The action identifier from button click
        context: Optional key-value data from action.context
    """
    if action_name == "submit_form":
        # Process form submission
        return "Form submitted successfully!"
    elif action_name == "confirm_booking":
        booking_id = context.get("bookingId") if context else None
        return f"Booking {booking_id} confirmed!"
    elif action_name == "cancel":
        return "Action cancelled."
    else:
        return f"Unknown action: {action_name}"

agent = Agent(
    id="action-handler",
    model=OpenRouter(id="anthropic/claude-sonnet-4-20250514"),
    tools=[handle_ui_action, generate_form_ui],
    instructions="Process UI actions and generate appropriate responses or new UIs."
)
```
