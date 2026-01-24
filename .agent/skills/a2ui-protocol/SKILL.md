---
name: a2ui-protocol
description: Generate A2UI declarative JSON to build rich, interactive UIs for agent-driven interfaces. Use when creating forms, cards, lists, or any UI streamed from an AI agent. Covers multi-agent scenarios where remote agents need to render UI in host applications safely across trust boundaries. Compatible with A2A protocol, AG-UI/CopilotKit, Flutter GenUI SDK, and Agno framework integration.
---

# A2UI Protocol Skill

Expert knowledge in A2UI (Agent to UI), a declarative JSON protocol created by Google for generating rich, interactive user interfaces that render natively across web, mobile, and desktop platforms. A2UI was open-sourced December 15, 2025 (v0.8 Public Preview, Apache 2.0 license) and is designed for multi-agent systems where agents from different organizations need to safely exchange UIs across trust boundaries.

**Key collaborators**: AG-UI/CopilotKit (day-zero compatibility), Opal (Google's AI mini-apps), Gemini Enterprise, Flutter GenUI SDK (uses A2UI under the hood).

## Core Concept

A2UI solves a fundamental problem: how can AI agents safely send rich UIs across trust boundaries? Instead of text-only responses or risky code execution, A2UI lets agents send declarative component descriptions that clients render using their own native widgets.

**Traditional approach problems:**
- Text-based chat requires multiple turns for complex interactions (slow and inefficient)
- HTML/JavaScript in iframes is heavy, visually disjointed, and introduces security complexity

**A2UI solution:**
- Agent sends JSON blueprint of components
- Client renders using native widgets (React, Flutter, Angular, SwiftUI)
- No code execution = no UI injection attacks
- Client retains full control over styling and security

### Core Philosophy

1. **Security first**: A2UI is a declarative data format, not executable code. Your client maintains a "catalog" of trusted, pre-approved components (Card, Button, TextField), and agents can only request components from that catalog.

2. **LLM-friendly and incrementally updateable**: UI is represented as a flat list of components with ID references, easy for LLMs to generate incrementally, enabling progressive rendering and responsive UX.

3. **Framework-agnostic and portable**: A2UI separates UI structure from implementation. The same JSON payload renders on web components, Flutter widgets, React components, or SwiftUI views.

## When to Use A2UI

- Building dynamic UIs from agent responses (forms, search results, confirmations)
- Creating cross-platform interfaces without platform-specific code
- Streaming UI updates progressively to users
- Multi-agent scenarios where remote agents need to render UI in host applications
- Integrations with A2A protocol, AG-UI/CopilotKit, or Flutter GenUI SDK

## Protocol Fundamentals

### Message Types (JSONL Format)

A2UI uses 4 message types, each as a single JSON object on one line:

| Message | Purpose |
|---------|---------|
| `surfaceUpdate` | Define or update UI components |
| `dataModelUpdate` | Populate/update application state |
| `beginRendering` | Signal client to render the surface |
| `deleteSurface` | Remove a UI surface |

### Surfaces

A **surface** is a canvas for components (dialog, sidebar, main view). Each surface has:
- Unique `surfaceId`
- Flat list of `components`
- Optional `dataModel` for state

### Adjacency List Model (Flat Structure)

Components use **flat lists with ID references**, not nested trees:

```json
{"surfaceUpdate": {"surfaceId": "main", "components": [
  {"id": "root", "component": {"Column": {"children": {"explicitList": ["title", "form"]}}}},
  {"id": "title", "component": {"Text": {"text": {"literalString": "Book a Table"}, "usageHint": "h1"}}},
  {"id": "form", "component": {"Column": {"children": {"explicitList": ["date-input", "submit-btn"]}}}}
]}}
```

**Why flat?** LLMs generate incrementally, can update any component by ID, streaming is easier, and agents can make incremental changes as conversations progress.

## Component Reference

### Layout Components

| Component | Required | Optional |
|-----------|----------|----------|
| `Row` | `children` | `distribution`, `alignment` |
| `Column` | `children` | `distribution`, `alignment` |
| `List` | `children` | Scrollable (vertical/horizontal) |

**Children format:**
- Static: `{"explicitList": ["child-id-1", "child-id-2"]}`
- Dynamic: `{"template": {"dataBinding": "/items", "componentId": "item-template"}}`

**Distribution options:** start, center, end, spaceBetween, spaceAround, spaceEvenly
**Alignment options:** start, center, end, stretch

### Display Components

| Component | Required | Optional |
|-----------|----------|----------|
| `Text` | `text` | `usageHint` (h1-h5, caption, body) |
| `Image` | `url` | `fit` (contain, cover, fill), `usageHint` (icon, avatar, header, mediumFeature) |
| `Icon` | `name` | - |
| `Video` | `url` | - |
| `AudioPlayer` | `url` | `description` |
| `Divider` | - | `axis` (horizontal, vertical) |

**Icons available:** accountCircle, add, arrowBack, arrowForward, check, close, delete, edit, error, favorite, help, home, info, mail, menu, search, send, settings, share, star, warning

### Interactive Components

| Component | Required | Key Properties |
|-----------|----------|----------------|
| `Button` | `child`, `action` | `primary` (boolean), `action.name`, `action.context` |
| `TextField` | `label` | `text`, `textFieldType` (shortText, longText, number, date, obscured), `validationRegexp` |
| `CheckBox` | `label`, `value` | Bidirectional binding |
| `DateTimeInput` | `value` | `enableDate`, `enableTime` |
| `Slider` | `value` | `minValue`, `maxValue` |
| `MultipleChoice` | `selections`, `options` | `maxAllowedSelections` |

### Container Components

| Component | Required | Description |
|-----------|----------|-------------|
| `Card` | `child` | Elevated card containing one child |
| `Tabs` | `tabItems` | Array of `{title, child}` objects |
| `Modal` | `entryPointChild`, `contentChild` | Dialog that opens from entry point |

## Data Binding

Values can be **literal** or **data-bound**:

```json
// Literal value (fixed)
{"text": {"literalString": "Welcome"}}

// Data-bound value (reactive)
{"text": {"path": "/user/name"}}
```

**Path syntax:** JSON Pointer (RFC 6901)
- `/user/name` → object property
- `/items/0` → array index (zero-based)
- `/items/0/title` → nested path

### DataModelUpdate Example

```json
{"dataModelUpdate": {"surfaceId": "main", "contents": [
  {"key": "user", "valueMap": [
    {"key": "name", "valueString": "Alice"},
    {"key": "email", "valueString": "alice@example.com"}
  ]},
  {"key": "items", "valueList": [
    {"valueMap": [{"key": "title", "valueString": "Item 1"}]},
    {"valueMap": [{"key": "title", "valueString": "Item 2"}]}
  ]}
]}}
```

## Button Actions

When a button is clicked, the client sends an event with `action.name` and optional `action.context`:

```json
{"action": {"name": "confirm_booking", "context": [
  {"key": "bookingId", "value": {"path": "/booking/id"}},
  {"key": "confirmed", "value": {"literalBoolean": true}}
]}}
```

## Complete Examples

### Contact Form

```json
{"surfaceUpdate": {"surfaceId": "contact", "components": [
  {"id": "root", "component": {"Column": {"children": {"explicitList": ["header", "form-card"]}}}},
  {"id": "header", "component": {"Text": {"text": {"literalString": "Contact Us"}, "usageHint": "h1"}}},
  {"id": "form-card", "component": {"Card": {"child": "form-content"}}},
  {"id": "form-content", "component": {"Column": {"children": {"explicitList": ["name-field", "email-field", "msg-field", "submit-row"]}}}},
  {"id": "name-field", "component": {"TextField": {"label": {"literalString": "Name"}, "text": {"path": "/form/name"}}}},
  {"id": "email-field", "component": {"TextField": {"label": {"literalString": "Email"}, "text": {"path": "/form/email"}}}},
  {"id": "msg-field", "component": {"TextField": {"label": {"literalString": "Message"}, "text": {"path": "/form/message"}, "textFieldType": "longText"}}},
  {"id": "submit-row", "component": {"Row": {"children": {"explicitList": ["submit-btn"]}, "distribution": "end"}}},
  {"id": "submit-btn", "component": {"Button": {"child": "submit-text", "primary": true, "action": {"name": "submit_contact"}}}},
  {"id": "submit-text", "component": {"Text": {"text": {"literalString": "Send Message"}}}}
]}}
{"dataModelUpdate": {"surfaceId": "contact", "contents": [
  {"key": "form", "valueMap": [
    {"key": "name", "valueString": ""},
    {"key": "email", "valueString": ""},
    {"key": "message", "valueString": ""}
  ]}
]}}
{"beginRendering": {"surfaceId": "contact", "root": "root"}}
```

### Product List with Dynamic Data

```json
{"surfaceUpdate": {"surfaceId": "products", "components": [
  {"id": "root", "component": {"Column": {"children": {"explicitList": ["title", "product-list"]}}}},
  {"id": "title", "component": {"Text": {"text": {"literalString": "Featured Products"}, "usageHint": "h1"}}},
  {"id": "product-list", "component": {"List": {"children": {"template": {"dataBinding": "/products", "componentId": "product-card"}}}}},
  {"id": "product-card", "component": {"Card": {"child": "product-content"}}},
  {"id": "product-content", "component": {"Column": {"children": {"explicitList": ["product-img", "product-name", "product-price"]}}}},
  {"id": "product-img", "component": {"Image": {"url": {"path": "/imageUrl"}, "usageHint": "mediumFeature"}}},
  {"id": "product-name", "component": {"Text": {"text": {"path": "/name"}, "usageHint": "h3"}}},
  {"id": "product-price", "component": {"Text": {"text": {"path": "/price"}, "usageHint": "caption"}}}
]}}
{"dataModelUpdate": {"surfaceId": "products", "contents": [
  {"key": "products", "valueList": [
    {"valueMap": [
      {"key": "name", "valueString": "Wireless Headphones"},
      {"key": "price", "valueString": "$99.99"},
      {"key": "imageUrl", "valueString": "https://example.com/headphones.jpg"}
    ]},
    {"valueMap": [
      {"key": "name", "valueString": "Smart Watch"},
      {"key": "price", "valueString": "$249.99"},
      {"key": "imageUrl", "valueString": "https://example.com/watch.jpg"}
    ]}
  ]}
]}}
{"beginRendering": {"surfaceId": "products", "root": "root"}}
```

For more examples, see [references/examples.md](references/examples.md).

## Agno Framework Integration

For building A2UI with Agno agents, see [references/agno-integration.md](references/agno-integration.md).

## Multi-Platform & n8n Integration

For cross-platform rendering and n8n workflow integration, see [references/multi-platform.md](references/multi-platform.md).

## Best Practices

1. **Use descriptive IDs**: `user-profile-card` not `c1`
2. **Keep hierarchies shallow**: Avoid deep nesting
3. **Separate structure from data**: Use data bindings for dynamic content
4. **Stream progressively**: Send `surfaceUpdate` → `dataModelUpdate` → `beginRendering`
5. **Pre-format display values**: Send `"$19.99"` not `19.99` for prices

## Ecosystem Compatibility

| Technology | Role | Integration |
|------------|------|-------------|
| **A2A Protocol** | Agent-to-Agent communication | A2UI as UI payload in A2A messages |
| **AG-UI/CopilotKit** | Frontend-backend connection | Day-zero compatibility, "better together" |
| **Flutter GenUI SDK** | Mobile rendering | Uses A2UI under the hood |
| **MCP Apps** | Resource-based UI | Different approach (iframe sandbox vs native) |

### Current vs Planned Integrations

**Transports (Available)**: A2A Extension ✓, AG-UI Integration ✓
**Transports (Planned)**: REST, WebSocket, MCP

**Renderers (Available)**: Flutter ✓, Angular ✓, Web Components (Lit) ✓
**Renderers (Planned)**: React, ShadCN, SwiftUI, Jetpack Compose

**Agent SDKs (Planned)**: ADK Plugin (soon), Genkit, LangGraph, CrewAI, AG2, Claude Agent SDK, OpenAI Agent SDK, Microsoft Agent Framework, AWS Strands Agent SDK

## SSE Communication Flow

A2UI uses Server-Sent Events (SSE) for streaming:

1. **Server Stream**: Server sends JSONL stream over SSE connection
2. **Client Buffering**: Client parses messages, storing `surfaceUpdate` and `dataModelUpdate`
3. **Render Signal**: Server sends `beginRendering` to prevent flash of incomplete content
4. **Client-Side Rendering**: Client walks component tree from root, resolves data bindings, looks up widgets in WidgetRegistry
5. **User Interaction**: User clicks button → client constructs `userAction` payload
6. **Event Handling**: `userAction` sent to server via separate A2A message
7. **Dynamic Updates**: Server sends new `surfaceUpdate`/`dataModelUpdate` over original SSE stream → triggers UI rebuild

## Quickstart

```bash
git clone https://github.com/google/A2UI.git
export GEMINI_API_KEY="your_gemini_api_key"

# Run restaurant finder A2A agent
cd A2UI/samples/agent/adk/restaurant_finder
uv run .

# Run Lit client with A2UI renderer
cd A2UI/samples/client/lit/shell
npm install
npm run dev
```

## Resources

- Full specification: https://a2ui.org/
- GitHub: https://github.com/google/A2UI
- Component reference: https://a2ui.org/reference/components/
- Flutter GenUI SDK: https://docs.flutter.dev/ai/genui
- Google announcement: https://developers.googleblog.com/introducing-a2ui-an-open-project-for-agent-driven-interfaces/

For detailed ecosystem comparisons (A2UI vs MCP Apps vs ChatKit), collaborator quotes, and full integration matrix, see [references/ecosystem.md](references/ecosystem.md).
