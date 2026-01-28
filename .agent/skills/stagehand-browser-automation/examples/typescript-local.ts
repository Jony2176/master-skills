/**
 * Stagehand TypeScript - Local Mode Example
 * 
 * Run with: npx tsx typescript-local.ts
 * 
 * Requirements:
 * - Chrome installed locally
 * - OPENROUTER_API_KEY or GEMINI_API_KEY in environment
 */

import { Stagehand } from "@browserbasehq/stagehand";

async function main() {
  // Initialize Stagehand in LOCAL mode
  const stagehand = new Stagehand({
    env: "LOCAL",
    model: {
      modelName: "google/gemini-2.0-flash",
      apiKey: process.env.GEMINI_API_KEY,
    },
    localBrowserLaunchOptions: {
      headless: false, // Set to true for invisible browser
      viewport: { width: 1280, height: 720 },
      // Uncomment if Chrome is not auto-detected:
      // executablePath: "C:/Program Files/Google/Chrome/Application/chrome.exe",
    },
  });

  try {
    // Initialize the browser
    await stagehand.init();
    console.log("Browser initialized");

    // Navigate to a website
    await stagehand.navigate("https://news.ycombinator.com");
    console.log("Navigated to Hacker News");

    // Use observe to find elements
    const topStories = await stagehand.observe("find the top 3 story titles");
    console.log(`Found ${topStories.length} stories`);

    // Use extract to get structured data
    const data = await stagehand.extract(
      "extract the titles and point counts of the top 5 stories",
      {
        type: "array",
        items: {
          type: "object",
          properties: {
            title: { type: "string", description: "Story title" },
            points: { type: "number", description: "Number of points" },
            comments: { type: "number", description: "Number of comments" },
          },
        },
      }
    );
    console.log("Extracted data:", JSON.stringify(data, null, 2));

    // Use act to perform an action
    await stagehand.act("click on the first story title");
    console.log("Clicked on first story");

    // Wait a moment to see the result
    await new Promise((resolve) => setTimeout(resolve, 3000));

  } catch (error) {
    console.error("Error:", error);
  } finally {
    // Always close the browser
    await stagehand.close();
    console.log("Browser closed");
  }
}

main();
