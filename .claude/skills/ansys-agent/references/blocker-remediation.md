# ANSYS Blocker Remediation

Use this format:

```text
Blocked at: <command/script/solver step>
Evidence: <short error excerpt>
Category: <license/product/API/solver/mesh/permission/UI-only>
Fix: <smallest legitimate user action>
Retry: <exact command or step>
```

Common blockers:

- Product not installed: ask the user to install the required ANSYS product.
- License checkout failure: ask the user to open ANSYS Licensing Client, connect VPN/license server, or contact license admin.
- PyAnsys package missing: ask before installing packages; pin package names and versions.
- Solver or mesh failure: preserve the log, check units/materials/boundary conditions/mesh quality, then search exact error text.
- UI-only workflow: use documented scripting first; ask permission before desktop automation.

Never suppress warnings or present results as validated without reviewing solver logs.
