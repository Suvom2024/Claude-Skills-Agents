import { chromium } from 'playwright'
import { readFileSync, existsSync } from 'fs'
import { resolve, dirname } from 'path'
import { fileURLToPath } from 'url'

const __dirname = dirname(fileURLToPath(import.meta.url))
const FIGMA_CAPTURE_SCRIPT_URL =
  'https://mcp.figma.com/mcp/html-to-design/capture.js'

export function loadCookies(context) {
  const cookiesPath = resolve(__dirname, 'cookies.json')
  if (existsSync(cookiesPath)) {
    const cookies = JSON.parse(readFileSync(cookiesPath, 'utf-8'))
    return context.addCookies(cookies)
  }
}

export function setupConsoleLogging(page) {
  page.on('console', (msg) => console.log(`  [browser] ${msg.type()}: ${msg.text()}`))
  page.on('pageerror', (err) => console.log(`  [browser error] ${err.message}`))
}

export function setupNetworkLogging(page) {
  page.on('request', (req) => {
    if (req.url().includes('mcp.figma.com')) {
      console.log(`  [network] -> ${req.method()} ${req.url()} (${req.resourceType()})`)
    }
  })
  page.on('response', (resp) => {
    if (resp.url().includes('mcp.figma.com')) {
      console.log(`  [network] <- ${resp.status()} ${resp.url()}`)
    }
  })
  page.on('requestfailed', (req) => {
    if (req.url().includes('mcp.figma.com')) {
      console.log(`  [network] FAILED ${req.url()} ${req.failure()?.errorText}`)
    }
  })
}

export async function setupCSPStripping(page) {
  await page.route('**/*', async (route) => {
    const url = route.request().url()
    const headers = route.request().headers()

    if (headers['accept'] === 'text/event-stream') {
      return route.continue()
    }

    if (url.includes('mcp.figma.com')) {
      return route.continue()
    }

    try {
      const response = await route.fetch({ timeout: 60000 })
      const respHeaders = { ...response.headers() }
      delete respHeaders['content-security-policy']
      delete respHeaders['content-security-policy-report-only']
      await route.fulfill({ response, headers: respHeaders })
    } catch {
      await route.continue()
    }
  })
}

export async function navigateAndWait(page, targetUrl) {
  console.log(`Opening ${targetUrl} ...`)
  await page.goto(targetUrl, { waitUntil: 'domcontentloaded', timeout: 60000 })
  await page.waitForTimeout(10000)
}

export async function scrollToLoadContent(page) {
  console.log('Scrolling page step by step to load all content...')
  await page.evaluate(async () => {
    const delay = (ms) => new Promise((r) => setTimeout(r, ms))
    const step = window.innerHeight
    let y = 0
    while (y < document.body.scrollHeight) {
      y += step
      window.scrollTo({ top: y, behavior: 'smooth' })
      await delay(800)
    }
    await delay(1000)
    window.scrollTo(0, 0)
  })
  await page.waitForTimeout(2000)
}

export async function closeCookieBanners(page) {
  console.log('Dismissing cookie banners...')
  const dismissed = await page.evaluate(() => {
    const selectors = [
      '[id*="cookie"] button[class*="accept"]',
      '[id*="cookie"] button[class*="agree"]',
      '[id*="cookie"] button[class*="allow"]',
      '[id*="cookie"] button[class*="close"]',
      '[class*="cookie"] button[class*="accept"]',
      '[class*="cookie"] button[class*="agree"]',
      '[class*="cookie"] button[class*="allow"]',
      '[class*="cookie"] button[class*="close"]',
      '[id*="consent"] button[class*="accept"]',
      '[id*="consent"] button[class*="agree"]',
      '[class*="consent"] button[class*="accept"]',
      '[class*="consent"] button[class*="agree"]',
      '#onetrust-accept-btn-handler',
      '#onetrust-close-btn-container button',
      '#CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll',
      '#CybotCookiebotDialogBodyButtonAccept',
      'button[data-cookiefirst-action="accept"]',
      '[data-testid="cookie-policy-dialog-accept-button"]',
      '.cc-accept', '.cc-allow', '.cc-dismiss',
      'button',
    ]
    const textPatterns = /^(accept|agree|allow|got it|ok|okay|i understand|accept all|allow all|accept cookies|accept all cookies)$/i

    for (const sel of selectors) {
      const els = document.querySelectorAll(sel)
      for (const el of els) {
        if (!el.offsetParent) continue
        if (sel === 'button') {
          const text = el.textContent?.trim()
          if (text && textPatterns.test(text)) {
            el.click()
            return `Clicked: "${text}"`
          }
        } else {
          el.click()
          return `Clicked: ${sel} ("${el.textContent?.trim()?.slice(0, 40)}")`
        }
      }
    }

    const overlaySelectors = [
      '#onetrust-banner-sdk',
      '#CybotCookiebotDialog',
      '[id*="cookie-banner"]',
      '[class*="cookie-banner"]',
      '[id*="cookie-consent"]',
      '[class*="cookie-consent"]',
      '[id*="gdpr"]',
      '[class*="gdpr"]',
    ]
    for (const sel of overlaySelectors) {
      const el = document.querySelector(sel)
      if (el) {
        el.remove()
        return `Removed: ${sel}`
      }
    }

    return null
  })
  if (dismissed) {
    console.log(`  ${dismissed}`)
    await page.waitForTimeout(1000)
  } else {
    console.log('  No cookie banner found')
  }
}

export async function injectCaptureScript(page) {
  console.log('Injecting Figma capture script...')
  const scriptResponse = await page.context().request.get(FIGMA_CAPTURE_SCRIPT_URL)
  const scriptText = await scriptResponse.text()

  await page.evaluate((src) => {
    const el = document.createElement('script')
    el.textContent = src
    document.head.appendChild(el)
  }, scriptText)

  await page.waitForTimeout(3000)

  const hasFigma = await page.evaluate(
    () => typeof window.figma !== 'undefined' && typeof window.figma.captureForDesign === 'function'
  )
  console.log(`Figma capture API available: ${hasFigma}`)
  return hasFigma
}

export async function triggerCapture(page, captureId, endpoint) {
  console.log('Triggering capture (this may take a while for large pages)...')
  console.log(`  captureId: ${captureId}`)
  console.log(`  endpoint:  ${endpoint}`)

  try {
    const result = await page.evaluate(
      ({ captureId, endpoint }) => {
        return window.figma.captureForDesign({
          captureId,
          endpoint,
          selector: 'body',
        })
      },
      { captureId, endpoint }
    )
    console.log('Capture resolved:', JSON.stringify(result))
  } catch (err) {
    console.error('Capture failed:', err.message)
  }
}

export async function pollForCompletion(captureId) {
  console.log('Polling for completion...')
  const pollUrl = `https://mcp.figma.com/mcp/capture/${captureId}/status`

  for (let i = 0; i < 20; i++) {
    await new Promise((r) => setTimeout(r, 5000))

    try {
      const res = await fetch(pollUrl)
      const data = await res.json()
      console.log(`  Poll ${i + 1}: HTTP ${res.status} — status: ${data.status}`)

      if (data.status === 'completed') {
        console.log('\nDone! Design captured to Figma.')
        if (data.file_key) {
          console.log(`Figma file: https://www.figma.com/design/${data.file_key}`)
        }
        return true
      }

      if (data.status === 'error') {
        console.error('Capture failed:', JSON.stringify(data))
        return true
      }
    } catch (e) {
      console.log(`  Poll ${i + 1}: error — ${e.message}`)
    }
  }

  console.error('Timed out waiting for capture to complete.')
  return false
}

export async function capturePageToFigma(targetUrl, captureId) {
  const endpoint = `https://mcp.figma.com/mcp/capture/${captureId}/submit`

  const browser = await chromium.launch({ headless: false })
  const context = await browser.newContext({
    viewport: { width: 1440, height: 900 },
  })

  await loadCookies(context)

  const page = await context.newPage()

  setupConsoleLogging(page)
  setupNetworkLogging(page)
  await setupCSPStripping(page)

  await navigateAndWait(page, targetUrl)
  await closeCookieBanners(page)
  await scrollToLoadContent(page)

  const hasFigma = await injectCaptureScript(page)
  if (!hasFigma) {
    console.error('Figma capture API not found. Aborting.')
    await browser.close()
    return
  }

  await triggerCapture(page, captureId, endpoint)
  await pollForCompletion(captureId)

  await browser.close()
}

// --- CLI entry point ---
const isCLI = process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)

if (isCLI) {
  const [targetUrl, captureId] = process.argv.slice(2)

  if (!targetUrl || !captureId) {
    console.error(`
Usage: node capture.mjs <url> <captureId>

  url        The web page URL to capture (e.g. https://example.com)
  captureId  A capture ID from Figma MCP's generate_figma_design tool
`)
    process.exit(1)
  }

  capturePageToFigma(targetUrl, captureId)
}
