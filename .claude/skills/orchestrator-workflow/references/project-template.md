# Project Template

When starting a new project, create `PROJECT_STATE.md` in the project root using this structure. Fill in the sections based on the planning conversation with the user.

## Template

```markdown
# Project State: [Project Name]

## Overview
[1-2 sentences: what this project is, who it's for, and its core purpose]
Tech stack: [languages, frameworks, tools]

## Architecture Decisions
[Bullet list of key decisions made during planning, e.g.:]
- [Architecture pattern: monolith, microservices, static site, etc.]
- [State management approach]
- [Database choice and schema strategy]
- [Authentication approach]
- [Deployment target]
- [Styling approach]
- [Any other constraints or conventions]

## Phase Plan

### Phase 0: Foundation (sequential, blocks all others)
- **What**: [project setup, shared infrastructure, config, base components]
- **Dependencies**: None
- **Acceptance criteria**:
  - [specific, checkable items]

### Phase 1: [Feature/Page Name]
- **What**: [what this phase delivers]
- **Dependencies**: [which phases must complete first]
- **Acceptance criteria**:
  - [specific, checkable items]

### Phase 2: [Feature/Page Name]
- **What**: [what this phase delivers]
- **Dependencies**: [which phases must complete first]
- **Acceptance criteria**:
  - [specific, checkable items]

[... more phases as needed ...]

### Phase N: Integration
- **What**: [connecting everything, e2e tests, deployment config]
- **Dependencies**: [all previous phases]
- **Acceptance criteria**:
  - [specific, checkable items]

## Current Status
- [ ] Planning complete
- [ ] Phase 0: Foundation
- [ ] Phase 1: [name]
- [ ] Phase 2: [name]
[... all phases ...]
- [ ] Integration verified

## Change Log
(Orchestrator updates this after each phase completes)
```

## Guidelines for Writing Good Phases

**Phase granularity**: each phase should be a coherent, independently deliverable unit. For a website, one page = one phase. For an API, one resource domain = one phase. For a CLI tool, one command = one phase.

**Acceptance criteria quality**: every criterion should be binary (pass/fail) and verifiable by reading the code. Avoid subjective criteria like "looks good" — instead write "responsive grid switches from 3 columns to 1 column at 768px breakpoint."

**Dependencies**: be explicit. If Phase 3 needs the auth system from Phase 1, say so. This determines what can run in parallel. Phases with only Phase 0 as a dependency can all run in parallel.

**Foundation phase**: should contain everything that multiple feature phases will share. When in doubt, put shared concerns in the foundation. It's easier to build on a solid foundation than to retrofit shared components later.
