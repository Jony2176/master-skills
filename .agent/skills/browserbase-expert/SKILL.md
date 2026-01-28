---
name: browserbase-expert
description: Expert knowledge for building web automation and browser-based AI agent projects using Browserbase cloud infrastructure
---

# Browserbase Expert Skill

This skill provides comprehensive knowledge for building projects with **Browserbase** - a cloud platform for running headless browsers at scale. Use this skill when creating any type of web automation, scraping, or browser-based AI agent project.

## What is Browserbase?

Browserbase is a serverless platform for running headless browsers in the cloud. It provides:
- **Cloud Browser Infrastructure**: Managed Chromium instances with automatic scaling
- **Anti-Bot Mitigation**: Stealth mode, CAPTCHA solving, residential proxies
- **Session Management**: Recording, replay, live view, and debugging
- **Framework Compatibility**: Playwright, Puppeteer, Selenium, and Stagehand support
- **AI Integration**: Native support for AI agents through Stagehand and MCP

## Quick Reference

### Environment Variables Required
```bash
BROWSERBASE_API_KEY=your_api_key
BROWSERBASE_PROJECT_ID=your_project_id
# Optional for AI features:
OPENAI_API_KEY=your_openai_key  # For Stagehand with OpenAI
GEMINI_API_KEY=your_gemini_key  # For MCP Server default model
```

### Installation

**Python:**
```bash
pip install browserbase playwright
```

**Node.js:**
```bash
npm install @browserbasehq/sdk playwright-core
# For AI-powered automation:
npm install @browserbasehq/stagehand zod
```

---

## Core Patterns

### Pattern 1: Basic Session with Playwright (Python)

```python
import os
from playwright.sync_api import sync_playwright
from browserbase import Browserbase

bb = Browserbase(api_key=os.environ["BROWSERBASE_API_KEY"])

def run_automation():
    # Create a cloud browser session
    session = bb.sessions.create(
        project_id=os.environ["BROWSERBASE_PROJECT_ID"]
    )
    
    with sync_playwright() as p:
        # Connect to the remote browser
        browser = p.chromium.connect_over_cdp(session.connect_url)
        context = browser.contexts[0]
        page = context.pages[0]
        
        try:
            page.goto("https://example.com")
            title = page.title()
            print(f"Page title: {title}")
        finally:
            page.close()
            browser.close()
    
    print(f"View replay: https://browserbase.com/sessions/{session.id}")

run_automation()
```

### Pattern 2: Basic Session with Playwright (Node.js/TypeScript)

```typescript
import { chromium } from "playwright-core";
import Browserbase from "@browserbasehq/sdk";

const bb = new Browserbase({ apiKey: process.env.BROWSERBASE_API_KEY! });

async function runAutomation() {
  // Create a cloud browser session
  const session = await bb.sessions.create({
    projectId: process.env.BROWSERBASE_PROJECT_ID!,
  });

  // Connect to the remote browser
  const browser = await chromium.connectOverCDP(session.connectUrl);
  const context = browser.contexts()[0];
  const page = context.pages()[0];

  try {
    await page.goto("https://example.com");
    const title = await page.title();
    console.log(`Page title: ${title}`);
  } finally {
    await page.close();
    await browser.close();
  }

  console.log(`View replay: https://browserbase.com/sessions/${session.id}`);
}

runAutomation();
```

### Pattern 3: Session with Proxies and Stealth

```python
from browserbase import Browserbase
import os

bb = Browserbase(api_key=os.environ["BROWSERBASE_API_KEY"])

# Enable proxies with geolocation
session = bb.sessions.create(
    project_id=os.environ["BROWSERBASE_PROJECT_ID"],
    proxies=[
        {
            "type": "browserbase",
            "geolocation": {
                "city": "NEW_YORK",
                "state": "NY",
                "country": "US"
            }
        }
    ]
)
```

```typescript
// Node.js with Advanced Stealth (Scale Plan)
const session = await bb.sessions.create({
  projectId: process.env.BROWSERBASE_PROJECT_ID!,
  browserSettings: {
    advancedStealth: true,
  },
  proxies: true,
});
```

### Pattern 4: Persistent Browser Contexts

Persist cookies, localStorage, and authentication across sessions:

```python
from browserbase import Browserbase
import os

bb = Browserbase(api_key=os.environ["BROWSERBASE_API_KEY"])

# Create a reusable context
context = bb.contexts.create(project_id=os.environ["BROWSERBASE_PROJECT_ID"])

# Use context in sessions (authentication persists)
session = bb.sessions.create(
    project_id=os.environ["BROWSERBASE_PROJECT_ID"],
    browser_context_id=context.id
)
```

### Pattern 5: Live View for Debugging

```python
# Get live view URL for real-time debugging
live_view_links = bb.sessions.debug(session.id)
live_view_url = live_view_links.debugger_fullscreen_url
print(f"Live View: {live_view_url}")

# Optionally open in browser
import webbrowser
webbrowser.open(live_view_url)
```

### Pattern 6: Retrieve Downloads

```python
import time
from browserbase import Browserbase
import os

bb = Browserbase(api_key=os.environ["BROWSERBASE_API_KEY"])

def get_downloads(session_id: str, retry_seconds: int = 20) -> bytes:
    """Retrieve downloaded files as a zip archive."""
    end_time = time.time() + retry_seconds
    
    while time.time() < end_time:
        try:
            response = bb.sessions.downloads.list(session_id)
            if response and len(response.read()) > 22:
                return response.read()
        except Exception:
            pass
        time.sleep(2)
    
    raise TimeoutError("No downloads found")

# Usage after browser downloads a file:
zipped_downloads = get_downloads(session.id)
with open("downloads.zip", "wb") as f:
    f.write(zipped_downloads)
```

---

## AI-Powered Automation with Stagehand

Stagehand is Browserbase's AI-native browser automation framework that provides self-healing selectors and natural language commands.

### Stagehand Basic Example (Node.js)

```typescript
import { Stagehand } from "@browserbasehq/stagehand";
import { z } from "zod";

const stagehand = new Stagehand({
  env: "BROWSERBASE",
  apiKey: process.env.BROWSERBASE_API_KEY,
  projectId: process.env.BROWSERBASE_PROJECT_ID!,
  model: "openai/gpt-4o",
});

async function main() {
  await stagehand.init();
  const page = stagehand.context.pages()[0];

  await page.goto("https://example.com");

  // AI-powered actions with natural language
  await stagehand.act("click the login button");
  await stagehand.act("fill in the email field with 'user@example.com'");

  // Extract structured data
  const { productName, price } = await stagehand.extract(
    "Extract the product name and price",
    z.object({
      productName: z.string(),
      price: z.string(),
    })
  );

  console.log({ productName, price });
  await stagehand.close();
}

main();
```

---

## Agno Framework Integration

Integrate Browserbase with **Agno** AI agents for powerful web-capable autonomous systems.

### Web Research Agent with Agno + Browserbase

```python
"""
Agno agent with Browserbase web browsing capabilities.
This agent can autonomously browse the web, extract data, and complete tasks.
"""
import os
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from playwright.sync_api import sync_playwright
from browserbase import Browserbase
from typing import Optional

# Initialize Browserbase
bb = Browserbase(api_key=os.environ["BROWSERBASE_API_KEY"])


class BrowserbaseTool:
    """Custom Agno tool for web browsing with Browserbase."""
    
    def __init__(self):
        self.session = None
        self.browser = None
        self.page = None
        self.playwright = None
    
    def start_session(self, proxies: bool = False, stealth: bool = False) -> str:
        """Start a new Browserbase browser session."""
        session_config = {
            "project_id": os.environ["BROWSERBASE_PROJECT_ID"],
        }
        if proxies:
            session_config["proxies"] = True
        if stealth:
            session_config["browser_settings"] = {"advanced_stealth": True}
        
        self.session = bb.sessions.create(**session_config)
        
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.connect_over_cdp(
            self.session.connect_url
        )
        context = self.browser.contexts[0]
        self.page = context.pages[0]
        
        return f"Browser session started. Session ID: {self.session.id}"
    
    def navigate(self, url: str) -> str:
        """Navigate to a URL and return the page title."""
        if not self.page:
            return "Error: No browser session. Call start_session first."
        
        self.page.goto(url)
        return f"Navigated to {url}. Title: {self.page.title()}"
    
    def get_page_content(self) -> str:
        """Get the text content of the current page."""
        if not self.page:
            return "Error: No browser session."
        
        return self.page.inner_text("body")[:5000]  # Limit to 5000 chars
    
    def click_element(self, selector: str) -> str:
        """Click an element by CSS selector."""
        if not self.page:
            return "Error: No browser session."
        
        try:
            self.page.click(selector)
            return f"Clicked element: {selector}"
        except Exception as e:
            return f"Error clicking: {e}"
    
    def fill_input(self, selector: str, value: str) -> str:
        """Fill an input field."""
        if not self.page:
            return "Error: No browser session."
        
        try:
            self.page.fill(selector, value)
            return f"Filled {selector} with value"
        except Exception as e:
            return f"Error filling: {e}"
    
    def take_screenshot(self, path: str = "screenshot.png") -> str:
        """Take a screenshot of the current page."""
        if not self.page:
            return "Error: No browser session."
        
        self.page.screenshot(path=path)
        return f"Screenshot saved to {path}"
    
    def close_session(self) -> str:
        """Close the browser session."""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        
        session_url = f"https://browserbase.com/sessions/{self.session.id}"
        return f"Session closed. Replay: {session_url}"


# Create the Agno agent with Browserbase capabilities
browser_tool = BrowserbaseTool()

web_agent = Agent(
    name="Web Research Agent",
    model=OpenAIChat(id="gpt-4o"),
    instructions=[
        "You are a web research agent with full browser capabilities.",
        "You can browse websites, fill forms, click buttons, and extract data.",
        "Always start with start_session() before browsing.",
        "Close the session with close_session() when done.",
        "Use proxies=True for sites that block bots.",
    ],
    tools=[
        browser_tool.start_session,
        browser_tool.navigate,
        browser_tool.get_page_content,
        browser_tool.click_element,
        browser_tool.fill_input,
        browser_tool.take_screenshot,
        browser_tool.close_session,
    ],
    show_tool_calls=True,
)

# Example usage
if __name__ == "__main__":
    web_agent.print_response(
        "Research the top 3 trending topics on Hacker News right now"
    )
```

### Agno Web Scraping Agent (Async Version)

```python
"""
Async Agno agent for high-performance web scraping with Browserbase.
"""
import os
import asyncio
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from playwright.async_api import async_playwright
from browserbase import Browserbase

bb = Browserbase(api_key=os.environ["BROWSERBASE_API_KEY"])


async def create_browser_session() -> dict:
    """Create a Browserbase session and return connection info."""
    session = bb.sessions.create(
        project_id=os.environ["BROWSERBASE_PROJECT_ID"],
        proxies=True  # Enable for better scraping success
    )
    return {
        "session_id": session.id,
        "connect_url": session.connect_url,
        "replay_url": f"https://browserbase.com/sessions/{session.id}"
    }


async def scrape_with_browserbase(url: str, selector: str) -> str:
    """Scrape content from a URL using Browserbase."""
    session = bb.sessions.create(
        project_id=os.environ["BROWSERBASE_PROJECT_ID"]
    )
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(session.connect_url)
        context = browser.contexts[0]
        page = context.pages[0]
        
        await page.goto(url)
        await page.wait_for_selector(selector, timeout=10000)
        
        content = await page.inner_text(selector)
        await browser.close()
    
    return content


# Create specialized scraping agent
scraper_agent = Agent(
    name="Web Scraper",
    model=OpenAIChat(id="gpt-4o-mini"),
    instructions=[
        "You are a web scraping specialist.",
        "Extract structured data from websites efficiently.",
        "Handle pagination and dynamic content loading.",
    ],
    tools=[create_browser_session, scrape_with_browserbase],
)
```

---

## MCP Server Integration

Browserbase provides an MCP (Model Context Protocol) server for seamless integration with Claude Desktop and other MCP-compatible clients.

### Claude Desktop Configuration

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "browserbase": {
      "command": "npx",
      "args": ["@browserbasehq/mcp-server-browserbase"],
      "env": {
        "BROWSERBASE_API_KEY": "your_api_key",
        "BROWSERBASE_PROJECT_ID": "your_project_id",
        "GEMINI_API_KEY": "your_gemini_api_key"
      }
    }
  }
}
```

### MCP with Custom Model (OpenAI/Claude)

```json
{
  "mcpServers": {
    "browserbase": {
      "command": "npx",
      "args": [
        "@browserbasehq/mcp-server-browserbase",
        "--modelName", "gpt-4o",
        "--modelApiKey", "your_openai_api_key"
      ],
      "env": {
        "BROWSERBASE_API_KEY": "your_api_key",
        "BROWSERBASE_PROJECT_ID": "your_project_id"
      }
    }
  }
}
```

### MCP with Advanced Features

```json
{
  "mcpServers": {
    "browserbase": {
      "command": "npx",
      "args": [
        "@browserbasehq/mcp-server-browserbase",
        "--proxies",
        "--advancedStealth",
        "--browserWidth", "1920",
        "--browserHeight", "1080"
      ],
      "env": {
        "BROWSERBASE_API_KEY": "your_api_key",
        "BROWSERBASE_PROJECT_ID": "your_project_id",
        "GEMINI_API_KEY": "your_gemini_api_key"
      }
    }
  }
}
```

### MCP Available Flags

| Flag | Description |
|------|-------------|
| `--proxies` | Enable residential proxies |
| `--advancedStealth` | Enable advanced anti-detection (Scale Plan) |
| `--keepAlive` | Keep session alive after disconnect |
| `--contextId <id>` | Use persistent browser context |
| `--browserWidth <n>` | Viewport width (default: 1024) |
| `--browserHeight <n>` | Viewport height (default: 768) |
| `--modelName <model>` | AI model: gpt-4o, claude-3-5-sonnet, gemini-2.0-flash |
| `--modelApiKey <key>` | API key for custom model |

---

## Google Integration Examples

### Google Search Automation

```python
"""
Automated Google Search with Browserbase.
Uses proxies and stealth to avoid detection.
"""
import os
from playwright.sync_api import sync_playwright
from browserbase import Browserbase

bb = Browserbase(api_key=os.environ["BROWSERBASE_API_KEY"])


def google_search(query: str, num_results: int = 10) -> list[dict]:
    """
    Perform a Google search and extract results.
    
    Args:
        query: Search query string
        num_results: Number of results to return
    
    Returns:
        List of search results with title, url, and snippet
    """
    # Use proxies for Google to avoid blocks
    session = bb.sessions.create(
        project_id=os.environ["BROWSERBASE_PROJECT_ID"],
        proxies=True,
        browser_settings={
            "viewport": {"width": 1920, "height": 1080}
        }
    )
    
    results = []
    
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(session.connect_url)
        context = browser.contexts[0]
        page = context.pages[0]
        
        try:
            # Navigate to Google
            page.goto("https://www.google.com")
            
            # Accept cookies if prompted
            try:
                page.click("button:has-text('Accept all')", timeout=3000)
            except:
                pass
            
            # Perform search
            page.fill("textarea[name='q']", query)
            page.press("textarea[name='q']", "Enter")
            page.wait_for_selector("#search", timeout=10000)
            
            # Extract results
            items = page.query_selector_all("#search .g")[:num_results]
            
            for item in items:
                try:
                    title_el = item.query_selector("h3")
                    link_el = item.query_selector("a")
                    snippet_el = item.query_selector("[data-sncf]")
                    
                    if title_el and link_el:
                        results.append({
                            "title": title_el.inner_text(),
                            "url": link_el.get_attribute("href"),
                            "snippet": snippet_el.inner_text() if snippet_el else ""
                        })
                except:
                    continue
            
        finally:
            browser.close()
    
    print(f"Session replay: https://browserbase.com/sessions/{session.id}")
    return results


# Example usage
if __name__ == "__main__":
    results = google_search("Python web automation", num_results=5)
    for r in results:
        print(f"\n{r['title']}\n{r['url']}\n{r['snippet'][:100]}...")
```

### Google Forms Automation

```python
"""
Automate Google Forms submission with Browserbase.
"""
import os
from playwright.sync_api import sync_playwright
from browserbase import Browserbase

bb = Browserbase(api_key=os.environ["BROWSERBASE_API_KEY"])


def fill_google_form(form_url: str, responses: dict) -> str:
    """
    Fill and submit a Google Form.
    
    Args:
        form_url: URL of the Google Form
        responses: Dict mapping question text to answers
                   For radio: string value
                   For checkbox: list of strings
                   For text: string value
    
    Returns:
        Session replay URL
    """
    session = bb.sessions.create(
        project_id=os.environ["BROWSERBASE_PROJECT_ID"]
    )
    
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(session.connect_url)
        context = browser.contexts[0]
        page = context.pages[0]
        
        try:
            page.goto(form_url)
            page.wait_for_timeout(2000)
            
            for question, answer in responses.items():
                if isinstance(answer, list):
                    # Checkbox answers
                    for option in answer:
                        page.click(f'[role="checkbox"][aria-label="{option}"]')
                        page.wait_for_timeout(500)
                elif isinstance(answer, str):
                    # Try radio button first
                    radio = page.locator(f'[role="radio"][data-value="{answer}"]')
                    if radio.count() > 0:
                        radio.click()
                    else:
                        # Text input
                        input_field = page.locator('input[type="text"]').first
                        input_field.fill(answer)
                    page.wait_for_timeout(500)
            
            # Submit form
            page.click('div[role="button"]:has-text("Submit")')
            page.wait_for_timeout(3000)
            
        finally:
            browser.close()
    
    return f"https://browserbase.com/sessions/{session.id}"


# Example usage
if __name__ == "__main__":
    form_data = {
        "superpower": "Time Travel",
        "features_used": ["Stealth Mode", "Proxies"],
        "coolest_build": "An AI agent that researches topics autonomously"
    }
    
    replay_url = fill_google_form(
        "https://forms.gle/your-form-id",
        form_data
    )
    print(f"Form submitted! Replay: {replay_url}")
```

### Google OAuth Authentication with Context Persistence

```python
"""
Handle Google OAuth login with persistent sessions.
Login once, reuse authentication across sessions.
"""
import os
from playwright.sync_api import sync_playwright
from browserbase import Browserbase

bb = Browserbase(api_key=os.environ["BROWSERBASE_API_KEY"])


def create_authenticated_context() -> str:
    """
    Create a context with Google authentication.
    Returns context_id for future sessions.
    """
    # Create persistent context
    context = bb.contexts.create(
        project_id=os.environ["BROWSERBASE_PROJECT_ID"]
    )
    
    # Start session with this context
    session = bb.sessions.create(
        project_id=os.environ["BROWSERBASE_PROJECT_ID"],
        browser_context_id=context.id
    )
    
    # Get live view URL for manual login
    debug_info = bb.sessions.debug(session.id)
    print(f"Manual login required!")
    print(f"Live View: {debug_info.debugger_fullscreen_url}")
    
    input("Press Enter after logging into Google...")
    
    # Context now has authentication cookies
    return context.id


def use_authenticated_session(context_id: str):
    """Use a previously authenticated context."""
    session = bb.sessions.create(
        project_id=os.environ["BROWSERBASE_PROJECT_ID"],
        browser_context_id=context_id
    )
    
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(session.connect_url)
        context = browser.contexts[0]
        page = context.pages[0]
        
        # Navigate to Google service - should be logged in
        page.goto("https://mail.google.com")
        
        # Already authenticated!
        print(f"Page title: {page.title()}")
        
        browser.close()
    
    return session.id
```

---

## Session Configuration Reference

### Complete Session Options

```python
session = bb.sessions.create(
    # Required
    project_id="your_project_id",
    
    # Proxy Configuration
    proxies=True,  # Enable default US proxies
    # OR specify geolocation:
    proxies=[{
        "type": "browserbase",
        "geolocation": {
            "city": "LONDON",
            "country": "GB"
        }
    }],
    # OR bring your own proxy:
    proxies=[{
        "type": "external",
        "server": "http://proxy.example.com:8080",
        "username": "user",
        "password": "pass"
    }],
    
    # Browser Settings
    browser_settings={
        "advanced_stealth": True,  # Scale Plan only
        "solve_captchas": True,    # Default: True
        "viewport": {
            "width": 1920,
            "height": 1080
        }
    },
    
    # Context & Persistence
    browser_context_id="ctx_xxx",  # Reuse authentication
    keep_alive=True,               # Keep session alive after disconnect
    
    # Recording & Logging
    enable_session_recording=True,  # Default: True
    enable_logging=True,            # Default: True
    
    # Region (decrease latency)
    region="us-west-2",  # Or: us-east-1, eu-central-1, etc.
)
```

---

## Best Practices

### 1. Always Use Default Context
```python
# CORRECT - Use default context for stealth features
context = browser.contexts[0]
page = context.pages[0]

# AVOID - Creating new context breaks some stealth features
# context = browser.new_context()  # Don't do this
```

### 2. Handle Connection Timeouts
```python
# Connect within 5 minutes or session terminates
# For long waits, use keep_alive:
session = bb.sessions.create(
    project_id=os.environ["BROWSERBASE_PROJECT_ID"],
    keep_alive=True
)
```

### 3. Proper Cleanup
```python
try:
    # Your automation code
    pass
finally:
    page.close()
    browser.close()
    # Session automatically ends and recording is saved
```

### 4. CAPTCHA Handling
```python
# CAPTCHA solving is automatic, but listen for events:
def handle_console(msg):
    if msg.text == "browserbase-solving-started":
        print("Solving CAPTCHA...")
    elif msg.text == "browserbase-solving-finished":
        print("CAPTCHA solved!")

page.on("console", handle_console)
```

### 5. Optimize Performance
```python
# Use domcontentloaded instead of full load
page.goto("https://example.com", wait_until="domcontentloaded")

# Block unnecessary resources
page.route("**/*.{png,jpg,jpeg,gif,svg,ico}", lambda route: route.abort())
page.route("**/analytics.js", lambda route: route.abort())
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| ERR_TUNNEL_CONNECTION_FAILED | Site blocked by proxy. Try without proxies or contact support |
| Session timeout | Use `keep_alive=True` for long-running tasks |
| CAPTCHA not solved | Enable proxies, wait up to 30s for solution |
| Stealth detected | Enable `advanced_stealth` (Scale Plan) |
| Slow performance | Use region closest to your server |

---

## Resources

- **Documentation**: https://docs.browserbase.com
- **Stagehand Docs**: https://docs.stagehand.dev
- **GitHub**: https://github.com/browserbase
- **Templates**: https://www.browserbase.com/templates
- **Playground**: https://www.browserbase.com/playground
- **Support**: support@browserbase.com
