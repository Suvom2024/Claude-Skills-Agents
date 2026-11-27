---
name: playwright-aqa
description: Write Playwright + TypeScript automated tests (UI E2E and API) following industry best practices. Use this skill whenever the user wants to create, refactor, or review Playwright tests, build Page Object Models, write API tests with `APIRequestContext`, set up custom fixtures, configure `playwright.config.ts`, debug failing tests, use Playwright CLI commands (codegen, trace viewer, UI mode), or asks anything related to QA automation with Playwright — even if they don't explicitly say "Playwright" (e.g. "write an E2E test for login", "how do I test this API endpoint", "my test is flaky"). Covers Page Object Model architecture, per-page fixtures, locator strategies, waiting strategies, API request builders, and CLI workflows.
---

# Playwright AQA Skill

Guidance for writing production-grade automated tests with Playwright + TypeScript. Covers UI (E2E) and API testing, following battle-tested patterns.

## When to load what

This skill has a small core (this file) plus reference files loaded on demand:

- **`references/api-testing.md`** — load when the task involves API tests, request builders, schema validation, auth tokens, or combining UI + API in the same test.
- **`references/cli-commands.md`** — load when the user asks about debugging, `codegen`, trace viewer, UI mode, running a subset of tests, or CI invocation.
- **`references/patterns.md`** — load when adding a new Page/Component, setting up fixtures from scratch, handling auth state, or refactoring existing test architecture.

For quick questions ("how do I click a button?", "what's the right wait?") the core file is enough.

---

## Core principles

These apply to every Playwright task. Internalize them before writing code.

### 1. Never use raw locators in tests

Tests describe **business scenarios**, not DOM structure. All selectors live in Page Objects / Components.

```ts
// ❌ Bad — locator leaks into the test
await page.locator('[data-testid="submit-btn"]').click();

// ✅ Good — test reads as a user flow
await checkoutPage.submitOrder();
```

### 2. Prefer auto-waiting over explicit waits

Playwright's built-in actions already wait for actionability. `waitForTimeout` is almost always a bug. When you need retry logic for a custom condition, use `expect.poll` or `expect(...).toPass()`.

```ts
// ❌ Bad
await page.waitForTimeout(5000);

// ✅ Good — retries until the assertion passes or timeout
await expect(async () => {
  const items = await cartPage.getItems();
  expect(items.length).toBeGreaterThan(0);
}).toPass({ timeout: 10_000 });
```

### 3. Locator priority

Use the most stable, semantic selector available:

1. `page.getByRole(...)` — semantic, accessibility-friendly, survives redesigns
2. `page.getByTestId(...)` — explicit contract with developers
3. `page.getByLabel` / `getByPlaceholder` / `getByText` — user-visible anchors
4. CSS selectors scoped to a parent (for styled components without test ids)
5. XPath — last resort, only when nothing else works

Chain locators to scope searches rather than writing long selectors:

```ts
readonly productTile = this.page.locator('[data-testid="product-tile"]');
readonly productTitle = this.productTile.locator('h3');
readonly productPrice = this.productTile.locator('[data-testid="price"]');
```

### 4. Async/await everywhere

Never use `.then()` chains. Every Playwright call returns a Promise — `await` it or pass it to an assertion.

### 5. Each test is independent

No test depends on another test's state. Use fixtures for setup and teardown. If you need seed data, create it in a fixture — never rely on test order.

---

## Page Object Model

Two-layer structure: **Pages** (one per screen) and **Components** (reusable UI blocks — header, modal, card). Each Page is exposed through its own fixture, so tests only pull in what they actually use.

```
src/
├── pages/
│   ├── page-holder.ts      # abstract base — holds the Page instance
│   ├── base-page.ts        # abstract — expectLoaded() contract
│   ├── login-page.ts
│   ├── dashboard-page.ts
│   └── checkout-page.ts
├── components/
│   ├── base-component.ts   # abstract — container locator contract
│   ├── header.ts
│   └── product-card.ts
└── fixtures/
    └── index.ts            # one fixture per page
```

### PageHolder — shared base

Every Page and Component extends a class that holds the Playwright `Page` instance:

```ts
// src/pages/page-holder.ts
import { Page } from '@playwright/test';

export abstract class PageHolder {
  constructor(readonly page: Page) {}
}
```

### BasePage — abstract contract for pages

```ts
// src/pages/base-page.ts
import { PageHolder } from './page-holder';

export abstract class BasePage extends PageHolder {
  abstract expectLoaded(): Promise<void>;

  async openedAt(path: string) {
    await this.page.goto(path);
    await this.expectLoaded();
  }
}
```

Every concrete page **must** implement `expectLoaded()` — a single source of truth for "this page is ready". Use it in `openedAt()` and in fixtures.

### BaseComponent — abstract contract for components

```ts
// src/components/base-component.ts
import { Locator } from '@playwright/test';
import { PageHolder } from '../pages/page-holder';

export abstract class BaseComponent extends PageHolder {
  abstract get container(): Locator;

  async waitVisible() {
    await this.container.waitFor({ state: 'visible' });
  }
}
```

### Concrete page example

```ts
// src/pages/login-page.ts
import { expect } from '@playwright/test';
import { BasePage } from './base-page';

export class LoginPage extends BasePage {
  readonly emailInput = this.page.getByLabel('Email');
  readonly passwordInput = this.page.getByLabel('Password');
  readonly submitButton = this.page.getByRole('button', { name: 'Sign in' });
  readonly errorMessage = this.page.getByRole('alert');

  async expectLoaded() {
    await expect(this.submitButton).toBeVisible();
  }

  async loginAs(email: string, password: string) {
    await this.emailInput.fill(email);
    await this.passwordInput.fill(password);
    await this.submitButton.click();
  }
}
```

---

## Per-page fixtures

Instead of a central `App` class that imports every page, expose each page as its own fixture. Tests pull in only what they need — this keeps `--only-changed` working correctly and makes dependencies explicit.

```ts
// src/fixtures/index.ts
import { test as base } from '@playwright/test';
import { LoginPage } from '../pages/login-page';
import { DashboardPage } from '../pages/dashboard-page';
import { CheckoutPage } from '../pages/checkout-page';
import { ApiClient } from '../api/api-client';

type Fixtures = {
  loginPage: LoginPage;
  dashboardPage: DashboardPage;
  checkoutPage: CheckoutPage;
  api: ApiClient;
};

export const test = base.extend<Fixtures>({
  page: async ({ page }, use) => {
    // Global guardrail — fail the test on backend 5xx errors surfacing in console
    page.on('console', (msg) => {
      if (msg.type() === 'error' && /5\d\d/.test(msg.text())) {
        throw new Error(`Console 5xx: ${msg.text()}`);
      }
    });
    await use(page);
  },

  loginPage: async ({ page }, use) => {
    await use(new LoginPage(page));
  },

  dashboardPage: async ({ page }, use) => {
    await use(new DashboardPage(page));
  },

  checkoutPage: async ({ page }, use) => {
    await use(new CheckoutPage(page));
  },

  api: async ({ request }, use) => {
    await use(new ApiClient(request));
  },
});

export { expect } from '@playwright/test';
```

Then in tests:

```ts
import { test, expect } from '../src/fixtures';

test('user can sign in', async ({ loginPage, dashboardPage }) => {
  await loginPage.openedAt('/login');
  await loginPage.loginAs('user@example.com', 'secret');
  await expect(dashboardPage.welcomeBanner).toBeVisible();
});
```

**Why per-page fixtures (not a central `App` class):**

- Test imports declare real dependencies — `--only-changed` actually detects which tests are affected by a page change
- Fixtures are lazy: a page fixture only runs if the test uses it, so no wasted setup
- Easier to add per-page setup (e.g. cookie acceptance for `loginPage` only) without bloating a central class

---

## Writing tests

### Structure: Arrange — Act — Assert with `test.step`

Group logical phases for readable reports and traces. Each step becomes a collapsible section in the HTML report and trace viewer.

```ts
test('checkout flow with single item', async ({ productPage, cartPage, checkoutPage }) => {
  await test.step('Add product to cart', async () => {
    await productPage.openedAt('/products/42');
    await productPage.addToCart();
  });

  await test.step('Proceed to checkout', async () => {
    await cartPage.goToCheckout();
  });

  await test.step('Verify order summary', async () => {
    await expect(checkoutPage.totalAmount).toHaveText('$49.99');
  });
});
```

### Tags for selective execution

```ts
test('critical login path', { tag: ['@smoke', '@auth'] }, async ({ loginPage }) => {
  // ...
});
```

Run a subset: `npx playwright test --grep @smoke`

### Naming

- **Actions** use verbs: `submitOrder()`, `fillRegistrationForm()`, `selectColor(value)`
- **Getters** use nouns: `getCartTotal()`, `getAllProductNames()`
- **Assertions** (when inside Page Objects) use `expect` prefix: `expectLoaded()`, `expectErrorShown()`

### Inheritance for shared locators

Base classes hold **common** locators. Child classes **only** add what's new. Duplicating parent locators is a code smell.

```ts
// ✅ Good
export class Filters extends BaseComponent {
  readonly selectedChip = this.page.locator('[data-testid="chip-selected"]');
  readonly brandFilter = this.page.getByTestId('brand-filter');
}

export class ExtendedFilters extends Filters {
  // only what's unique — inherits the rest
  readonly ratingFilter = this.page.getByTestId('rating-filter');
}

// ❌ Bad — redefining inherited locators
export class ExtendedFilters extends Filters {
  readonly selectedChip = this.page.locator('[data-testid="chip-selected"]'); // duplicate!
}
```

---

## Config essentials

`playwright.config.ts` highlights that pay off:

```ts
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  timeout: 60_000,
  expect: { timeout: 10_000 },
  retries: process.env.CI ? 1 : 0,
  workers: process.env.CI ? 2 : 4,
  reporter: process.env.CI
    ? [['list'], ['html', { open: 'never' }], ['blob']]
    : [['list'], ['html']],
  use: {
    baseURL: process.env.BASE_URL ?? 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    { name: 'chromium-desktop', use: { ...devices['Desktop Chrome'] } },
    { name: 'webkit-desktop', use: { ...devices['Desktop Safari'] } },
    { name: 'chromium-mobile', use: { ...devices['Pixel 7'] } },
    { name: 'api', testMatch: /.*\.api\.spec\.ts/, use: { baseURL: process.env.API_URL } },
  ],
});
```

Key choices explained:

- **`trace: 'on-first-retry'`** — traces are expensive; capture them only when a test actually fails and retries.
- **Separate `api` project** — API tests don't need a browser; run them as a different project with faster config. See `references/api-testing.md`.
- **Env vars read directly** — `process.env.BASE_URL ?? 'http://localhost:3000'` is usually enough. Don't build a config module until you actually have multiple environments with divergent settings.

---

## Locator strategies with i18n (optional)

If the app ships in multiple languages, hardcoding English text breaks tests on other locales. Store translations in local JSON files (one per language) and read the right one based on `process.env.LOCALE`.

### File layout

```
src/utils/locale/
├── index.ts
├── en.json
├── de.json
└── fr.json
```

Example `en.json`:

```json
{
  "common": { "buy": "Buy", "cart": "Cart" },
  "filters": { "minRating": "At least {{value}} stars" }
}
```

Example `de.json`:

```json
{
  "common": { "buy": "Kaufen", "cart": "Warenkorb" },
  "filters": { "minRating": "Mindestens {{value}} Sterne" }
}
```

### Lookup helper

```ts
// src/utils/locale/index.ts
import en from './en.json';
import de from './de.json';
import fr from './fr.json';

const translations: Record<string, any> = { en, de, fr };

function resolve(obj: any, key: string): string {
  return key.split('.').reduce((acc, part) => acc?.[part], obj) ?? key;
}

export function t(key: string, values?: Record<string, string | number>): string {
  const locale = process.env.LOCALE ?? 'en';
  let text = resolve(translations[locale] ?? translations.en, key);
  if (values) {
    for (const [k, v] of Object.entries(values)) {
      text = text.replaceAll(`{{${k}}}`, String(v));
    }
  }
  return text;
}
```

### Usage

```ts
import { t } from '../src/utils/locale';

await page.getByRole('button', { name: t('common.buy') }).click();
await expect(page.getByText(t('filters.minRating', { value: 4 }))).toBeVisible();
```

Run across locales: `LOCALE=de npx playwright test`

Only adopt this if you actually ship to multiple locales. Don't over-engineer single-locale apps.

---

## Quick decision guide

| Situation | Use |
|---|---|
| New screen with multiple interactions | Create a Page class extending `BasePage`, expose via fixture |
| Reusable UI block (header, modal, card) | Create a Component extending `BaseComponent` |
| Setup repeated in many tests | Fixture, not `beforeEach` |
| Need to wait for a custom condition | `expect.poll` or `expect(...).toPass()` — never `waitForTimeout` |
| Testing a REST endpoint | Load `references/api-testing.md` |
| Test is flaky / need to debug | Load `references/cli-commands.md` (UI mode + trace viewer) |
| Element selector | `getByRole` > `getByTestId` > text > CSS > XPath |
| Test needs auth | Storage state fixture — see `references/patterns.md` |

---

## Style checklist (apply on every write)

- Single quotes, semicolons, 2-space indent
- `async/await` — never `.then()`
- No `console.log` in committed code
- No `page.waitForTimeout`
- No raw locators in test files
- Every Page Object method is `async` and returns `Promise<void>` (or a meaningful value)
- Every concrete Page implements `expectLoaded()`
- Tags on every test for filtering (`@smoke`, `@regression`, etc.)
- Test names describe behavior, not implementation: `'user can reset password'`, not `'click reset button'`
