# Scoped and Full Delivery Stages

Start with the [selected route](../SKILL.md#choose-the-smallest-sufficient-route) and [handoff contract](workflow-handoffs.md). Use only the stages and outputs that the endpoint and observed risks require. For each selected stage, use inspected existing results, project-native work or a specialist from [stage routing](optional-skills.md). Treat specialist names below as routes to the indicated capability. When the user requests the upstream workflow itself, use its actual invocation and required inputs. Describe a local or manual route by the work performed and its coverage.

## 1. Clarify requirements

When unresolved business meaning warrants a dedicated elicitation session, select `grill-with-docs` if its invocation fits. Identify actors, goals, authoritative sources, scope, constraints, and normal/alternative/exceptional behavior. Probe ambiguous rules through concrete situations and consequences. `domain-modeling` sharpens terminology as it changes; keep implementation decisions outside the glossary. Read [functional and quality elicitation](requirements-quality.md) to check relevant functional and non-functional dimensions. Reuse settled answers and ask only about missing decisions that change behavior, acceptance or architecture. Record unknown targets as open; never invent numeric thresholds.

Separate **confirmed content, proposals, assumptions, conflicts, and open questions**, retaining their sources. Existing code is not automatically the intended behavior. If supplied materials already settle a question, record the source-based answer; do not invent a live interview, decision maker, or approval.

**Input:** Scoped request and supplied materials.

**Output:** Clarification results and sources for stage 2.

**Exit check:** Uncertainty and its affected work are explicit. Resolve routine technical choices through established conventions; ask about decisions that affect business meaning, acceptance, or significant trade-offs.

## 2. Establish the requirements baseline

This coordinating skill consolidates the **requirements baseline**: goals, scope/non-goals, confirmed rules, constraints, failure behavior, sources, quality scenarios with source/status and verification strategy, and remaining questions. It states required behavior before technical design, distinct from the implementation specification in stage 5.

Express bounded goals as observable basic, alternative, and exception flows with preconditions, postconditions, and acceptance criteria. Select `mkl-use-case-specifier` for dedicated use-case work and `mkl-uml-use-case-diagram` when actor participation and system boundaries need a diagram. Keep baseline and use cases consistent, returning discovered business questions to stage 1.

Derive concrete expected outcomes directly from requirements, independently of implementation results or design choices. When independent evaluation is supported, give a separate evaluator the source requirements and keep its assessment criteria separate from the executor's work. Preserve expected values, derivations, source versions, and coverage limits. If only one context is available, disclose that limitation rather than claim independence. Serialization and test-adapter conventions are later technical contracts, not retroactive business rules. Never derive expected results by calling the code under test.

**Input:** Clarified sources and decisions.

**Output:** Baseline, use-case behavior, and acceptance expectations for analysis and later verification; existing materials or named sections can hold them.

**Exit check:** Current implementable behavior has an explicit basis and necessary business decisions are resolved. Unresolved scope stays specifically blocked or excluded with a reason. AI recommendations do not substitute for required business answers.

## 3. Analyze concepts and responsibilities

For a dedicated conceptual model, prefer `mkl-uml-domain-modeler`. Derive concepts, values, relationships, and invariants from the baseline. Use Matt's `domain-modeling` when terms are ambiguous, conflict with glossary/code, or change during work. Maintain one shared vocabulary/model instead of competing interpretations.

Use [robustness guidance](robustness-analysis.md) and select `mkl-uml-robustness-diagram` when a BCE diagram is useful to identify boundary/entity/control responsibilities, authoritative information, and success/failure coverage. Feed missing concepts back into the domain model and missing business policy back to stages 1–2. A discovered responsibility does not authorize inventing a rule.

At the analysis exit, use `mkl-pdr-review` for a dedicated PDR or inspect the same correspondence in the scoped result: compare actual requirements/use-case behavior, concepts, and BCE coverage. Preserve located findings, corrections, coverage and disposition. Default to scoped technical review; formal acceptance needs its applicable evidence and designated decision maker.

**Input:** Current baseline, use cases, expectations, and terminology.

**Output:** Domain/vocabulary, BCE flow coverage, and PDR results for high-level architecture.

**Exit check:** Relevant behavior has an assigned responsibility and information source; use cases, concepts, and responsibilities agree. Necessary analysis findings are corrected or affected design work remains unready.

## 4. Design the high-level architecture

Use the [architecture decision method](high-level-architecture.md#compare-options-that-can-change-the-decision) before selecting views. Select `mkl-uml-c4-architecture` when the scope calls for C4. Consume the baseline, applicable analysis/PDR, quality scenarios, existing platform constraints and current-system evidence. Allocate system/application/data-store boundaries, responsibilities, communication, authoritative data, access boundaries and failure handling before choosing implementation classes.

For a system-level design, normally provide context and container views; add component and deployment views for actual questions. The fourth C4 level is code, usually a scoped UML structure view, not deployment. Bounded modules can use a justified component/module scope and checked host context. Small corrections can reuse current architecture with an inspected delta. Render available previews using an authorized backend and record syntax/profile/render and semantic review separately.

For a consequential decision, compare retaining or extending the baseline with credible alternatives against hard constraints and prioritized quality scenarios. Probe a pivotal uncertainty when the result could change the choice. Hand off the decision, evidence, known costs, remaining uncertainty, reconsideration trigger and detailed-design constraint.

**Input:** Current baseline, applicable analysis/PDR, qualities and platform constraints.

**Output:** Architecture views, quality assessment, data/interface ownership, decisions and detailed-design constraints, with readiness and limits.

**Exit check:** Required views and constraints are current, cross-view boundaries agree, and no necessary architecture decision remains unresolved. A scoped architecture-only request can start from supplied sources without fabricating a PDR; mark unavailable upstream comparisons partial and stop at the requested endpoint. Do not require detailed classes, sequences or code merely to finish this scope. For a selected architecture bundle in a structured record, use `--require-architecture --require-through HANDOFF_ID` with this stage's actual ID.

## 5. Design the implementation and slices

Use the deep-module approach in [SOLID design](solid-design.md) or select `codebase-design` to allocate responsibilities by actual reasons for change, state constraints, collaboration, and dependency ownership. BCE roles do not map one-to-one to files/classes/controllers. Define input/output meaning, units, preconditions, failures, and relevant side effects/order. Add abstractions for real variation, external dependencies, or justified test seams.

Follow [Design Views](design-views.md). Add or reuse structural/interaction views for the questions they answer. When the selected design needs dedicated UML views, use `mkl-uml-sequence-diagram` and `mkl-uml-design-class-model` to refine interactions and operation ownership together. Use an explicitly identified module/component alternative for non-OO code. Assess lifecycle applicability; add a state view when transitions determine legal behavior, otherwise record the source-based reason. Other views answer specific questions.

Trace **requirement/use-case behavior → architecture constraint/component → BCE responsibility → interaction → owned operation/event → relevant state effect → acceptance**. Check principal and relevant alternative/failure paths across actual views. Replies, signals, and internal construction are not mechanically ordinary methods. Apply [SOLID/pattern trade-offs](solid-design.md) to concrete changes, caller needs, and semantic substitution.

Inspect detailed-model, contract, operation-allocation, behavior and test-design consistency at the selected depth. Use `mkl-cdr-review` for a dedicated CDR. Inspect that correspondence semantically; do not invent an architecture CLI option or claim the class/sequence checker validates C4. A class-only or non-OO review uses a named scoped manual route when the full CLI lacks its required targets. Separate scoped technical readiness from formal acceptance. Once necessary design findings are resolved, record an implementation-ready result. Use `to-spec` when a separate implementation specification helps its consumer, and `to-tickets` when multiple slices need explicit completion criteria and dependency edges. For local delivery, reuse an existing task record or the [local route](local-review.md#local-specification-and-ticket-adaptation).

**Input:** Current baseline and acceptance, applicable architecture and quality constraints, and analysis/PDR where the scope depends on it.

**Output:** Ready design decisions and contracts, with applicable views, review and implementation planning.

**Exit check:** Required views exist or were checked as current, relevant contracts agree, and no implementation-changing design question remains unresolved. Specification and slices consume that ready design. When using JSON, apply the [gates for the selected bundles](delivery-record.md#validate-a-record-and-interpret-exit-codes) before coding.

## 6. Code, verify, and refactor

Choose the [local or upstream route](local-review.md#local-implementation-adaptation). Select `implement` or `tdd` when their workflow fits. A bounded local change uses project-native verification and a scoped diff review.

Work one unblocked business slice at a time. Where suitable automation exists for significant new/corrected behavior, observe a meaningful failing behavior check, implement the smallest sufficient change, and run relevant regression checks. Import, dependency and build failures are not behavioral red evidence. Preserve actual commands, outputs, coverage and gaps.

Refactor observed duplicated decisions, scattered responsibilities, inconsistent contracts, or dependency friction. Preserve intended behavior and rerun affected checks. A justified retain-design decision is valid. Synchronize affected structural, interaction, state, contract and traceability results with code.

**Input:** A ready decision or checked design reuse, expected behavior, and a scoped unit of work. Use the specification and slice artifacts where selected.

**Output:** Working code, actual verification/refactoring evidence, and current design for review.

**Exit check:** Implemented slices meet their rules/completion criteria with appropriate checks actually run. Missing or unexecuted checks and implications remain explicit.

## 7. Review the actual change

Use `code-review` when dedicated change review is selected and its committed-history input covers the delivery. Use a scoped local diff for a routine check or the [fixed-snapshot local adapter](local-review.md) when repeatable or independent review needs stable bytes. Both axes receive the same snapshot, requirements/specification, relevant design, standards and verification:

- **Requirements:** faithful scope, rules, success/failure behavior and acceptance.
- **Standards/design:** conventions, terminology, responsibilities, contracts, actual dependency use and justified abstractions.

Use independent contexts when supported; label separate passes honestly otherwise. Confirm task scope and preserve unrelated edits. Give findings a location, evidence, impact and verification approach. Correct necessary issues within scope, rerun affected checks and review the revised diff or snapshot. Missing coverage alone is not a defect; matching types alone is not substitutability.

**Input:** Delivered change, current requirements/design, and verification baseline.

**Output:** Findings, verified corrections, identity of the reviewed change and unfinished issues.

**Exit check:** Necessary corrections are closed or explicitly unfinished. Prior snapshots cannot approve later edits. Review-only work may finish with a report while findings remain unresolved.

## 8. Review the surrounding architecture

For an exploratory architecture scan, select `improve-codebase-architecture` within its invocation contract. For a bounded reassessment, use the [local route](local-review.md#scoped-architecture-adaptation). Inspect reviewed code with relevant modules, callers and real dependencies. Assess cohesion, scattered decisions, duplication, interface depth, abstraction cost and supported change scenarios. Local changes may warrant local reassessment; broader conclusions need broader evidence.

Record a reasoned **retain or adjust** decision, costs and reconsideration triggers. Reuse the [decision method](high-level-architecture.md#compare-options-that-can-change-the-decision) if review exposes a consequential trade-off. Compare the implementation to the stage-4 architecture, quality scenarios, data ownership and dependency decisions. This stage checks the implemented result in context; it does not substitute for the earlier architecture design.

If an architecture recommendation is implemented, return to the affected requirements/analysis/design/coding stage, invalidate impacted results, synchronize views, rerun checks, and repeat change review on the revised snapshot. Close only after this loop or explicitly leave remaining work unready.

**Input:** Reviewed changes, current evidence, related callers/dependencies and remaining issues.

**Output:** Scoped architecture conclusion and current delivery evidence.

**Exit check:** Conclusions match the inspected scope; implemented corrections have current behavior/review evidence.
