---
name: verify
description: Run relevant tests, type checks, and linters for files changed in the current session
argument-hint: [files...]
allowed-tools: [Read, Glob, Grep, Bash]
---

# Verify

Identify and run the tests, type checks, and linters relevant to the files changed in this session.

## Arguments

Optional file list to verify (overrides auto-detection): $ARGUMENTS

## Context

- Git root: !`git rev-parse --show-toplevel 2>/dev/null || echo "NOT A GIT REPO"`
- Changed files (staged + unstaged vs HEAD): !`git diff HEAD --name-only 2>/dev/null`
- Untracked files: !`git ls-files --others --exclude-standard 2>/dev/null`

## Instructions

### Step 1: Identify changed files

If the user provided specific files, use those. Otherwise, use the changed and untracked files from the context above. If no files have changed, tell the user and stop.

### Step 2: Detect project stack

Examine the project root for configuration files to determine what tools are available. Check for:

| Signal file | Stack |
|---|---|
| `package.json` | Node.js (check for `jest`, `vitest`, `mocha`, `playwright` in deps/devDeps and scripts) |
| `tsconfig.json` | TypeScript (use `tsc --noEmit` or `npx tsc --noEmit`) |
| `pyproject.toml` | Python (check for `pytest`, `mypy`, `ruff`, `flake8` in dependencies or tool config) |
| `setup.py` or `setup.cfg` | Python (check for test requirements) |
| `Cargo.toml` | Rust (`cargo test`, `cargo clippy`) |
| `go.mod` | Go (`go test`, `go vet`) |
| `Makefile` | Check for `test`, `lint`, `check` targets |
| `Gemfile` | Ruby (check for `rspec`, `minitest`, `rubocop`) |

Read the relevant config files to determine the exact test/lint/typecheck commands. Do not guess — look at the actual config.

### Step 3: Map changed files to test files

For each changed source file, find its corresponding test file(s) using common conventions:

- Python: `foo.py` -> `test_foo.py`, `tests/test_foo.py`, `foo_test.py`, `tests/foo_test.py`
- JavaScript/TypeScript: `foo.ts` -> `foo.test.ts`, `foo.spec.ts`, `__tests__/foo.test.ts`
- Rust: check for `#[cfg(test)]` in the file itself, or `tests/` directory
- Go: `foo.go` -> `foo_test.go` in the same directory
- Ruby: `foo.rb` -> `spec/foo_spec.rb`, `test/test_foo.rb`

Use `Glob` to verify the test files actually exist. If a changed file is itself a test file, include it directly.

### Step 4: Run verification

Run the following in order, stopping early if a step fails:

1. **Type check** (if applicable): e.g., `tsc --noEmit`, `mypy`, `cargo check`, `go vet`
2. **Lint** (if applicable): e.g., `eslint`, `ruff check`, `clippy`
3. **Tests**: Run only the discovered test files, not the full suite. Use the test runner's file-targeting options:
   - `pytest path/to/test_foo.py path/to/test_bar.py`
   - `npx jest path/to/foo.test.ts path/to/bar.test.ts`
   - `npx vitest run path/to/foo.test.ts`
   - `cargo test --lib module_name`
   - `go test ./path/to/package/...`
   - `rspec spec/foo_spec.rb`

### Step 5: Report results

Summarize what was checked and the outcome:

```
Verify results:
  Type check: passed (tsc --noEmit)
  Lint:       passed (ruff check src/foo.py src/bar.py)
  Tests:      1 failed, 3 passed (pytest tests/test_foo.py tests/test_bar.py)

Failed: tests/test_foo.py::test_edge_case - AssertionError: expected 5, got 3
```

If everything passes, say so concisely. If something fails, show the relevant failure output so the user (or Claude) can act on it.

## Rules

- Run only the tests relevant to changed files. Never run the full test suite.
- If you cannot determine the test runner or the project has no tests, say so rather than guessing.
- Do not fix any failures. Just report them.
- If a type check or lint step fails, still attempt to run the tests (they may provide additional signal).
