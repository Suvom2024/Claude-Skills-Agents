import { jest } from '@jest/globals'

// Mock modules before importing capture
jest.unstable_mockModule('playwright', () => ({
  chromium: {
    launch: jest.fn(),
  },
}))

jest.unstable_mockModule('fs', () => ({
  readFileSync: jest.fn(),
  existsSync: jest.fn(),
}))

const { chromium } = await import('playwright')
const { readFileSync, existsSync } = await import('fs')
const {
  loadCookies,
  setupConsoleLogging,
  setupNetworkLogging,
  setupCSPStripping,
  navigateAndWait,
  scrollToLoadContent,
  closeCookieBanners,
  injectCaptureScript,
  triggerCapture,
  pollForCompletion,
  capturePageToFigma,
} = await import('./capture.mjs')

beforeEach(() => {
  jest.clearAllMocks()
  jest.spyOn(console, 'log').mockImplementation(() => {})
  jest.spyOn(console, 'error').mockImplementation(() => {})
})

afterEach(() => {
  console.log.mockRestore()
  console.error.mockRestore()
})

// --- loadCookies ---

describe('loadCookies', () => {
  test('loads and adds cookies when cookies.json exists', () => {
    const cookies = [{ name: 'session', value: 'abc', domain: '.example.com' }]
    existsSync.mockReturnValue(true)
    readFileSync.mockReturnValue(JSON.stringify(cookies))
    const context = { addCookies: jest.fn() }

    loadCookies(context)

    expect(existsSync).toHaveBeenCalled()
    expect(readFileSync).toHaveBeenCalled()
    expect(context.addCookies).toHaveBeenCalledWith(cookies)
  })

  test('does nothing when cookies.json does not exist', () => {
    existsSync.mockReturnValue(false)
    const context = { addCookies: jest.fn() }

    const result = loadCookies(context)

    expect(context.addCookies).not.toHaveBeenCalled()
    expect(result).toBeUndefined()
  })
})

// --- setupConsoleLogging ---

describe('setupConsoleLogging', () => {
  test('registers console and pageerror handlers', () => {
    const handlers = {}
    const page = {
      on: jest.fn((event, handler) => { handlers[event] = handler }),
    }

    setupConsoleLogging(page)

    expect(page.on).toHaveBeenCalledWith('console', expect.any(Function))
    expect(page.on).toHaveBeenCalledWith('pageerror', expect.any(Function))
  })

  test('console handler logs browser messages', () => {
    const handlers = {}
    const page = {
      on: jest.fn((event, handler) => { handlers[event] = handler }),
    }

    setupConsoleLogging(page)
    handlers['console']({ type: () => 'log', text: () => 'hello world' })

    expect(console.log).toHaveBeenCalledWith('  [browser] log: hello world')
  })

  test('pageerror handler logs error messages', () => {
    const handlers = {}
    const page = {
      on: jest.fn((event, handler) => { handlers[event] = handler }),
    }

    setupConsoleLogging(page)
    handlers['pageerror']({ message: 'Something broke' })

    expect(console.log).toHaveBeenCalledWith('  [browser error] Something broke')
  })
})

// --- setupNetworkLogging ---

describe('setupNetworkLogging', () => {
  test('registers request, response, and requestfailed handlers', () => {
    const page = { on: jest.fn() }

    setupNetworkLogging(page)

    expect(page.on).toHaveBeenCalledWith('request', expect.any(Function))
    expect(page.on).toHaveBeenCalledWith('response', expect.any(Function))
    expect(page.on).toHaveBeenCalledWith('requestfailed', expect.any(Function))
  })

  test('request handler logs figma requests', () => {
    const handlers = {}
    const page = {
      on: jest.fn((event, handler) => { handlers[event] = handler }),
    }

    setupNetworkLogging(page)
    handlers['request']({
      url: () => 'https://mcp.figma.com/api/data',
      method: () => 'GET',
      resourceType: () => 'fetch',
    })

    expect(console.log).toHaveBeenCalledWith(
      '  [network] -> GET https://mcp.figma.com/api/data (fetch)'
    )
  })

  test('request handler ignores non-figma requests', () => {
    const handlers = {}
    const page = {
      on: jest.fn((event, handler) => { handlers[event] = handler }),
    }

    setupNetworkLogging(page)
    handlers['request']({
      url: () => 'https://example.com/page',
      method: () => 'GET',
      resourceType: () => 'document',
    })

    expect(console.log).not.toHaveBeenCalled()
  })

  test('response handler logs figma responses', () => {
    const handlers = {}
    const page = {
      on: jest.fn((event, handler) => { handlers[event] = handler }),
    }

    setupNetworkLogging(page)
    handlers['response']({
      url: () => 'https://mcp.figma.com/api/data',
      status: () => 200,
    })

    expect(console.log).toHaveBeenCalledWith(
      '  [network] <- 200 https://mcp.figma.com/api/data'
    )
  })

  test('requestfailed handler logs figma failures', () => {
    const handlers = {}
    const page = {
      on: jest.fn((event, handler) => { handlers[event] = handler }),
    }

    setupNetworkLogging(page)
    handlers['requestfailed']({
      url: () => 'https://mcp.figma.com/api/data',
      failure: () => ({ errorText: 'net::ERR_FAILED' }),
    })

    expect(console.log).toHaveBeenCalledWith(
      '  [network] FAILED https://mcp.figma.com/api/data net::ERR_FAILED'
    )
  })
})

// --- setupCSPStripping ---

describe('setupCSPStripping', () => {
  let routeCallback

  function createRoute({ url, headers, responseHeaders }) {
    const response = {
      headers: () => ({ ...responseHeaders }),
    }
    return {
      request: () => ({
        url: () => url,
        headers: () => headers || {},
      }),
      continue: jest.fn(),
      fetch: jest.fn().mockResolvedValue(response),
      fulfill: jest.fn(),
    }
  }

  function createPage() {
    return {
      route: jest.fn(async (pattern, cb) => { routeCallback = cb }),
    }
  }

  test('passes through event-stream requests', async () => {
    const page = createPage()
    await setupCSPStripping(page)

    const route = createRoute({
      url: 'https://example.com/events',
      headers: { accept: 'text/event-stream' },
    })
    await routeCallback(route)

    expect(route.continue).toHaveBeenCalled()
    expect(route.fetch).not.toHaveBeenCalled()
  })

  test('passes through figma requests', async () => {
    const page = createPage()
    await setupCSPStripping(page)

    const route = createRoute({
      url: 'https://mcp.figma.com/capture.js',
      headers: {},
    })
    await routeCallback(route)

    expect(route.continue).toHaveBeenCalled()
    expect(route.fetch).not.toHaveBeenCalled()
  })

  test('strips CSP headers from normal responses', async () => {
    const page = createPage()
    await setupCSPStripping(page)

    const route = createRoute({
      url: 'https://example.com/page',
      headers: {},
      responseHeaders: {
        'content-type': 'text/html',
        'content-security-policy': "default-src 'self'",
        'content-security-policy-report-only': "default-src 'self'",
      },
    })
    await routeCallback(route)

    expect(route.fetch).toHaveBeenCalledWith({ timeout: 60000 })
    expect(route.fulfill).toHaveBeenCalledWith({
      response: expect.anything(),
      headers: { 'content-type': 'text/html' },
    })
  })

  test('falls back to continue on fetch error', async () => {
    const page = createPage()
    await setupCSPStripping(page)

    const route = createRoute({
      url: 'https://example.com/page',
      headers: {},
    })
    route.fetch.mockRejectedValue(new Error('network error'))
    await routeCallback(route)

    expect(route.continue).toHaveBeenCalled()
  })
})

// --- navigateAndWait ---

describe('navigateAndWait', () => {
  test('navigates to URL and waits', async () => {
    const page = {
      goto: jest.fn().mockResolvedValue(),
      waitForTimeout: jest.fn().mockResolvedValue(),
    }

    await navigateAndWait(page, 'https://example.com')

    expect(page.goto).toHaveBeenCalledWith('https://example.com', {
      waitUntil: 'domcontentloaded',
      timeout: 60000,
    })
    expect(page.waitForTimeout).toHaveBeenCalledWith(10000)
  })
})

// --- scrollToLoadContent ---

describe('scrollToLoadContent', () => {
  test('evaluates scroll script and waits', async () => {
    const page = {
      evaluate: jest.fn().mockResolvedValue(),
      waitForTimeout: jest.fn().mockResolvedValue(),
    }

    await scrollToLoadContent(page)

    expect(page.evaluate).toHaveBeenCalledWith(expect.any(Function))
    expect(page.waitForTimeout).toHaveBeenCalledWith(2000)
  })
})

// --- closeCookieBanners ---

describe('closeCookieBanners', () => {
  test('logs dismissed message when banner is found', async () => {
    const page = {
      evaluate: jest.fn().mockResolvedValue('Clicked: "Accept"'),
      waitForTimeout: jest.fn().mockResolvedValue(),
    }

    await closeCookieBanners(page)

    expect(console.log).toHaveBeenCalledWith('  Clicked: "Accept"')
    expect(page.waitForTimeout).toHaveBeenCalledWith(1000)
  })

  test('logs no banner message when none found', async () => {
    const page = {
      evaluate: jest.fn().mockResolvedValue(null),
      waitForTimeout: jest.fn().mockResolvedValue(),
    }

    await closeCookieBanners(page)

    expect(console.log).toHaveBeenCalledWith('  No cookie banner found')
    // waitForTimeout should not be called for the 1000ms delay
    expect(page.waitForTimeout).not.toHaveBeenCalled()
  })
})

// --- injectCaptureScript ---

describe('injectCaptureScript', () => {
  test('injects script and returns true when figma API is available', async () => {
    const page = {
      context: () => ({
        request: {
          get: jest.fn().mockResolvedValue({
            text: () => Promise.resolve('console.log("figma capture")'),
          }),
        },
      }),
      evaluate: jest.fn()
        .mockResolvedValueOnce(undefined) // script injection
        .mockResolvedValueOnce(true),     // hasFigma check
      waitForTimeout: jest.fn().mockResolvedValue(),
    }

    const result = await injectCaptureScript(page)

    expect(result).toBe(true)
    expect(page.evaluate).toHaveBeenCalledTimes(2)
    expect(page.waitForTimeout).toHaveBeenCalledWith(3000)
  })

  test('returns false when figma API is not available', async () => {
    const page = {
      context: () => ({
        request: {
          get: jest.fn().mockResolvedValue({
            text: () => Promise.resolve('// empty script'),
          }),
        },
      }),
      evaluate: jest.fn()
        .mockResolvedValueOnce(undefined)
        .mockResolvedValueOnce(false),
      waitForTimeout: jest.fn().mockResolvedValue(),
    }

    const result = await injectCaptureScript(page)

    expect(result).toBe(false)
  })
})

// --- triggerCapture ---

describe('triggerCapture', () => {
  test('calls page.evaluate with capture params and logs result', async () => {
    const page = {
      evaluate: jest.fn().mockResolvedValue({ success: true }),
    }

    await triggerCapture(page, 'cap-123', 'https://mcp.figma.com/submit')

    expect(page.evaluate).toHaveBeenCalledWith(
      expect.any(Function),
      { captureId: 'cap-123', endpoint: 'https://mcp.figma.com/submit' }
    )
    expect(console.log).toHaveBeenCalledWith(
      'Capture resolved:', JSON.stringify({ success: true })
    )
  })

  test('logs error when capture fails', async () => {
    const page = {
      evaluate: jest.fn().mockRejectedValue(new Error('timeout')),
    }

    await triggerCapture(page, 'cap-123', 'https://mcp.figma.com/submit')

    expect(console.error).toHaveBeenCalledWith('Capture failed:', 'timeout')
  })
})

// --- pollForCompletion ---

describe('pollForCompletion', () => {
  let originalFetch

  beforeEach(() => {
    originalFetch = globalThis.fetch
    jest.useFakeTimers()
  })

  afterEach(() => {
    globalThis.fetch = originalFetch
    jest.useRealTimers()
  })

  test('returns true on completed status', async () => {
    globalThis.fetch = jest.fn().mockResolvedValue({
      status: 200,
      json: () => Promise.resolve({ status: 'completed', file_key: 'abc123' }),
    })

    const promise = pollForCompletion('cap-123')

    // Advance past the first setTimeout(5000) delay
    await jest.advanceTimersByTimeAsync(5000)

    const result = await promise

    expect(result).toBe(true)
    expect(globalThis.fetch).toHaveBeenCalledWith(
      'https://mcp.figma.com/mcp/capture/cap-123/status'
    )
  })

  test('returns true on error status', async () => {
    globalThis.fetch = jest.fn().mockResolvedValue({
      status: 200,
      json: () => Promise.resolve({ status: 'error', message: 'failed' }),
    })

    const promise = pollForCompletion('cap-err')
    await jest.advanceTimersByTimeAsync(5000)

    const result = await promise

    expect(result).toBe(true)
    expect(console.error).toHaveBeenCalledWith(
      'Capture failed:',
      expect.stringContaining('error')
    )
  })

  test('returns false after timeout (20 polls)', async () => {
    globalThis.fetch = jest.fn().mockResolvedValue({
      status: 200,
      json: () => Promise.resolve({ status: 'processing' }),
    })

    const promise = pollForCompletion('cap-slow')

    for (let i = 0; i < 20; i++) {
      await jest.advanceTimersByTimeAsync(5000)
    }

    const result = await promise

    expect(result).toBe(false)
    expect(globalThis.fetch).toHaveBeenCalledTimes(20)
    expect(console.error).toHaveBeenCalledWith('Timed out waiting for capture to complete.')
  })

  test('handles fetch errors gracefully', async () => {
    globalThis.fetch = jest.fn()
      .mockRejectedValueOnce(new Error('network error'))
      .mockResolvedValueOnce({
        status: 200,
        json: () => Promise.resolve({ status: 'completed' }),
      })

    const promise = pollForCompletion('cap-flaky')

    await jest.advanceTimersByTimeAsync(5000)  // first poll - error
    await jest.advanceTimersByTimeAsync(5000)  // second poll - completed

    const result = await promise

    expect(result).toBe(true)
    expect(globalThis.fetch).toHaveBeenCalledTimes(2)
  })
})

// --- capturePageToFigma ---

describe('capturePageToFigma', () => {
  function createMocks() {
    const page = {
      on: jest.fn(),
      route: jest.fn().mockResolvedValue(),
      goto: jest.fn().mockResolvedValue(),
      waitForTimeout: jest.fn().mockResolvedValue(),
      evaluate: jest.fn().mockResolvedValue(null),
      context: () => ({
        request: {
          get: jest.fn().mockResolvedValue({
            text: () => Promise.resolve('// script'),
          }),
        },
      }),
    }
    const context = {
      newPage: jest.fn().mockResolvedValue(page),
      addCookies: jest.fn(),
    }
    const browser = {
      newContext: jest.fn().mockResolvedValue(context),
      close: jest.fn().mockResolvedValue(),
    }
    chromium.launch.mockResolvedValue(browser)
    existsSync.mockReturnValue(false)

    return { browser, context, page }
  }

  test('aborts when figma API is not available', async () => {
    const { browser, page } = createMocks()
    // First evaluate call: script injection, second: hasFigma check returns false
    page.evaluate
      .mockResolvedValueOnce(null)   // closeCookieBanners
      .mockResolvedValueOnce(null)   // scrollToLoadContent
      .mockResolvedValueOnce(null)   // injectCaptureScript - script injection
      .mockResolvedValueOnce(false)  // injectCaptureScript - hasFigma

    await capturePageToFigma('https://example.com', 'cap-123')

    expect(browser.close).toHaveBeenCalled()
    expect(console.error).toHaveBeenCalledWith('Figma capture API not found. Aborting.')
  })

  test('runs full pipeline when figma API is available', async () => {
    jest.useFakeTimers()
    const { browser, page } = createMocks()

    // Mock fetch for pollForCompletion
    const originalFetch = globalThis.fetch
    globalThis.fetch = jest.fn().mockResolvedValue({
      status: 200,
      json: () => Promise.resolve({ status: 'completed', file_key: 'f123' }),
    })

    page.evaluate
      .mockResolvedValueOnce(null)        // closeCookieBanners
      .mockResolvedValueOnce(null)        // scrollToLoadContent
      .mockResolvedValueOnce(null)        // injectCaptureScript - script injection
      .mockResolvedValueOnce(true)        // injectCaptureScript - hasFigma
      .mockResolvedValueOnce({ ok: true }) // triggerCapture

    const promise = capturePageToFigma('https://example.com', 'cap-123')

    // Advance past pollForCompletion's setTimeout
    await jest.advanceTimersByTimeAsync(5000)

    await promise

    expect(chromium.launch).toHaveBeenCalledWith({ headless: false })
    expect(browser.close).toHaveBeenCalled()
    expect(page.goto).toHaveBeenCalledWith('https://example.com', expect.any(Object))

    globalThis.fetch = originalFetch
    jest.useRealTimers()
  })
})
