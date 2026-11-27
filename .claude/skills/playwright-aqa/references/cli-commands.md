# Playwright CLI Commands

Load this file when the user asks about running tests, debugging failures, generating selectors, inspecting traces, or CI invocation.

## Running tests

### The basics

```bash
npx playwright test                          # run everything
npx playwright test tests/login.spec.ts      # single file
npx playwright test --grep "checkout"        # by test name (regex)
npx playwright test --grep @smoke            # by tag
npx playwright test --grep-invert @slow      # exclude tag
```

### Project selection

Projects are defined in `playwright.config.ts` (e.g. `chromium-desktop`, `api`).

```bash
npx playwright test --project=chromium-desktop
npx playwright test --project=api --project=chromium-desktop
```

### Workers and parallelism

```bash
npx playwright test --workers=1              # serial, useful for debugging
npx playwright test --workers=4              # override config
npx playwright test --fully-parallel         # force parallel
```

Drop to `--workers=1` when a flake only reproduces under specific ordering.

### Repeat and shard

```bash
npx playwright test --repeat-each=10         # run each test 10 times (flake hunting)
npx playwright test --retries=0              # disable retries to see true failure rate
npx playwright test --shard=1/4              # split across 4 machines in CI
```

### Changed files only

```bash
npx playwright test --only-changed           # run tests affected by git diff
```

---

## Debugging

### UI mode — the primary debugging tool

```bash
npx playwright test --ui
```

Opens a GUI with:
- Full test list, runnable one-by-one or in groups
- Time-travel debugging: step through actions, see DOM snapshots at each step
- Locator picker with live highlighting
- Network tab showing every request/response
- Console output per step
- Watch mode — re-runs automatically on file save

**Reach for this first.** It replaces `--debug`, `--headed`, and trace viewer for 90% of debugging.

### Inspector mode

```bash
npx playwright test --debug
npx playwright test tests/login.spec.ts --debug
```

Opens Playwright Inspector — pauses at each action, lets you step through, inspect locators, and record new actions into the test. Useful when you want to debug a specific scenario end-to-end.

### Headed mode

```bash
npx playwright test --headed                 # see the browser
npx playwright test --headed --slow-mo=500   # add delay between actions (ms)
```

Useful for reproducing visual bugs that aren't visible in headless.

### Trace viewer (post-mortem)

When a test fails in CI and you have the trace file:

```bash
npx playwright show-trace test-results/.../trace.zip
```

Or with a URL (common in CI artifact links):

```bash
npx playwright show-trace https://ci.example.com/artifacts/trace.zip
```

Trace shows everything: actions, screenshots, DOM snapshots, network, console.

Enable traces for failures in config:

```ts
use: { trace: 'on-first-retry' }   // recommended — only on retry
// or
use: { trace: 'retain-on-failure' } // keep trace only if test failed
```

### Pausing mid-test

Insert a pause to drop into the Inspector at a specific point:

```ts
await page.pause();
```

Remove before committing. (Better: use UI mode to step through instead.)

---

## Reports

```bash
npx playwright show-report                   # opens last HTML report
npx playwright show-report path/to/report    # specific report
npx playwright merge-reports --reporter=html ./blob-reports  # merge sharded CI reports
```

For CI sharding, use `blob` reporter per shard, then merge at the end.

---

## Codegen — record interactions

Generates test code by recording clicks/typing in a real browser.

```bash
npx playwright codegen https://example.com
npx playwright codegen --target=javascript   # default: TypeScript
npx playwright codegen --viewport-size=1280,720
npx playwright codegen --device="iPhone 15"
npx playwright codegen --load-storage=auth-state.json   # start logged in
```

**Codegen output is a starting point, not final code.** Always refactor:
- Move selectors into Page Objects
- Replace `page.locator('...')` with semantic `getByRole` / `getByTestId`
- Remove brittle selectors (auto-generated classes, nth-child)
- Add meaningful assertions

---

## Installation and setup

```bash
npm init playwright@latest                   # new project scaffold
npx playwright install                       # download browsers
npx playwright install chromium              # specific browser only
npx playwright install --with-deps           # + system deps (Linux CI)
npx playwright install-deps                  # just the system deps
```

In CI, always use `--with-deps` on Linux runners.

---

## CI invocation

Minimal GitHub Actions example:

```yaml
- name: Install dependencies
  run: npm ci
- name: Install Playwright browsers
  run: npx playwright install --with-deps chromium
- name: Run tests
  run: npx playwright test --project=chromium-desktop
- name: Upload report
  if: always()
  uses: actions/upload-artifact@v4
  with:
    name: playwright-report
    path: playwright-report/
    retention-days: 14
```

For sharding:

```yaml
strategy:
  matrix:
    shard: [1/4, 2/4, 3/4, 4/4]
steps:
  - run: npx playwright test --shard=${{ matrix.shard }} --reporter=blob
  - uses: actions/upload-artifact@v4
    with:
      name: blob-${{ strategy.job-index }}
      path: blob-report
```

Then a merge job at the end runs `npx playwright merge-reports`.

---

## Environment variables

Playwright respects these out of the box:

| Variable | Effect |
|---|---|
| `CI` | Enables CI-appropriate defaults (retries, workers=1 if configured) |
| `DEBUG=pw:api` | Verbose Playwright API logging |
| `DEBUG=pw:browser` | Browser process logging |
| `PWDEBUG=1` | Opens Inspector (same as `--debug`) |
| `PLAYWRIGHT_HTML_REPORT` | Custom report output path |

Project-specific (convention, not built-in):

```bash
BASE_URL=https://staging.example.com npx playwright test
LOCALE=de npx playwright test
```

Read them in `playwright.config.ts`:

```ts
use: { baseURL: process.env.BASE_URL ?? 'http://localhost:3000' }
```

---

## Quick troubleshooting

| Symptom | Command to try first |
|---|---|
| Test fails locally, passes in CI (or vice versa) | `npx playwright test <file> --ui` — step through |
| Flaky test, passes sometimes | `npx playwright test <file> --repeat-each=20 --retries=0` |
| "Element not found" / timeout | `npx playwright test <file> --debug` and check the locator live |
| Test produces different behavior headed vs headless | `--headed --slow-mo=300` to watch it run |
| Need to update a selector | `npx playwright codegen <url>` with storage state |
| Post-mortem on CI failure | Download `trace.zip` artifact, `npx playwright show-trace <file>` |
| Want to know which tests would run | `npx playwright test --list` |
