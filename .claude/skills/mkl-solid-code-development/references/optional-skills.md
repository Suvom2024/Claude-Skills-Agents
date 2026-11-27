# Select Workflow Capabilities

Start from the selected stage's output. Reuse current artifacts and project-native tools where they cover it. Select a specialist when it supplies needed modeling, verification, or an expressly requested workflow. A lightweight route with no external capabilities can proceed with the project's own tools.

| Output | Specialist to consider |
|---|---|
| Clarified behavior or glossary | `grill-with-docs`, `grilling`, `domain-modeling` |
| Use-case behavior or actor participation | `mkl-use-case-specifier`, `mkl-uml-use-case-diagram` |
| Conceptual model, BCE responsibilities or formal analysis review | `mkl-uml-domain-modeler`, `mkl-uml-robustness-diagram`, `mkl-pdr-review` |
| C4 views | `mkl-uml-c4-architecture` |
| Deep module design, UML design views or dedicated CDR | `codebase-design`, `mkl-uml-design-class-model`, `mkl-uml-sequence-diagram`, `mkl-cdr-review` |
| Separate specification or tracker slices | `to-spec`, `to-tickets` |
| Upstream implementation or test-first workflow | `implement`, `tdd` |
| Dedicated change review or broad architecture investigation | `code-review`, `improve-codebase-architecture` |
| Tracker or domain configuration when consumed | `setup-matt-pocock-skills` |

## Verify the selected route

1. Reuse available skills. Check host availability and the selected definition's invocation contract. Install only when a needed capability is missing and installation is authorized. The [full bundle](../README.md#install-and-verify) is useful for repeated cross-stage work.
2. For filesystem installations, optionally check readable definitions with the [checker runtime](../README.md#prerequisite-checker-runtime):

   ```bash
   .venv/bin/python scripts/check_prerequisites.py --skills-root path/to/skills --skill mkl-uml-c4-architecture
   ```

   Repeat `--skill` for additional selected names. Exit `0` means the requested definitions are readable, `1` means missing or invalid definitions, and `2` means invalid input or a checker runtime error. Omit `--skill` for the default 20-name bundle preflight. Use explicit `--profile core` or `--profile detailed-design` for legacy diagnostics. The full profile covers the named subset of both upstream collections.
3. For plugin installations, inspect the current session catalog and definitions. Presence alone cannot establish activation, provenance, configuration, renderer availability or execution. Read [repository setup](repository-setup.md) when a consumer requires tracker or domain configuration.
4. If a selected capability is unavailable, use an equivalent project-native or [local route](local-review.md) if it supplies the evidence the task needs. Otherwise identify the specific dependent output that is blocked. Keep unrelated work moving.

## Host launch checklist

- Invoke explicit-only skills through the host's supported mechanism, such as the Codex picker or a user `$skill-name` invocation. In the [checked snapshot](compatibility.md), setup, `grill-with-docs`, `to-spec`, `to-tickets`, `implement` and `improve-codebase-architecture` used explicit invocation. Check actual metadata before use.
- Pass the confirmed inputs and intended endpoint. Inspect the actual returned output and report the route that ran. Reading a definition or completing setup is different from executing it.
- Use only actions authorized for the task. Local review, tracker writes, commits, pushes and deployment have distinct scopes. For review independence, use separate contexts when supported and describe separate passes in one context accurately.
