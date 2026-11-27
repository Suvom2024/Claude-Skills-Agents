# Advanced Patterns

Load this file when adding a new Page Object to an existing codebase, setting up custom fixtures from scratch, handling authenticated test sessions, or introducing the `@step` reporting decorator.

## Table of contents

1. [Project structure](#project-structure)
2. [Authenticated sessions via fixtures](#authenticated-sessions-via-fixtures)
3. [@step decorator for reporting](#step-decorator-for-reporting)

---

## Project structure

Recommended layout — grows cleanly from 10 to 1000+ tests:

```
project-root/
├── playwright.config.ts
├── package.json
├── tsconfig.json
├── tests/
│   ├── ui/
│   │   ├── auth.spec.ts
│   │   ├── checkout.spec.ts
│   │   └── ...
│   └── api/
│       ├── orders.api.spec.ts
│       └── users.api.spec.ts
├── src/
│   ├── pages/
│   │   ├── page-holder.ts
│   │   ├── base-page.ts
│   │   ├── login-page.ts
│   │   └── ...
│   ├── components/
│   │   ├── base-component.ts
│   │   ├── header.ts
│   │   └── ...
│   ├── api/
│   │   ├── api-client.ts
│   │   ├── base-client.ts
│   │   └── resources/
│   │       ├── orders-client.ts
│   │       └── users-client.ts
│   ├── fixtures/
│   │   └── index.ts
│   └── utils/
│       ├── locale/           # optional, only if multi-language
│       └── step-decorator.ts
└── .env                      # gitignored
```

Keep `tests/` thin — only scenarios. All logic lives in `src/`.

---

## Authenticated sessions via fixtures

Logging in through the UI on every test is slow and flaky. Do it once per worker and reuse the cookies/localStorage for every test that runs on that worker.

The cleanest way is a **worker-scoped fixture** that logs in once, produces a `storageState`, and a **test-scoped fixture** that hands each test a pre-authenticated browser context.

```ts
// src/fixtures/auth.ts
import { test as base, BrowserContext } from '@playwright/test';

type AuthFixtures = {
  authState: { cookies: any[]; origins: any[] };
  authedContext: BrowserContext;
};

export const test = base.extend<{}, AuthFixtures>({
  // Worker-scoped: runs ONCE per worker, not per test
  authState: [async ({ browser }, use) => {
    const ctx = await browser.newContext();
    const page = await ctx.newPage();

    await page.goto(process.env.BASE_URL + '/login');
    await page.getByLabel('Email').fill(process.env.TEST_USER!);
    await page.getByLabel('Password').fill(process.env.TEST_PASS!);
    await page.getByRole('button', { name: 'Sign in' }).click();
    await page.waitForURL('**/dashboard');

    const state = await ctx.storageState();
    await ctx.close();

    await use(state);
  }, { scope: 'worker' }],

  // Test-scoped: each test gets a fresh context built from the cached state
  authedContext: async ({ browser, authState }, use) => {
    const ctx = await browser.newContext({ storageState: authState });
    await use(ctx);
    await ctx.close();
  },
});
```

Compose it with your main fixtures:

```ts
// src/fixtures/index.ts
import { mergeTests } from '@playwright/test';
import { test as pagesTest } from './pages';      // your per-page fixtures
import { test as authTest } from './auth';

export const test = mergeTests(pagesTest, authTest);
export { expect } from '@playwright/test';
```

Usage — tests that need auth pull in `authedContext` and create their own `page` from it:

```ts
test('admin can delete users', async ({ authedContext }) => {
  const page = await authedContext.newPage();
  await page.goto('/admin/users');
  // already logged in
});
```

**Why a fixture and not `globalSetup`:**

- No files on disk (`auth-state.json`) — state lives in memory, scoped to the worker
- Re-runs on worker restart so stale sessions fix themselves
- Tests that don't need auth don't pay the login cost (fixture only triggers when requested)
- No coordination needed between `globalSetup` and `playwright.config.ts`

### Multiple user roles

Add one worker-scoped fixture per role:

```ts
adminState: [async ({ browser }, use) => { /* login as admin */ }, { scope: 'worker' }],
customerState: [async ({ browser }, use) => { /* login as customer */ }, { scope: 'worker' }],
```

Then tests request whichever role they need.

### Anonymous tests

Tests that shouldn't be authenticated simply don't request `authedContext` — they use the default `page` fixture, which starts with no cookies.

---

## @step decorator for reporting

Wraps every Page Object method as a Playwright test step automatically. Massive readability win in reports and traces — every action in a page object becomes a collapsible group.

```ts
// src/utils/step-decorator.ts
import { test } from '@playwright/test';

export function step(message?: string) {
  return function (_target: any, propertyKey: string, descriptor: PropertyDescriptor) {
    const originalMethod = descriptor.value;
    descriptor.value = async function (...args: any[]) {
      const className = this.constructor.name;
      const stepName = message ?? `${className}.${propertyKey}`;
      return await test.step(stepName, async () => originalMethod.apply(this, args), { box: true });
    };
    return descriptor;
  };
}
```

Enable in `tsconfig.json`:

```json
{
  "compilerOptions": {
    "experimentalDecorators": true,
    "target": "ES2022"
  }
}
```

Usage:

```ts
import { step } from '../utils/step-decorator';

export class CheckoutPage extends BasePage {
  @step('Submit order with credit card')
  async submitOrder() {
    await this.cardInput.fill('4242 4242 4242 4242');
    await this.submitButton.click();
  }

  @step()
  async expectOrderConfirmed() {
    await expect(this.confirmationBanner).toBeVisible();
  }
}
```

Reports now show `CheckoutPage.submitOrder` → [all nested actions] as collapsible blocks.

When to skip `@step`: trivial getters, methods that are only ever called from other `@step`-decorated methods (nesting gets noisy). Use it for public actions that tests call directly.
