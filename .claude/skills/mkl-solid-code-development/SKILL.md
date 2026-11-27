---
name: mkl-solid-code-development
license: Apache-2.0
description: >-
  Develop, design, or review business-driven code. Choose a lightweight fix,
  focused design or review, or end-to-end delivery based on the change's risks.
  Use for SOLID module design, architecture trade-offs, and requirements-to-test
  traceability.
---

# MKL · Business-Driven SOLID Code Development

## Choose the smallest sufficient route

Read the request, the project's instructions, authoritative behavior sources, and the relevant code, callers, tests and decisions. Establish the requested endpoint and change baseline. Separate confirmed behavior from observed implementation and open questions.

- **Lightweight.** Use when the expected outcome is settled, the change is bounded and easy to reverse, and inspection finds that existing caller promises, shared invariants, data ownership and operating constraints remain valid. Identify an observable check proportional to the work. A bug fix can restore a confirmed contract. A new behavior can stay light when it fits an established seam and leaves other obligations intact.
- **Scoped.** Run the stages needed to answer a design or review request, or to resolve a material risk affecting implementation. Look for changed public promises or failure semantics, shared state or invariants, security/privacy, persistence or migration, concurrency, deployment, or a quality target that may change the design. Discovering one of these calls for the relevant deeper work. Examine its actual impact before expanding the scope.
- **Full.** Follow the eight stages when the user requests end-to-end governance or several dependent decisions cut across business flows, modules, data or operations and need coordinated handoffs. Reuse verified inputs. A request for design or review stops at that endpoint even if its selected stages need deep analysis.

Choose by the effect on users, callers and operations. If the risk is unclear, inspect the affected path first. Record the route and the evidence for it in the existing task record or response. If new evidence invalidates the route, identify the newly exposed decision, expand the affected work and recheck its consumers. Missing business answers hold only work that depends on them.

## Lightweight execution

1. Establish the expected result from its source. Check the touched path, affected callers and applicable constraints. Capture the observed difference, or record the behavior to preserve for a refactor.
2. For implementation, make the smallest sufficient change and verify through the nearest stable public behavior; use a meaningful regression when warranted. For design or review, inspect the supplied material and deliver the decision or findings at the requested endpoint.
3. Review the scoped change against the confirmed intent and repository conventions. Deliver the result, evidence actually checked, and any material gaps. Note relevant design reuse and the reason a separate analysis or view adds no decision value.

Use project-native tools and one compact record in the project or response. Add a specialist, tracker, diagram, snapshot export or JSON record only when a selected output needs it.

## Scoped and full execution

Read [delivery stages](references/workflow-stages.md) for the applicable work. The stages cover clarification → requirements baseline → analysis → high-level architecture → detailed design → coding → code review → architecture review. Use [handoffs](references/workflow-handoffs.md) when stages pass results to a later consumer.

- **Architectural choice.** Read the [decision method](references/high-level-architecture.md#compare-options-that-can-change-the-decision) when a choice materially changes ownership, caller obligations, quality, or the cost of reversal. Compare the smallest viable option and meaningful alternatives with concrete priorities and evidence. When an unresolved fact can change the choice, seek the cheapest discriminating evidence.
- **Capabilities.** Select only what the chosen output actually consumes. Prefer inspected existing results and established project tools when they meet the same need. Use [stage routing](references/optional-skills.md) for a specialist or full bundle preflight, and [repository setup](references/repository-setup.md) when the selected route consumes tracker or domain configuration. A genuinely required missing capability blocks its consumers. Verify availability and authorized invocation separately from installation.
- **Evidence.** Each active stage produces a current result its next consumer can inspect and use. Separate confirmed rules from proposals, derive expected behavior from requirements, preserve the reasons for design decisions, and distinguish checks actually run from planned checks. Review the delivered scope, and recheck affected results after an upstream change or a correction.

Use [structured records](references/delivery-record.md) when the project or handoff benefits from them. Preserve source versions, unresolved decisions and the next unblocked consumer when resuming. For Skill maintenance, keep reusable workflow mechanisms and neutral fixtures in this package. Keep application requirements, generated code and acceptance evidence in the target project or external evaluation workspace.
