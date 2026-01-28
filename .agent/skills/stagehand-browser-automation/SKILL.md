---
name: stagehand-browser-automation
description: Automates browser tasks using Stagehand v3 AI framework. Triggers on browser automation, web scraping, form filling, drag-and-drop, login automation, data extraction, headless browser, Playwright alternative. Supports TypeScript (native, recommended) and Python (API client).
---

# Stagehand Browser Automation

## When to use this skill

- User needs to automate browser interactions with AI
- Scraping websites with dynamic/JS content
- Filling forms where selectors are unstable
- Drag-and-drop operations
- Multi-step workflows (login -> navigate -> extract)
- When Playwright/Selenium breaks due to UI changes
- Self-healing automation that adapts to website changes

## Setup Checklist

- [ ] Choose runtime mode:
  - `LOCAL`: Uses local Chrome (free, full control)
  - `BROWSERBASE`: Cloud browser (paid, no infrastructure)
- [ ] Choose language:
  - **TypeScript** (recommended): Native SDK, all features
  - **Python**: API client, some LOCAL limitations
- [ ] Configure LLM provider:
  - OpenRouter (recommended): Any model via single API
  - OpenAI: Direct GPT-4o access
  - Google: Gemini models
  - Anthropic: Claude models
- [ ] Install dependencies

## Quick Start

### TypeScript (Recommended)

```bash
npm install @browserbasehq/stagehand
```

```typescript
import { Stagehand } from "@browserbasehq/stagehand";

const stagehand = new Stagehand({
  env: "LOCAL",
  model: {
    modelName: "openai/gpt-4o",
    apiKey: process.env.OPENROUTER_API_KEY,
    baseURL: "https://openrouter.ai/api/v1"
  }
});

await stagehand.init();
await stagehand.navigate("https://example.com");
await stagehand.act("click the login button");
await stagehand.close();
```

### Python

```bash
pip install stagehand
```

```python
from stagehand import AsyncStagehand

async with AsyncStagehand() as client:
    session = await client.sessions.create(model_name="openai/gpt-4o")
    await session.navigate(url="https://example.com")
    await session.act(input="click the login button")
    await session.end()
```

## Core API Reference

### 1. act(instruction)

Executes browser actions using natural language. Self-healing: adapts to UI changes.

```typescript
// Simple actions
await stagehand.act("click the Submit button");
await stagehand.act("type 'hello@email.com' in the email field");
await stagehand.act("scroll down");
await stagehand.act("select 'United States' from the country dropdown");

// Complex actions
await stagehand.act("drag the first photo to the empty slot on the canvas");
await stagehand.act("hover over the user menu and click Settings");
```

**Best practices:**
- Be specific: "click the blue Submit button" > "click submit"
- Include context: "in the login form" helps disambiguate
- Use quotes for exact text: `"type 'John Doe' in the name field"`

### 2. observe(instruction)

Finds elements matching a description. Returns Action objects for use with act().

```typescript
const elements = await stagehand.observe("find all Add to Cart buttons");

console.log(elements);
// [
//   { selector: "[data-testid='add-cart-1']", description: "Add to Cart for Product A" },
//   { selector: "[data-testid='add-cart-2']", description: "Add to Cart for Product B" }
// ]

// Use the first result with act
await stagehand.act(elements[0]);
```

**Use cases:**
- Find all matching elements before deciding which to click
- Verify elements exist before acting
- Build dynamic workflows based on page state

### 3. extract(instruction, schema)

Extracts structured data from the page using AI vision.

```typescript
const data = await stagehand.extract(
  "extract all product information",
  {
    type: "array",
    items: {
      type: "object",
      properties: {
        name: { type: "string" },
        price: { type: "number" },
        inStock: { type: "boolean" }
      }
    }
  }
);

// Returns: [{ name: "Product A", price: 29.99, inStock: true }, ...]
```

**Schema tips:**
- Use JSON Schema format
- Add `description` to properties for better extraction
- Keep schemas focused on what you need

### 4. agent.execute(instruction)

Runs an autonomous agent for complex multi-step tasks.

```typescript
const result = await stagehand.agent.execute(
  "Log in with email test@example.com and password Test123!, then navigate to account settings and change the display name to 'John Doe'",
  { maxSteps: 15 }
);

console.log(result.success);  // true
console.log(result.message);  // "Successfully updated display name"
console.log(result.actions);  // Array of actions taken
```

**When to use:**
- Multi-step workflows where each step depends on previous
- Tasks requiring decision-making
- When you don't know exact UI structure

### 5. navigate(url)

Standard navigation with wait options.

```typescript
await stagehand.navigate("https://example.com");

// With options
await stagehand.navigate("https://example.com", {
  waitUntil: "networkidle",  // "load" | "domcontentloaded" | "networkidle"
  timeout: 30000
});
```

## Configuration Patterns

### OpenRouter (Any Model)

```typescript
const stagehand = new Stagehand({
  env: "LOCAL",
  model: {
    modelName: "openai/gpt-4o",      // or "anthropic/claude-sonnet-4-20250514"
    apiKey: process.env.OPENROUTER_API_KEY,
    baseURL: "https://openrouter.ai/api/v1"
  }
});
```

### Local Chrome

```typescript
const stagehand = new Stagehand({
  env: "LOCAL",
  model: "google/gemini-2.0-flash",
  localBrowserLaunchOptions: {
    headless: false,  // true = invisible browser
    executablePath: "C:/Program Files/Google/Chrome/Application/chrome.exe",
    viewport: { width: 1280, height: 720 }
  }
});
```

### Browserbase Cloud

```typescript
const stagehand = new Stagehand({
  env: "BROWSERBASE",
  apiKey: process.env.BROWSERBASE_API_KEY,
  projectId: process.env.BROWSERBASE_PROJECT_ID,
  model: "openai/gpt-4o"
});
```

## Common Patterns

### Login Flow

```typescript
async function login(email: string, password: string) {
  await stagehand.navigate("https://app.example.com/login");
  await stagehand.act(`type '${email}' in the email field`);
  await stagehand.act(`type '${password}' in the password field`);
  await stagehand.act("click the Sign In button");
  
  // Wait for redirect
  await stagehand.page.waitForURL("**/dashboard**");
}
```

### Drag and Drop

```typescript
// Natural language (Stagehand interprets visually)
await stagehand.act("drag the first photo from the left panel to the empty slot");

// If that fails, use observe + coordinates
const photos = await stagehand.observe("find draggable photos in the panel");
const slots = await stagehand.observe("find empty slots on the canvas");

// Use Playwright for precise control
const page = stagehand.page;
await page.dragAndDrop(photos[0].selector, slots[0].selector);
```

### Data Extraction with Pagination

```typescript
const allProducts = [];

while (true) {
  const products = await stagehand.extract("extract product names and prices", {
    type: "array",
    items: {
      type: "object",
      properties: {
        name: { type: "string" },
        price: { type: "number" }
      }
    }
  });
  
  allProducts.push(...products);
  
  const nextButton = await stagehand.observe("find the Next Page button");
  if (nextButton.length === 0) break;
  
  await stagehand.act("click the Next Page button");
  await stagehand.page.waitForLoadState("networkidle");
}
```

### Form Filling with Variables

```typescript
const formData = {
  name: "John Doe",
  email: "john@example.com",
  message: "Hello, I'm interested in your product."
};

await stagehand.act(`type '${formData.name}' in the Name field`);
await stagehand.act(`type '${formData.email}' in the Email field`);
await stagehand.act(`type '${formData.message}' in the Message textarea`);
await stagehand.act("click Submit");
```

## Accessing Playwright Directly

Stagehand wraps Playwright. Access it for low-level operations:

```typescript
const page = stagehand.page;           // Playwright Page
const context = stagehand.context;     // Playwright BrowserContext

// Screenshots
await page.screenshot({ path: "screenshot.png" });

// Wait for specific elements
await page.waitForSelector("#loading", { state: "hidden" });

// Evaluate JavaScript
const title = await page.evaluate(() => document.title);

// Network interception
await page.route("**/api/**", route => {
  console.log("API call:", route.request().url());
  route.continue();
});
```

## Model Selection Guide

| Model | Best For | Cost |
|-------|----------|------|
| `openai/gpt-4o` | Complex reasoning, accuracy | $$$ |
| `openai/gpt-4o-mini` | Balance of speed/accuracy | $$ |
| `google/gemini-2.0-flash` | Fast, good vision | $ |
| `anthropic/claude-sonnet-4-20250514` | Nuanced instructions | $$$ |

## Environment Variables

```bash
# OpenRouter (recommended - access any model)
OPENROUTER_API_KEY=sk-or-v1-...

# Or direct provider keys
OPENAI_API_KEY=sk-...
GEMINI_API_KEY=AIza...
ANTHROPIC_API_KEY=sk-ant-...

# For Browserbase cloud
BROWSERBASE_API_KEY=bb_live_...
BROWSERBASE_PROJECT_ID=...

# For local Chrome
CHROME_PATH="C:/Program Files/Google/Chrome/Application/chrome.exe"
```

## Error Handling

```typescript
try {
  await stagehand.act("click the non-existent button");
} catch (error) {
  if (error.message.includes("Could not find element")) {
    // Element not found - check selector or wait longer
  } else if (error.message.includes("timeout")) {
    // Action timed out - page might be slow
  }
}
```

## Resources

- [Examples](examples/) - Working code samples
- [Model Providers](resources/model-providers.md) - Detailed provider comparison
- [Troubleshooting](resources/troubleshooting.md) - Common issues and solutions
- [Official Docs](https://docs.stagehand.dev) - Full API reference
