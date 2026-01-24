# Multi-Platform Architecture & n8n Integration

## Architecture Overview

A2UI enables a single agent response to work across multiple platforms:

```
n8n → Agno (generates A2UI) → n8n → [React | WhatsApp | Telegram]
```

## Agent Design Pattern

Your Agno agent always generates A2UI internally, then adapts based on target platform:

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools import tool
import json

@tool
def generate_ui_response(content: dict, platform: str) -> str:
    """Generate UI for specified platform.
    
    Args:
        content: The content to display (title, fields, etc.)
        platform: Target platform (react, whatsapp, telegram)
    """
    # Always create A2UI first
    a2ui = create_a2ui_from_content(content)
    
    # Adapt based on platform
    if platform == "react":
        return a2ui  # React uses A2UI directly
    elif platform == "whatsapp":
        return json.dumps(adapt_a2ui_to_whatsapp(a2ui))
    elif platform == "telegram":
        return json.dumps(adapt_a2ui_to_telegram(a2ui))
    else:
        return a2ui

agent = Agent(
    id="multi-platform-agent",
    model=OpenRouter(id="anthropic/claude-sonnet-4-20250514"),
    tools=[generate_ui_response],
    instructions="Use generate_ui_response with the user's platform."
)
```

## n8n Workflow Integration

### Workflow Structure

1. **Receive request** (Webhook/WhatsApp/Telegram trigger)
2. **Detect platform** from source
3. **Call Agno agent** via HTTP with `platform` parameter
4. **Route response** to appropriate channel

### n8n HTTP Request to Agno

```json
{
  "message": "{{$json.userMessage}}",
  "platform": "{{$json.platform}}",
  "session_id": "{{$json.sessionId}}"
}
```

### n8n Switch Node for Platform Routing

```javascript
// In n8n Code node to detect platform
const inputNode = $input.first().json;

if (inputNode.source === 'whatsapp') {
  return { platform: 'whatsapp', ...inputNode };
} else if (inputNode.source === 'telegram') {
  return { platform: 'telegram', ...inputNode };
} else {
  return { platform: 'react', ...inputNode };
}
```

## Platform Capability Matrix

| A2UI Component | React | WhatsApp | Telegram |
|----------------|-------|----------|----------|
| Text | ✅ Typography | ✅ Formatted | ✅ Markdown |
| Button | ✅ Button | ⚠️ Max 3 | ✅ InlineKeyboard |
| TextField | ✅ Input | 📝 Prompt | 📝 Prompt |
| Column/Row | ✅ Flex | ➡️ Line breaks | ➡️ Line breaks |
| Card | ✅ Card | 💬 Quote block | 📦 Code block |
| MultipleChoice | ✅ Select | ⚠️ List (max 10) | ✅ InlineKeyboard |
| Image | ✅ img | 🖼️ Image msg | 📷 Photo |
| Slider | ✅ Range | ❌ | ❌ |
| DateTimeInput | ✅ DatePicker | ❌ | ❌ |
| CheckBox | ✅ Checkbox | ❌ | ❌ |

## Platform Adapters

### WhatsApp Adapter

```python
def adapt_a2ui_to_whatsapp(a2ui_jsonl: str) -> dict:
    """Convert A2UI to WhatsApp message format."""
    lines = a2ui_jsonl.strip().split('\n')
    surface_update = None
    
    for line in lines:
        msg = json.loads(line)
        if "surfaceUpdate" in msg:
            surface_update = msg["surfaceUpdate"]
            break
    
    if not surface_update:
        return {"type": "text", "text": {"body": "No UI available"}}
    
    components = {c["id"]: c["component"] for c in surface_update["components"]}
    
    # Extract text content
    texts = []
    buttons = []
    
    for comp_id, comp in components.items():
        if "Text" in comp:
            text_val = comp["Text"]["text"]
            if "literalString" in text_val:
                texts.append(text_val["literalString"])
        elif "Button" in comp:
            action = comp["Button"].get("action", {})
            child_id = comp["Button"]["child"]
            if child_id in components and "Text" in components[child_id]:
                label = components[child_id]["Text"]["text"].get("literalString", "Click")
                buttons.append({
                    "type": "reply",
                    "reply": {"id": action.get("name", comp_id), "title": label[:20]}
                })
    
    body_text = "\n".join(texts)
    
    if buttons and len(buttons) <= 3:
        return {
            "type": "interactive",
            "interactive": {
                "type": "button",
                "body": {"text": body_text},
                "action": {"buttons": buttons}
            }
        }
    else:
        return {"type": "text", "text": {"body": body_text}}
```

**Input A2UI:**
```json
{"surfaceUpdate": {"surfaceId": "confirm", "components": [
  {"id": "msg", "component": {"Text": {"text": {"literalString": "Confirm booking?"}}}}
]}}
```

**Output WhatsApp:**
```json
{
  "type": "interactive",
  "interactive": {
    "type": "button",
    "body": {"text": "Confirm booking?"},
    "action": {"buttons": [{"type": "reply", "reply": {"id": "confirm", "title": "Confirm"}}]}
  }
}
```

### Telegram Adapter

```python
def adapt_a2ui_to_telegram(a2ui_jsonl: str) -> dict:
    """Convert A2UI to Telegram message format."""
    lines = a2ui_jsonl.strip().split('\n')
    surface_update = None
    
    for line in lines:
        msg = json.loads(line)
        if "surfaceUpdate" in msg:
            surface_update = msg["surfaceUpdate"]
            break
    
    if not surface_update:
        return {"method": "sendMessage", "text": "No UI available"}
    
    components = {c["id"]: c["component"] for c in surface_update["components"]}
    
    texts = []
    inline_keyboard = []
    current_row = []
    
    for comp_id, comp in components.items():
        if "Text" in comp:
            text_val = comp["Text"]["text"]
            if "literalString" in text_val:
                hint = comp["Text"].get("usageHint", "")
                text = text_val["literalString"]
                if hint in ["h1", "h2", "h3"]:
                    text = f"*{text}*"
                texts.append(text)
        elif "Button" in comp:
            action = comp["Button"].get("action", {})
            child_id = comp["Button"]["child"]
            if child_id in components and "Text" in components[child_id]:
                label = components[child_id]["Text"]["text"].get("literalString", "Click")
                current_row.append({
                    "text": label,
                    "callback_data": action.get("name", comp_id)
                })
                if len(current_row) >= 2:
                    inline_keyboard.append(current_row)
                    current_row = []
    
    if current_row:
        inline_keyboard.append(current_row)
    
    result = {
        "method": "sendMessage",
        "text": "\n".join(texts),
        "parse_mode": "Markdown"
    }
    
    if inline_keyboard:
        result["reply_markup"] = {"inline_keyboard": inline_keyboard}
    
    return result
```

**Output Telegram:**
```json
{
  "method": "sendMessage",
  "text": "*Confirm booking?*",
  "parse_mode": "Markdown",
  "reply_markup": {
    "inline_keyboard": [[{"text": "Confirm", "callback_data": "confirm"}]]
  }
}
```

## React Renderer Usage

For React 18+ frontends, use the A2UI React renderer via AG-UI/CopilotKit:

```tsx
import { A2UIRenderer } from '@a2ui/react';
import '@a2ui/react/a2ui.css';

function ChatUI({ messages }) {
  const handleAction = (actionName: string, context: Record<string, any>) => {
    // Send action back to your n8n webhook or Agno agent
    fetch('/api/action', {
      method: 'POST',
      body: JSON.stringify({ action: actionName, context })
    });
  };

  return (
    <A2UIRenderer 
      messages={messages}
      onAction={handleAction}
    />
  );
}
```

## n8n Complete Workflow Example

### Webhook Trigger → Agent → Multi-Platform Response

```javascript
// n8n Code node: Route to platform
const platform = $input.first().json.platform;
const agentResponse = $input.first().json.response;

// Parse A2UI response
let output;

if (platform === 'whatsapp') {
  output = adaptToWhatsApp(agentResponse);
} else if (platform === 'telegram') {
  output = adaptToTelegram(agentResponse);
} else {
  // React/Web - return A2UI directly
  output = { a2ui: agentResponse };
}

return { json: output };

function adaptToWhatsApp(a2ui) {
  // Implementation as above
}

function adaptToTelegram(a2ui) {
  // Implementation as above
}
```

## Integration with AG-UI/CopilotKit

AG-UI provides the transport layer, A2UI provides the UI specification:

```typescript
import { CopilotKit } from '@copilotkit/react-core';
import { A2UIRenderer } from '@copilotkit/react-ui';

function App() {
  return (
    <CopilotKit url="/api/copilot">
      <A2UIRenderer />
    </CopilotKit>
  );
}
```

The CopilotKit backend can serve A2UI responses from any agent (Agno, LangChain, custom):

```python
# Backend endpoint
@app.post("/api/copilot")
async def copilot_handler(message: str):
    # Get A2UI from your Agno agent
    a2ui_response = await agent.arun(message)
    
    return StreamingResponse(
        iter([a2ui_response.content]),
        media_type="application/x-ndjson"
    )
```
