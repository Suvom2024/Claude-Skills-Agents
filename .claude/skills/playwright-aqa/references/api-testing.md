# API Testing with Playwright

Load this file when the task involves REST/GraphQL API tests, request builders, auth flows, schema validation, or combining UI with API calls (e.g. using an API to seed data before a UI test).

## Why Playwright for API tests

Playwright ships `APIRequestContext` — a first-class HTTP client that shares:

- The same test runner, reporter, fixtures, and trace viewer as UI tests
- Cookies and storage state with the browser context (critical for hybrid tests)
- Built-in retry, timeout, and proxy config

You get one toolchain for UI + API instead of stitching together Jest/Supertest/Postman.

## Two ways to run API tests

### 1. Standalone API project

For pure backend testing (no browser). Fastest — no browser launch overhead.

```ts
// playwright.config.ts
{
  name: 'api',
  testMatch: /.*\.api\.spec\.ts/,
  use: { baseURL: process.env.API_URL },
}
```

Test file uses the `request` fixture directly:

```ts
import { test, expect } from '@playwright/test';

test('GET /users returns 200 and a list', async ({ request }) => {
  const res = await request.get('/users');
  expect(res.status()).toBe(200);
  const body = await res.json();
  expect(Array.isArray(body)).toBe(true);
});
```

### 2. Hybrid (API + UI in same test)

Use the API to set up state quickly, then verify in the UI:

```ts
test('user sees newly created order in dashboard', async ({ app, api }) => {
  // Arrange via API — fast and deterministic
  const order = await api.orders.create({ items: [{ sku: 'ABC', qty: 1 }] });

  // Act + Assert via UI
  await app.dashboardPage.openedAt('/dashboard');
  await expect(app.dashboardPage.orderRow(order.id)).toBeVisible();
});
```

---

## Request builder pattern

Don't scatter raw `request.post(...)` calls across tests. Wrap endpoints in typed clients.

### Base client

```ts
// api/base-client.ts
import { APIRequestContext, APIResponse } from '@playwright/test';

export abstract class BaseApiClient {
  constructor(protected readonly request: APIRequestContext) {}

  protected async expectOk(res: APIResponse): Promise<APIResponse> {
    if (!res.ok()) {
      const body = await res.text();
      throw new Error(`${res.request().method()} ${res.url()} → ${res.status()}: ${body}`);
    }
    return res;
  }
}
```

### Resource client

```ts
// api/resources/orders-client.ts
import { BaseApiClient } from '../base-client';

export type Order = { id: string; items: OrderItem[]; total: number };
export type OrderItem = { sku: string; qty: number };

export class OrdersClient extends BaseApiClient {
  async create(payload: { items: OrderItem[] }): Promise<Order> {
    const res = await this.request.post('/api/orders', { data: payload });
    await this.expectOk(res);
    return res.json();
  }

  async get(id: string): Promise<Order> {
    const res = await this.request.get(`/api/orders/${id}`);
    await this.expectOk(res);
    return res.json();
  }

  async delete(id: string): Promise<void> {
    const res = await this.request.delete(`/api/orders/${id}`);
    await this.expectOk(res);
  }
}
```

### Aggregator

```ts
// api/api-client.ts
import { APIRequestContext } from '@playwright/test';
import { OrdersClient } from './resources/orders-client';
import { UsersClient } from './resources/users-client';

export class ApiClient {
  readonly orders: OrdersClient;
  readonly users: UsersClient;

  constructor(request: APIRequestContext) {
    this.orders = new OrdersClient(request);
    this.users = new UsersClient(request);
  }
}
```

Wire it into fixtures once (see core `SKILL.md`), use everywhere:

```ts
test('...', async ({ api }) => {
  const user = await api.users.create({ email: '...' });
  const order = await api.orders.create({ items: [...] });
});
```

---

## Authentication

### Token-based (JWT, API keys)

Create an authenticated `APIRequestContext` in a fixture:

```ts
// fixtures/auth.ts
import { test as base, request as apiRequest } from '@playwright/test';
import { ApiClient } from '../api/api-client';

export const test = base.extend<{ authedApi: ApiClient }>({
  authedApi: async ({ playwright }, use) => {
    // Get token (could be env, login call, or vault)
    const loginCtx = await playwright.request.newContext({
      baseURL: process.env.API_URL,
    });
    const res = await loginCtx.post('/auth/login', {
      data: { email: process.env.TEST_USER, password: process.env.TEST_PASS },
    });
    const { token } = await res.json();
    await loginCtx.dispose();

    // Authenticated context
    const ctx = await apiRequest.newContext({
      baseURL: process.env.API_URL,
      extraHTTPHeaders: { Authorization: `Bearer ${token}` },
    });
    await use(new ApiClient(ctx));
    await ctx.dispose();
  },
});
```

### Sharing session between UI and API

If the API uses cookie-based auth that's set by logging in through the UI, use the same worker-scoped auth fixture described in `references/patterns.md` ("Authenticated sessions via fixtures"). The `storageState` produced there contains the cookies — you can feed them into a new `APIRequestContext` so both UI and API start authenticated from the same session.

```ts
// Request context built from the same storage state the UI uses
authedApi: async ({ authState, playwright }, use) => {
  const ctx = await playwright.request.newContext({
    baseURL: process.env.API_URL,
    storageState: authState,
  });
  await use(new ApiClient(ctx));
  await ctx.dispose();
},
```

---

## Schema validation

Don't just check status codes. Validate response shape — it catches backend contract changes early.

### With Zod (recommended — runtime + compile-time types)

```ts
import { z } from 'zod';

const OrderSchema = z.object({
  id: z.string().uuid(),
  total: z.number().nonnegative(),
  items: z.array(z.object({
    sku: z.string(),
    qty: z.number().int().positive(),
  })),
  createdAt: z.string().datetime(),
});

export type Order = z.infer<typeof OrderSchema>;

// In client
async create(payload: {...}): Promise<Order> {
  const res = await this.request.post('/api/orders', { data: payload });
  await this.expectOk(res);
  return OrderSchema.parse(await res.json()); // throws if shape mismatch
}
```

Benefits: one source of truth for the TS type AND the runtime check.

### Assertions in tests

```ts
test('order response shape', async ({ api }) => {
  const order = await api.orders.create({ items: [{ sku: 'ABC', qty: 1 }] });

  // Schema validated inside client — test just asserts business rules
  expect(order.total).toBeGreaterThan(0);
  expect(order.items).toHaveLength(1);
});
```

---

## Common patterns

### Polling for eventual consistency

Some endpoints are async (job queues, search indexing). Use `expect.poll`:

```ts
await expect.poll(
  async () => (await api.orders.get(orderId)).status,
  { timeout: 30_000, intervals: [1_000, 2_000, 5_000] },
).toBe('completed');
```

### Cleanup after tests

Use a fixture with teardown rather than `afterEach` — scoped cleanup that only runs when the fixture was used:

```ts
export const test = base.extend<{ createdOrder: Order }>({
  createdOrder: async ({ api }, use) => {
    const order = await api.orders.create({ items: [{ sku: 'ABC', qty: 1 }] });
    await use(order);
    // Teardown — runs even if test fails
    await api.orders.delete(order.id).catch(() => { /* already deleted */ });
  },
});
```

### Negative testing

Use `request` directly (bypassing the client's `expectOk`) to test error paths:

```ts
test('rejects order with invalid SKU', async ({ request }) => {
  const res = await request.post('/api/orders', {
    data: { items: [{ sku: 'DOES-NOT-EXIST', qty: 1 }] },
  });
  expect(res.status()).toBe(400);
  const body = await res.json();
  expect(body.error).toMatch(/sku.*not found/i);
});
```

### Parameterized tests

```ts
for (const { email, expectedStatus } of [
  { email: 'valid@example.com', expectedStatus: 201 },
  { email: 'no-at-sign', expectedStatus: 400 },
  { email: '', expectedStatus: 400 },
]) {
  test(`POST /users with "${email}" → ${expectedStatus}`, async ({ request }) => {
    const res = await request.post('/api/users', { data: { email } });
    expect(res.status()).toBe(expectedStatus);
  });
}
```

---

## API testing checklist

- Happy path: 2xx status + response shape validated
- Negative paths: 4xx for bad input, 401/403 for auth, 404 for missing
- Idempotency: creating same resource twice returns expected behavior
- Pagination: `limit`, `offset`, `cursor` work as documented
- Rate limiting: 429 returned after N requests (if applicable)
- Concurrency: parallel creates don't produce duplicates
- Schema: every field documented matches runtime response
- Cleanup: no leftover test data after the suite runs
