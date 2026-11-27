---
name: refactor-safely
description: |
  This skill should be used when the user asks to "refactor", "rename", "move",
  "change a function signature", "extract a method", "delete unused code",
  "clean up", or any modification that could break callers or dependents.
  Provides a pre-change safety checklist using srclight's graph tools to assess
  blast radius before touching code.

  <example>
  Context: User wants to rename a method
  user: "Rename processOrder to handleOrder"
  assistant: "Before renaming, let me trace all callers and dependents to ensure nothing breaks."
  <commentary>Renaming requires finding every call site — srclight's call graph catches what grep misses.</commentary>
  </example>

  <example>
  Context: User wants to remove a function
  user: "Delete the old validateInput function, it's not used anymore"
  assistant: "Let me verify it's truly dead code by checking callers and find_dead_code first."
  <commentary>Assumptions about dead code are dangerous — verify with the graph before deleting.</commentary>
  </example>
version: 1.0.0
---

# Safe Refactoring with Srclight

Before modifying any symbol that other code might depend on, follow this checklist
to assess blast radius and prevent breakage.

## Pre-Change Checklist

### 1. Map the Blast Radius

```
get_callers(symbol, project)        → direct call sites
get_dependents(symbol, transitive=True, project)  → full dependency chain
get_implementors(symbol, project)   → if it's an interface
get_type_hierarchy(symbol, project) → if it's a class
```

Record the count of callers and dependents. If the blast radius is large (>10 callers),
discuss the scope with the user before proceeding.

### 2. Check Test Coverage

```
get_tests_for(symbol, project)      → tests that exercise this symbol
```

If no tests exist for this symbol, flag this to the user. Consider writing tests
before the refactor to establish a safety net.

### 3. Understand the History

```
blame_symbol(symbol, project)       → who last changed this and why
changes_to(symbol, project)         → full commit history
```

Recent changes may indicate active development by others. Coordinate if needed.

### 4. Find All References

```
hybrid_search("symbol_name")        → catches string references, comments, docs
find_pattern("symbol_name", project) → regex search for non-code references
```

Some references live in config files, documentation, or string literals that
the call graph won't catch.

### 5. Execute the Change

Apply the modification across all identified call sites.

### 6. Verify

- Run the test suite
- Call `get_callers()` on the new symbol name to confirm all references updated
- Call `find_dead_code(project)` to confirm no orphaned code was left behind

## Common Refactoring Patterns

### Rename
1. Trace callers → 2. Rename symbol → 3. Update all call sites → 4. Update docs/configs → 5. Run tests

### Extract Method
1. Identify code to extract → 2. Check what it calls (`get_callees`) → 3. Extract → 4. Verify callers of original → 5. Run tests

### Delete Unused Code
1. `find_dead_code(project)` → 2. Verify each candidate with `get_callers` → 3. Delete → 4. Run tests

### Change Signature
1. Trace ALL callers → 2. Check dependents transitively → 3. Update signature → 4. Update every call site → 5. Run tests

## When NOT to Use This Workflow

- Simple variable renames within a single function (no external callers)
- Adding new code that nothing depends on yet
- Documentation-only changes
