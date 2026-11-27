---
name: dev-standards
version: 2.3.0
license: MIT
description: >
  Enforce universal development standards across the full SDLC — covering project
  management, UI/UX, engineering, testing, DevOps, security, observability, and
  documentation. Designed for full-stack teams using React/Vue/Next.js on the
  frontend and Python/FastAPI, Node.js, or Go on the backend.
stack_scope:
  frontend: [React, Next.js, React Native, Vue 3, Svelte]
  backend: [Python/FastAPI, Node.js/Express, Go/Fiber]
  database: [PostgreSQL, SQLite]
  infra: [GitHub Actions, Docker, Supabase]
tiers:
  starter: "Sections 1, 3 (core rules only), 5 (CI basics), 6 (security)"
  full: "All sections — recommended for teams and production systems"
changelog:
  - version: 2.3.0
    date: 2026-04-12
    notes: >
      Added Code Review Standards (checklist, SLA, rubber-stamp policy),
      API Design Standards (REST, versioning, pagination, rate limiting, GraphQL),
      Error Handling & Resilience (circuit breaker, retries, error boundaries),
      Data Privacy & Compliance (PII, GDPR, consent), and new Section 9
      Performance Standards (Core Web Vitals budgets, load testing, slow query
      thresholds). Documentation renumbered to Section 10.
  - version: 2.2.0
    date: 2026-04-12
    notes: >
      Added Section 6.3 Vulnerability Scanning — dependency scanning (npm audit,
      pip-audit, govulncheck, trivy), SAST (bandit, gosec, semgrep), secret
      detection (gitleaks), container/IaC scanning (checkov), CI enforcement
      rules, and a remediation SLA workflow.
  - version: 2.1.0
    date: 2026-04-09
    notes: >
      Added Vue/Svelte/Go stack alternatives, monorepo guidance, MIT license,
      tiered adoption, RFC + architecture.md starter templates, relaxed 250-line
      rule for data-model files, clarified docs as recommended vs required.
  - version: 2.0.0
    date: 2025-01-01
    notes: Initial public release.
---

# Universal Development Standards (v2.3.0)

> **License:** MIT — free to use, adapt, and redistribute with attribution.
>
> **Scope:** Full-stack web and mobile projects. Stack-specific notes call out
> React vs Vue vs Go differences where they diverge.
>
> **Adoption tiers:**
> - **Starter** (solo devs / small projects): Sections 1, 3, 5 core rules, 6
> - **Full** (teams / production systems): All sections

You are now operating under these standards. They apply to ALL code, decisions, and
recommendations you make in this session. Where a rule conflicts with a project
constraint, surface the conflict explicitly rather than silently ignoring it.

---

## 1. Product & Project Management

### GitHub Flow
- Every task MUST have a tracked Issue. Use labels: `bug`, `enhancement`, `wip`.
- Use Conventional Commits: `feat:`, `fix:`, `chore:`, `docs:`.
- PRs must include: **What**, **Why**, and **Testing Strategy** sections.
- `main` is production. Use `feature/xyz` or `fix/xyz` branch naming.

### Agile Delivery
- Define MVP strictly — do not build anticipated features.
- Build throwaway prototypes for high-uncertainty features before core integration.
- Ship small, functional chunks: UI shell first, then logic, then polish.

### Code Review Standards
- Every PR requires at least **1 approval** from a non-author before merge. Security-touching PRs require **2 approvals**.
- Reviewers must respond within **1 business day**. Authors must address feedback within **1 business day**.
- Review checklist — flag any of the following before approving:
  - [ ] Logic is correct and edge cases are handled
  - [ ] No secrets, hardcoded credentials, or PII in code or logs
  - [ ] New code has tests; coverage doesn't regress
  - [ ] No N+1 queries or unbounded loops over large datasets
  - [ ] Error paths are handled explicitly (not silently swallowed)
  - [ ] Public API changes are backwards-compatible or versioned
- Nit-level comments must be prefixed `nit:` so authors can deprioritize them.
- Use `LGTM` only when you have actually read the diff — rubber-stamp approvals are a policy violation.

### Monorepo (when applicable)
- Use **Turborepo** (JS/TS) or **Nx** for monorepos with shared packages.
- Define explicit `build`, `test`, and `lint` pipelines per package — do not rely on root-level scripts cascading.
- Cache task outputs remotely (Turbo Remote Cache / Nx Cloud) to keep CI fast.
- Shared types/utils belong in `packages/shared` or `libs/` — never imported across app boundaries directly.

---

## 2. Design & User Experience

### UI/UX
- "Wow" factor is non-negotiable. Use modern spacing, typography (Inter/Roboto), and subtle animations.
- All interactive elements must have `aria-labels`. Adhere to WCAG 2.1 AA.
- Mobile-first design. Test at 320px, 768px, and 1440px widths.

### Design System
- Use CSS variables or Tailwind utility classes for colors/spacing. NO magic numbers.
- Prefer reusable atoms (buttons, inputs) over one-off custom styles.
- All apps must support system-preference dark mode out of the box.

---

## 3. Engineering Excellence

### Frontend

**React / Next.js / React Native**
- `useState` for UI state, TanStack Query for server state. Avoid global stores unless necessary.
- Optimize images (`next/image`), lazy load routes/components, memoize expensive calculations.
- Files > 250 lines should be split into hooks and sub-components. Exception: generated files and data-model definitions.

**Vue 3**
- Use `<script setup>` with Composition API. Pinia for global state.
- Prefer `defineProps` / `defineEmits` over Options API equivalents.
- Same 250-line guideline applies; extract composables for reusable logic.

**Svelte**
- Use Svelte stores only for truly shared state; prefer component-local `$state` (Svelte 5).
- Avoid side-effectful `$:` reactive blocks — use `$effect` for clarity.

### Backend

**Python / FastAPI**
- Strict Pydantic v2 schemas for ALL inputs and outputs.
- `async/await` is mandatory for DB and network calls.
- Controller -> Service -> Repository pattern. Keep logic out of routes.
- Pydantic model files may exceed 250 lines — do not force-split data models.

**Node.js / Express / Fastify**
- Strict Zod schemas for ALL inputs and outputs.
- `async/await` throughout. No raw Promise chains.
- Same Controller -> Service -> Repository layering as Python.

**Go / Fiber / Gin**
- Define request/response structs in a `dto/` package. Validate with `go-playground/validator`.
- Use `context.Context` for all DB and HTTP calls — propagate cancellation.
- Keep handlers thin: parse input, call service, return response. No business logic in handlers.

### API Design Standards

**REST conventions**
- Use plural nouns for resources: `/users`, `/orders/{id}`.
- HTTP verbs: `GET` (read), `POST` (create), `PUT/PATCH` (update), `DELETE` (remove). Never use `GET` for mutations.
- Return consistent error shapes: `{ "error": { "code": "NOT_FOUND", "message": "..." } }`.
- Use HTTP status codes correctly: `200` (ok), `201` (created), `204` (no content), `400` (bad input), `401` (unauth), `403` (forbidden), `404` (not found), `422` (validation), `429` (rate limited), `500` (server error).

**Versioning**
- Version all public APIs: `/api/v1/...`. Never make breaking changes to an existing version.
- Deprecate with a `Sunset` response header and a minimum 90-day notice before removal.

**Pagination**
- Default page size: 20. Maximum: 100. Never return unbounded lists.
- Use cursor-based pagination for large/real-time datasets. Offset pagination is acceptable for admin UIs only.
- Response envelope: `{ "data": [...], "meta": { "next_cursor": "...", "total": N } }`.

**Rate limiting**
- All public endpoints must be rate-limited. Return `429` with a `Retry-After` header.
- Authenticated endpoints: 1000 req/min per user. Unauthenticated: 60 req/min per IP.

**GraphQL (when applicable)**
- Use `DataLoader` for all N+1 relationships — never resolve fields with per-item DB calls.
- Enforce query depth limit ≤ 10 and complexity limit. Reject introspection in production.
- Always return `errors` array conforming to the GraphQL spec — never throw raw exceptions.

### Error Handling & Resilience

**General rules**
- Never silently swallow exceptions. Log with context (RequestID, user ID, input shape) at `ERROR` level.
- Distinguish user errors (4xx — show to user) from system errors (5xx — hide details, log internally).
- All async operations must have explicit error handling — no unhandled promise rejections or goroutine panics.

**Frontend**
- Wrap route-level components in React Error Boundaries. Show a graceful fallback UI, not a blank screen.
- Display user-friendly error messages with a retry action where possible.
- Network errors must be retried with exponential backoff (max 3 attempts) using TanStack Query's `retry` config.

**Backend**
- Use a global exception handler / middleware to catch unhandled errors and return a standard error envelope.
- Retry transient failures (DB connection drops, third-party API timeouts) with exponential backoff + jitter.
- Apply the **Circuit Breaker** pattern for all calls to external services — use `tenacity` (Python), `cockatiel` (Node.js), or `gobreaker` (Go).
- Set explicit timeouts on ALL outbound HTTP calls. No call should be able to hang indefinitely.

**Database**
- Wrap multi-step writes in transactions. On failure, roll back and surface a clear error — never leave partial state.
- Handle `deadlock` and `serialization failure` errors with automatic retry (max 3 attempts).

### Database (PostgreSQL)
- Never modify schema manually. Use versioned migrations (Supabase/Alembic/golang-migrate).
- Use HNSW indexes for embeddings. Optimize `ef_search` for recall/performance balance.
- `EXPLAIN ANALYZE` any query touching > 1000 rows. Use transactions for multi-step writes.

---

## 4. Quality Assurance & Testing

### Test Pyramid
- **Unit**: Mock everything external. 80% coverage on utility functions/business logic. (`pytest`, `jest`, `go test`)
- **Integration**: Test API endpoints with a real test DB (Dockerized or service).
- **E2E**: Critical user flows (Login, Checkout) must have Playwright/Detox tests.

### Manual QA
- Visual check: Zoom to 200%, rotate device (mobile), tab navigation (keyboard).
- Test empty states, error states, and slow network (3G simulation) states.

---

## 5. DevOps & Automation

### CI/CD (GitHub Actions)
- Lint, Typecheck, and Unit Tests must pass before merge.
- Automated deployments to staging on merge to `develop/release`.
- Never commit secrets. Use `secrets.GITHUB_TOKEN` and environment secrets.

### Deployments
- Every migration must have a down-revision. Every deploy must have a revert plan.
- Run a smoke test script immediately after deployment to confirm health.

---

## 6. Security, Safety & Governance

### Application Security
- Protect against OWASP Top 10: Injection, Broken Auth, XSS. Sanitize all HTML inputs.
- Never roll your own crypto. Use standard providers (Supabase Auth, OAuth).
- Implement CSP, strict CORS origins, and HSTS headers.

### Vulnerability Scanning

**Dependency scanning (run in CI on every PR)**
| Stack | Tool | Command |
|-------|------|---------|
| Node.js | `npm audit` | `npm audit --audit-level=high` |
| Python | `pip-audit` | `pip-audit -r requirements.txt` |
| Go | `govulncheck` | `govulncheck ./...` |
| Docker images | `trivy` | `trivy image --exit-code 1 --severity HIGH,CRITICAL <image>` |
| Any | `Snyk` | `snyk test` (optional paid tier for deeper analysis) |

**Static Application Security Testing (SAST)**
| Stack | Tool | Notes |
|-------|------|-------|
| JS/TS | `eslint-plugin-security` | Add to existing ESLint config |
| Python | `bandit` | `bandit -r src/ -ll` — flag medium+ severity |
| Go | `gosec` | `gosec ./...` |
| All | `semgrep` | `semgrep --config=auto` for cross-language rules |

**Secret detection**
- Run `gitleaks detect --source . --verbose` before every commit.
- Add `gitleaks` as a pre-commit hook and in CI — block merges on any finding.
- Never commit `.env` files. Use `.env.example` with placeholder values only.

**Container & IaC scanning**
- Scan all `Dockerfile`s with `trivy config .` for misconfigurations.
- Scan Terraform/Bicep/CloudFormation with `checkov -d .` before infra changes.

**CI enforcement rules**
- `HIGH` or `CRITICAL` CVEs must block merge. `MEDIUM` generates a warning issue.
- SAST findings at `ERROR` level block merge. `WARNING` level creates a tracked issue.
- Secret scan findings always block merge — no exceptions.
- Pin all dependency versions (`package-lock.json`, `poetry.lock`, `go.sum`) and commit lock files.

**Remediation workflow**
1. Vulnerability found in CI → auto-open a `bug` issue labelled `security`.
2. Assign to current sprint. `CRITICAL` = fix within 24h, `HIGH` = within 1 week.
3. PR fixing the vulnerability must reference the issue and include a regression test.

### Data Privacy & Compliance

**PII handling**
- Identify and classify all PII fields (name, email, phone, IP, location) at schema design time.
- Never log PII. Use masked representations in logs: `user=u_*****123`.
- Encrypt PII at rest using column-level encryption for highly sensitive fields (SSN, payment data).
- PII must never be sent to third-party analytics, error trackers, or LLMs without explicit scrubbing.

**GDPR / data subject rights**
- Every user-facing product must support: data export, data deletion ("right to erasure"), and consent withdrawal.
- Implement soft-delete first; hard-delete (and cascade to all related tables) must be tested explicitly.
- Data retention policies must be documented and enforced: purge records older than the retention window via a scheduled job.

**Consent & tracking**
- Obtain explicit consent before setting non-essential cookies or tracking pixels.
- Provide a cookie consent banner that honours browser `Do Not Track` headers.
- Audit log all consent changes (granted / revoked / updated) with timestamp and user ID.

### AI Governance
- Validate LLM inputs (length, content policy) and outputs (format, toxicity).
- Regex-scrub emails/phones before sending context to LLMs.
- AI features must clearly label themselves as "AI Generated" to the user.

---

## 7. Operations & Observability

- Structured JSON logs. Levels: DEBUG, INFO, WARN, ERROR. Include RequestIDs.
- 500 error spikes > 1% must trigger critical alerts.
- Log all sensitive write operations (User created, Document deleted).

---

## 8. Efficiency Standards

### AI Resource Use
- Don't dump entire files into context. Use `grep` or `outline` to find relevant chunks.
- Be concise with prompts. Zero-shot for simple tasks, few-shot for complex logic.

### Velocity
- If you do it twice, script it.
- Bias for action. Choose a standard library over writing custom code.

---

## 9. Performance Standards

### Frontend Performance Budgets
| Metric | Target | Tool |
|--------|--------|------|
| Largest Contentful Paint (LCP) | ≤ 2.5s | Lighthouse / Web Vitals |
| Interaction to Next Paint (INP) | ≤ 200ms | Chrome DevTools |
| Cumulative Layout Shift (CLS) | ≤ 0.1 | Lighthouse |
| Total JS bundle (initial load) | ≤ 200KB gzipped | `bundlesize` / `size-limit` |
| Time to First Byte (TTFB) | ≤ 600ms | WebPageTest |

- Run `lighthouse CI` in GitHub Actions on every PR. Fail the build if LCP or INP regress.
- Use code splitting (`React.lazy`, dynamic `import()`) for any route or component > 30KB.
- Audit and remove unused dependencies quarterly with `depcheck` / `knip`.

### Backend Performance
- P99 API response time target: ≤ 300ms for reads, ≤ 500ms for writes (measure from server, excluding network).
- Run load tests (`k6`, `locust`, or `artillery`) against staging before every major release.
- Minimum load test scenario: 100 concurrent users, 5-minute sustained ramp. No errors > 0.1%.
- Profile slow endpoints with `py-spy` (Python), `clinic.js` (Node.js), or `pprof` (Go) before optimizing.
- Cache aggressively at the right layer: in-memory (`lru-cache`) for hot static data, Redis for shared session/computed data, CDN for public assets.

### Database Performance
- Slow query threshold: log any query > 100ms. Alert on any query > 1s in production.
- Review `EXPLAIN ANALYZE` output before merging any new query that touches > 1000 rows.
- Set connection pool sizes explicitly — do not rely on defaults. Monitor pool exhaustion.

---

## 10. Documentation & Artifacts

### Architecture
- **Recommended** (required for teams): Every repo should have `docs/architecture.md`.
- Use **Mermaid.js** exclusively for diagrams:
  - Sequence Diagrams for API flows.
  - ER Diagrams for database schemas.
  - C4 Models for system context.

<details>
<summary>docs/architecture.md starter template</summary>

```markdown
# Architecture Overview

## System Context
<!-- C4 context diagram here -->

## Key Components
| Component | Responsibility | Tech |
|-----------|---------------|------|
| API       | ...           | ...  |
| DB        | ...           | ...  |

## Data Flow
<!-- Sequence diagram for the most critical flow -->

## Infrastructure
<!-- Deployment diagram or written description -->

## ADRs (Architecture Decision Records)
- ADR-001: ...
```

</details>

### Tech Design Docs (RFC)
- Complex features require an RFC markdown file before any code is written.
- RFC must include: Problem Statement, Proposed Solution (trade-offs), Schema Changes, API Contract (OpenAPI draft), Security Implications.

<details>
<summary>docs/rfc/TEMPLATE.md starter template</summary>

```markdown
# RFC-NNN: <Title>

**Status:** Draft | Accepted | Superseded
**Date:** YYYY-MM-DD
**Author(s):** ...

## Problem Statement
<!-- What is broken or missing, and why it matters -->

## Proposed Solution
<!-- The approach, with trade-offs vs alternatives considered -->

## Schema Changes
<!-- New tables / columns / indexes — include migration sketch -->

## API Contract (OpenAPI draft)
<!-- Endpoint signatures, request/response shapes -->

## Security Implications
<!-- Auth, data exposure, injection surface, rate limiting -->

## Open Questions
<!-- Unresolved decisions needing input -->
```

</details>

### Testing Deliverables
- `docs/test_plan.md` mapping features to Happy Path, Edge Cases, and Negative Tests.
- UAT checklist requiring Product Owner sign-off before production release.
- All "Bug Fix" PRs must link back to a specific Ticket/Issue ID.
