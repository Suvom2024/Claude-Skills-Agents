---
name: sf-env-check
description: >
  Audit and diagnose Salesforce project dependencies, metadata consistency, API version alignment,
  package versioning, and org/scratch org configuration issues. Use this skill when the user mentions
  sfdx, sf cli, Salesforce DX, scratch org issues, package version conflicts, API version mismatches,
  metadata deployment failures, "works in sandbox but not in production", org shape problems,
  permission set issues, managed package dependencies, sfdx-project.json configuration, or asks to
  check/audit/verify their Salesforce project setup. Also trigger when the user says "my deployment
  keeps failing", "scratch org creation fails", "metadata conflict", or wants to understand their
  Salesforce dependency tree. Even if not explicitly asked, use this when debugging a Salesforce
  project suggests an environment, API version, or dependency root cause.
---

# Salesforce Environment & Dependency Awareness

A structured skill for auditing, diagnosing, and resolving Salesforce-specific project configuration, metadata, and dependency issues.

## Phase 1: Detect Project Structure

Check for Salesforce project indicators:

```bash
# Core project file
cat sfdx-project.json 2>/dev/null

# CLI version
sf --version 2>/dev/null || sfdx --version 2>/dev/null

# Project structure
ls -la force-app/ 2>/dev/null
ls -la manifest/ 2>/dev/null
ls -la config/ 2>/dev/null
```

Identify project shape:
- **Single-package project**: One `packageDirectories` entry
- **Multi-package project**: Multiple `packageDirectories` with dependencies between them
- **Managed package project**: Has `namespace` defined
- **Unlocked package project**: Package entries without namespace
- **Unpackaged/org-based**: No package definitions, just source

## Phase 2: sfdx-project.json Audit

### 2a. Package Dependency Order

Verify `packageDirectories` are ordered correctly — dependencies must come before dependents:

```bash
# Extract package directories and their dependencies
cat sfdx-project.json | python3 -c "
import json, sys
data = json.load(sys.stdin)
for pkg in data.get('packageDirectories', []):
    name = pkg.get('package', pkg.get('path'))
    deps = [d['package'] for d in pkg.get('dependencies', [])]
    print(f'{name} -> depends on: {deps if deps else \"(none)\"}')"
```

Flag if a package appears as a dependency before it's defined in the array.

### 2b. Package Version Consistency

- Check that `versionNumber` follows the expected format (`MAJOR.MINOR.PATCH.NEXT`)
- Verify `ancestorVersion` or `ancestorId` is valid for unlocked packages
- Cross-reference dependency version numbers with installed package versions in target org
- Flag version conflicts: different packages depending on different versions of the same upstream package

### 2c. Source API Version

Check the `sourceApiVersion` in `sfdx-project.json` and flag if:
- It's more than 2 releases behind current (likely needs bumping)
- It doesn't match the API versions in metadata files (see Phase 3)

## Phase 3: Metadata API Version Drift

Scan all metadata files for API version inconsistencies:

```bash
# Find all -meta.xml files and extract API versions
find force-app -name "*-meta.xml" -exec grep -l "apiVersion" {} \; | head -50

# Aggregate unique API versions in use
grep -rh "<apiVersion>" force-app/ --include="*-meta.xml" | sort | uniq -c | sort -rn
```

Flag:
- **Multiple API versions** in use across metadata (version drift)
- **Outdated API versions** (more than 2 releases behind `sourceApiVersion`)
- **Mismatched API versions** between related components (e.g., an LWC and the Apex class it calls at different API versions)
- **API version in LWC JS config files** vs the corresponding `-meta.xml`

Provide a bulk fix command:
```bash
# Example: update all meta files from 58.0 to 62.0
find force-app -name "*-meta.xml" -exec sed -i 's/<apiVersion>58.0</<apiVersion>62.0</g' {} \;
```

## Phase 4: Org & Scratch Org Configuration

### 4a. Scratch Org Definition

If `config/project-scratch-def.json` (or similar) exists:

```bash
cat config/project-scratch-def.json 2>/dev/null
```

Check:
- **Edition**: Is it appropriate for the features needed?
- **Features list**: Are all required features included? Common misses: `LightningSalesConsole`, `ServiceCloud`, `Communities`, `MultiCurrency`
- **Settings**: Verify org preferences match what the code expects (e.g., `enableLightningExperience`, `enableNetworking` for Experience Cloud)
- **Org shape**: If using `orgName` to reference an org shape, verify it's still valid

### 4b. Permission Sets & Profiles

```bash
# List permission sets in the project
find force-app -path "*/permissionsets/*.permissionset-meta.xml" -exec basename {} \;

# List profiles
find force-app -path "*/profiles/*.profile-meta.xml" -exec basename {} \;

# Check for field-level security on custom fields without corresponding permission set entries
# (common deployment failure cause)
```

Flag:
- Custom fields or objects without corresponding FLS in any permission set
- Permission sets referencing fields/objects that don't exist in the project
- Profile metadata included (often causes deployment conflicts — recommend permission sets instead)

### 4c. Connected Org Status

```bash
# List authenticated orgs
sf org list 2>/dev/null

# Check default org
sf config get target-org 2>/dev/null
sf config get target-dev-hub 2>/dev/null
```

Flag if:
- No default org is set
- No dev hub is configured (needed for scratch orgs and packages)
- Auth tokens may be expired (suggest `sf org login web`)

## Phase 5: Deployment Dependency Analysis

### 5a. Metadata Dependencies

Look for common deployment ordering issues:

- Custom objects referenced by flows, LWC, Apex before they're deployed
- Custom labels used but not included in the deployment
- Custom metadata types and their records
- Referenced record types that may not exist in the target org
- Named credentials or external credentials referenced but not deployable

### 5b. Flow Version & Conflict Analysis

```bash
# List all flows and their types
find force-app -name "*.flow-meta.xml" -exec basename {} \; | sort

# Check for Record-Triggered Flows on the same object across packages
grep -rl "<processType>AutoLaunchedFlow</processType>" force-app/ --include="*.flow-meta.xml" | while read f; do
  obj=$(sed -n 's/.*<object>\(.*\)<\/object>.*/\1/p' "$f" 2>/dev/null)
  trigger=$(sed -n 's/.*<triggerType>\(.*\)<\/triggerType>.*/\1/p' "$f" 2>/dev/null)
  if [ -n "$obj" ]; then
    echo "$obj | $trigger | $f"
  fi
done | sort
```

Flag:
- **Multiple Record-Triggered Flows** on the same object — these can produce unexpected extra records (e.g., auto-generated junction records), causing test failures or duplicate data
- **Flow API version mismatches** — flows at different API versions may behave differently on the same trigger event
- **Inactive flows still in source** — deployed inactive flows clutter the org and can be accidentally activated
- **Flows without fault paths** — record-triggered flows that lack error handling will fail silently in production

### 5c. Apex Dependencies

```bash
# Find Apex class references to other classes
grep -rn "extends\|implements\|new " force-app/ --include="*.cls" | head -30

# Find test classes
find force-app -name "*.cls" -exec grep -l "@isTest\|@IsTest\|testMethod" {} \;

# Check test coverage readiness — do test classes exist for all non-test Apex?
```

Flag:
- Apex classes with no corresponding test class
- Test classes referencing SObjects or fields via hardcoded IDs (will break across orgs)
- Mixed API versions across Apex classes that interact with each other

### 5d. Package Installation Order

For projects with managed package dependencies:

```bash
# Extract dependencies from sfdx-project.json
cat sfdx-project.json | python3 -c "
import json, sys
data = json.load(sys.stdin)
for pkg in data.get('packageDirectories', []):
    for dep in pkg.get('dependencies', []):
        print(f\"Requires: {dep['package']}@{dep.get('versionNumber', 'latest')}\")"
```

Verify:
- All dependency packages are installed in the target org
- Installed versions satisfy the minimum version requirements
- Installation order is correct (dependencies first)

## Phase 6: Report & Remediation

Present findings as a structured report:

### Summary
One-paragraph health assessment of the Salesforce project.

### Critical Issues (fix now)
Issues that will cause deployment or scratch org creation failures.

### Warnings (fix soon)
API version drift, missing test coverage, permission gaps.

### Recommendations (nice to have)
Cleanup, modernization (e.g., migrate from Profiles to Permission Sets), best practices.

For each issue, provide:
1. **What**: Clear description of the problem
2. **Why it matters**: Impact on deployments, scratch orgs, package versions
3. **Fix**: Exact command(s) or metadata changes to resolve it
4. **Verify**: How to confirm the fix worked (e.g., `sf project deploy start --dry-run`)

## Edge Cases

- **ISV / Managed packages**: Check namespace references, `@namespaceAccessible` annotations, and subscriber org compatibility
- **Multi-package monorepos**: Validate cross-package dependency graph, ensure shared libraries are versioned correctly
- **Hybrid projects**: If Node/Python tooling exists alongside Salesforce (e.g., CI scripts, LWC with npm dependencies), suggest also running the `dep-env-check` skill for the non-Salesforce parts
- **CPQ / Industry Cloud**: Flag dependencies on managed packages that require specific licenses
- **Second-generation packages (2GP)**: Validate ancestor lineage, check for breaking changes in package versions
