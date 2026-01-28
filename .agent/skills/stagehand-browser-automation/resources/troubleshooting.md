# Troubleshooting Stagehand

## Common Issues

### 1. Chrome Not Found (LOCAL mode)

**Error:** `Could not find Chrome installation`

**Solution:**
```bash
# Set Chrome path explicitly
export CHROME_PATH="/path/to/chrome"

# Windows common paths:
# C:\Program Files\Google\Chrome\Application\chrome.exe
# C:\Program Files (x86)\Google\Chrome\Application\chrome.exe

# Mac:
# /Applications/Google Chrome.app/Contents/MacOS/Google Chrome

# Linux:
# /usr/bin/google-chrome
# /usr/bin/chromium-browser
```

Or in code:
```typescript
localBrowserLaunchOptions: {
  executablePath: "C:/Program Files/Google/Chrome/Application/chrome.exe"
}
```

### 2. Element Not Found

**Error:** `Could not find element matching instruction`

**Solutions:**

1. **Wait for page load:**
```typescript
await stagehand.page.waitForLoadState("networkidle");
await stagehand.act("click the button");
```

2. **Be more specific:**
```typescript
// Too vague
await stagehand.act("click submit");

// Better
await stagehand.act("click the blue Submit button in the login form");
```

3. **Use observe first:**
```typescript
const buttons = await stagehand.observe("find all submit buttons");
if (buttons.length > 0) {
  await stagehand.act(buttons[0]);
}
```

### 3. Action Timeout

**Error:** `Action timed out after 30000ms`

**Solutions:**

1. **Increase timeout:**
```typescript
await stagehand.act("click the slow-loading button", {
  timeout: 60000  // 60 seconds
});
```

2. **Wait explicitly:**
```typescript
await stagehand.page.waitForSelector("#slow-element", { timeout: 60000 });
await stagehand.act("click the element");
```

### 4. Drag and Drop Fails

**Problem:** AI-based drag doesn't work on some sites.

**Solutions:**

1. **Try Playwright directly:**
```typescript
const page = stagehand.page;
await page.dragAndDrop("#source", "#target");
```

2. **Use mouse events:**
```typescript
const page = stagehand.page;
const source = await page.locator("#source").boundingBox();
const target = await page.locator("#target").boundingBox();

await page.mouse.move(source.x + source.width/2, source.y + source.height/2);
await page.mouse.down();
await page.mouse.move(target.x + target.width/2, target.y + target.height/2);
await page.mouse.up();
```

3. **Use HTML5 events:** See `examples/drag-drop-pattern.ts`

### 5. Python SDK LOCAL Mode Limited

**Problem:** Python SDK LOCAL mode only supports OpenAI models.

**Solutions:**

1. **Use TypeScript for LOCAL mode** (recommended)

2. **Use Browserbase cloud with Python:**
```python
client = AsyncStagehand(
    browserbase_api_key="...",
    browserbase_project_id="...",
    model_api_key="..."  # Supports any provider
)
```

3. **Run TypeScript MCP server, call from Python via HTTP**

### 6. API Rate Limits

**Error:** `429 Too Many Requests`

**Solutions:**

1. **Add delays between actions:**
```typescript
await stagehand.act("click button 1");
await new Promise(r => setTimeout(r, 1000));
await stagehand.act("click button 2");
```

2. **Use a cheaper model for development:**
```typescript
model: "google/gemini-2.0-flash"  // Much higher rate limits
```

3. **Implement retry logic:**
```typescript
async function actWithRetry(instruction: string, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await stagehand.act(instruction);
    } catch (error) {
      if (error.message.includes("429") && i < maxRetries - 1) {
        await new Promise(r => setTimeout(r, 2000 * (i + 1)));
        continue;
      }
      throw error;
    }
  }
}
```

### 7. Session Disconnected (Browserbase)

**Error:** `Session disconnected` or `Browser closed unexpectedly`

**Solutions:**

1. **Enable keepAlive:**
```typescript
browserbaseSessionCreateParams: {
  keepAlive: true
}
```

2. **Handle reconnection:**
```typescript
try {
  await stagehand.act("...");
} catch (error) {
  if (error.message.includes("disconnected")) {
    await stagehand.init();  // Reinitialize
    await stagehand.act("...");  // Retry
  }
}
```

### 8. Captcha Blocking

**Problem:** Site shows captcha that blocks automation.

**Solutions:**

1. **Use Browserbase with captcha solving:**
```typescript
browserbaseSessionCreateParams: {
  browserSettings: {
    solveCaptchas: true
  }
}
```

2. **Use stealth mode:**
```typescript
browserbaseSessionCreateParams: {
  browserSettings: {
    advancedStealth: true
  }
}
```

### 9. Iframe Content

**Problem:** Can't interact with content inside iframes.

**Solution:**
```typescript
// Get the iframe
const frame = stagehand.page.frameLocator("#my-iframe");

// Or switch context
const frameElement = await stagehand.page.waitForSelector("iframe");
const frame = await frameElement.contentFrame();

// Now use Playwright on the frame
await frame.click("button");
```

### 10. OpenRouter "Invalid Model" Error

**Error:** `Model not found` or `Invalid model`

**Solution:** Use correct model format:
```typescript
// Wrong
model: "gpt-4o"

// Correct
model: {
  modelName: "openai/gpt-4o",  // Always include provider prefix
  apiKey: process.env.OPENROUTER_API_KEY,
  baseURL: "https://openrouter.ai/api/v1"
}
```

## Debug Mode

Enable verbose logging:

```typescript
const stagehand = new Stagehand({
  // ... other options
  logger: (log) => {
    console.log(`[${log.category}] ${log.message}`);
  }
});
```

## Getting Help

1. Check [Stagehand GitHub Issues](https://github.com/browserbase/stagehand/issues)
2. Join [Stagehand Discord](https://stagehand.dev/discord)
3. Review [Official Docs](https://docs.stagehand.dev)
