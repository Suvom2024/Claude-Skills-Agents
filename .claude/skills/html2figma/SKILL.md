---
name: html2figma
description: Capture a web page to Figma using the Playwright-based capture script.
---


## Input

The user provides: $ARGUMENTS

This should be a URL of the web page to capture (e.g. `https://example.com`).
If no URL is provided, ask the user for one.

## Workflow

Follow these steps in order:

### Step 1 — Verify prerequisites

Before doing anything else, confirm these two prerequisites:

1. **Node.js is installed.** Run `node --version` and check that it succeeds. If not, tell the user to install Node.js and stop.
2. **Figma MCP remote server is connected.** Call the `whoami` MCP tool. If it returns the authenticated user info, the connection is good. If it errors or is unavailable, tell the user that the Figma MCP server is not connected and stop.

### Step 2 — Get a capture ID from Figma

Call the `generate_figma_design` MCP tool **without** `outputMode` or `captureId` to get capture options and a new `captureId`. Let the user choose the output mode (newFile, existingFile, or clipboard). If they choose `newFile`, auto-generate a file name from the URL hostname. If they choose `existingFile`, ask for the Figma file key.

Then call `generate_figma_design` again with the chosen `outputMode` (and `fileKey`/`fileName`/`planKey` if applicable) to obtain the `captureId`.

### Step 3 — Run the capture script

Run the Playwright capture script located at `figma-capture/capture.mjs`:

```
node figma-capture/capture.mjs <url> <captureId>
```

This script:
- Opens the page in a browser (loads cookies from `figma-capture/cookies.json` if present)
- Strips CSP headers so the Figma capture script can be injected
- Scrolls the page to trigger lazy-loaded content
- Injects the Figma capture script and calls `figma.captureForDesign()`
- Polls the status endpoint and prints the result

Let the script run to completion. It may take a minute or more for large pages. Use a timeout of at least 300 seconds (5 minutes).

### Step 4 — Verify completion

After the script finishes, call `generate_figma_design` with the `captureId` to poll for final status. Repeat every 5 seconds up to 10 times until `status` is `completed`.

Report the Figma file URL to the user when done.

## Error handling

- If `cookies.json` is missing, warn the user that authenticated pages won't work without it.
- If the capture script fails, show the error output and suggest checking that Playwright is installed (`npx playwright install chromium`).
- If polling times out, tell the user the capture may still be processing and provide the captureId so they can check manually.
