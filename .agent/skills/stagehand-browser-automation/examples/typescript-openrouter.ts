/**
 * Stagehand TypeScript - OpenRouter Example
 * 
 * OpenRouter allows using ANY model (OpenAI, Anthropic, Google, etc.)
 * with a single API key.
 * 
 * Run with: npx tsx typescript-openrouter.ts
 * 
 * Requirements:
 * - OPENROUTER_API_KEY in environment
 * - Chrome installed (for LOCAL mode)
 */

import { Stagehand } from "@browserbasehq/stagehand";

// Available models via OpenRouter
const MODELS = {
  // OpenAI
  GPT4O: "openai/gpt-4o",
  GPT4O_MINI: "openai/gpt-4o-mini",
  
  // Anthropic
  CLAUDE_SONNET: "anthropic/claude-sonnet-4-20250514",
  CLAUDE_HAIKU: "anthropic/claude-3-5-haiku",
  
  // Google
  GEMINI_FLASH: "google/gemini-2.0-flash",
  GEMINI_PRO: "google/gemini-2.5-pro-preview-06-05",
  
  // Meta
  LLAMA: "meta-llama/llama-3.3-70b-instruct",
};

async function main() {
  // Use OpenRouter with any model
  const stagehand = new Stagehand({
    env: "LOCAL",
    model: {
      modelName: MODELS.GPT4O,  // Change this to try different models
      apiKey: process.env.OPENROUTER_API_KEY,
      baseURL: "https://openrouter.ai/api/v1",
    },
    localBrowserLaunchOptions: {
      headless: false,
      viewport: { width: 1280, height: 720 },
    },
  });

  try {
    await stagehand.init();
    console.log(`Using model: ${MODELS.GPT4O}`);

    // Example: Search on Google
    await stagehand.navigate("https://www.google.com");
    
    // Handle cookie consent if present
    try {
      await stagehand.act("click Accept All cookies button if visible", {
        timeout: 5000,
      });
    } catch {
      // Cookie dialog might not appear
    }

    // Perform search
    await stagehand.act("type 'Stagehand browser automation' in the search box");
    await stagehand.act("press Enter or click the search button");

    // Wait for results
    await stagehand.page.waitForLoadState("networkidle");

    // Extract search results
    const results = await stagehand.extract(
      "extract the titles and URLs of the first 5 search results",
      {
        type: "array",
        items: {
          type: "object",
          properties: {
            title: { type: "string" },
            url: { type: "string" },
            snippet: { type: "string" },
          },
        },
      }
    );

    console.log("Search results:");
    results.forEach((r: any, i: number) => {
      console.log(`${i + 1}. ${r.title}`);
      console.log(`   ${r.url}`);
    });

  } catch (error) {
    console.error("Error:", error);
  } finally {
    await stagehand.close();
  }
}

main();
