/**
 * Stagehand - Drag and Drop Pattern
 * 
 * Multiple approaches for drag-and-drop operations:
 * 1. Natural language (Stagehand AI)
 * 2. Observe + Playwright
 * 3. Direct Playwright coordinates
 * 
 * Run with: npx tsx drag-drop-pattern.ts
 */

import { Stagehand } from "@browserbasehq/stagehand";

async function main() {
  const stagehand = new Stagehand({
    env: "LOCAL",
    model: {
      modelName: "openai/gpt-4o",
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

    // Navigate to a drag-drop demo page
    await stagehand.navigate("https://the-internet.herokuapp.com/drag_and_drop");
    console.log("Navigated to drag-drop demo");

    // =====================================================
    // APPROACH 1: Natural Language (Recommended first try)
    // =====================================================
    console.log("\n--- Approach 1: Natural Language ---");
    
    try {
      await stagehand.act("drag column A to column B");
      console.log("Natural language drag succeeded!");
    } catch (error) {
      console.log("Natural language approach failed, trying alternatives...");
    }

    // Reload page for next approach
    await stagehand.navigate("https://the-internet.herokuapp.com/drag_and_drop");

    // =====================================================
    // APPROACH 2: Observe + Playwright dragAndDrop
    // =====================================================
    console.log("\n--- Approach 2: Observe + Playwright ---");

    // Use observe to find elements
    const sources = await stagehand.observe("find the draggable column A");
    const targets = await stagehand.observe("find the drop target column B");

    if (sources.length > 0 && targets.length > 0) {
      const page = stagehand.page;
      
      // Use Playwright's dragAndDrop with selectors from observe
      await page.dragAndDrop(sources[0].selector, targets[0].selector);
      console.log("Observe + Playwright drag succeeded!");
    }

    // Reload for next approach
    await stagehand.navigate("https://the-internet.herokuapp.com/drag_and_drop");

    // =====================================================
    // APPROACH 3: Direct Coordinates (Most reliable)
    // =====================================================
    console.log("\n--- Approach 3: Direct Coordinates ---");

    const page = stagehand.page;

    // Get bounding boxes of elements
    const sourceBox = await page.locator("#column-a").boundingBox();
    const targetBox = await page.locator("#column-b").boundingBox();

    if (sourceBox && targetBox) {
      // Calculate center points
      const sourceX = sourceBox.x + sourceBox.width / 2;
      const sourceY = sourceBox.y + sourceBox.height / 2;
      const targetX = targetBox.x + targetBox.width / 2;
      const targetY = targetBox.y + targetBox.height / 2;

      // Perform drag with mouse events
      await page.mouse.move(sourceX, sourceY);
      await page.mouse.down();
      
      // Move in steps (more reliable for some apps)
      const steps = 10;
      for (let i = 1; i <= steps; i++) {
        const progress = i / steps;
        const currentX = sourceX + (targetX - sourceX) * progress;
        const currentY = sourceY + (targetY - sourceY) * progress;
        await page.mouse.move(currentX, currentY);
        await new Promise(r => setTimeout(r, 20));
      }
      
      await page.mouse.up();
      console.log("Coordinate-based drag succeeded!");
    }

    // =====================================================
    // APPROACH 4: HTML5 Drag Events (For stubborn apps)
    // =====================================================
    console.log("\n--- Approach 4: HTML5 Drag Events ---");

    await stagehand.navigate("https://the-internet.herokuapp.com/drag_and_drop");

    // Inject JavaScript to simulate HTML5 drag events
    await page.evaluate(() => {
      const source = document.querySelector("#column-a") as HTMLElement;
      const target = document.querySelector("#column-b") as HTMLElement;

      if (!source || !target) return;

      // Create a DataTransfer object
      const dataTransfer = new DataTransfer();

      // Dispatch dragstart on source
      source.dispatchEvent(
        new DragEvent("dragstart", {
          bubbles: true,
          cancelable: true,
          dataTransfer,
        })
      );

      // Dispatch dragenter and dragover on target
      target.dispatchEvent(
        new DragEvent("dragenter", {
          bubbles: true,
          cancelable: true,
          dataTransfer,
        })
      );

      target.dispatchEvent(
        new DragEvent("dragover", {
          bubbles: true,
          cancelable: true,
          dataTransfer,
        })
      );

      // Dispatch drop on target
      target.dispatchEvent(
        new DragEvent("drop", {
          bubbles: true,
          cancelable: true,
          dataTransfer,
        })
      );

      // Dispatch dragend on source
      source.dispatchEvent(
        new DragEvent("dragend", {
          bubbles: true,
          cancelable: true,
          dataTransfer,
        })
      );
    });

    console.log("HTML5 events drag completed!");

    // Verify result
    await new Promise(r => setTimeout(r, 1000));
    
    const columnAText = await page.locator("#column-a header").textContent();
    const columnBText = await page.locator("#column-b header").textContent();
    
    console.log(`\nResult: Column A = "${columnAText}", Column B = "${columnBText}"`);

  } catch (error) {
    console.error("Error:", error);
  } finally {
    await stagehand.close();
  }
}

main();
