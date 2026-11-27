---
name: forge-test
description: Generate unit and integration tests for an entity's validator, service, and REST resource following JHipster testing conventions
argument-hint: "[EntityName]"
allowed-tools: [Bash, Read, Write, Edit, Glob, Grep]
---

Generate the test layer for a JHipster entity: unit tests for hand-written logic, integration tests for the REST resource.

## Steps

1. **Verify JHipster project** — check `.yo-rc.json` exists.

2. **Determine entity name**:
   - If `$ARGUMENTS` provided, use it
   - Otherwise ask: "Which entity needs tests?"

3. **Inventory the code under test** — locate with Glob:
   - Validator(s): `src/main/java/**/service/valid*/**/*<EntityName>*.java`
   - Service: `src/main/java/**/service/**/<EntityName>*Service*.java`
   - Resource: `src/main/java/**/web/rest/**/<EntityName>*.java`
   - Existing tests: `src/test/java/**/*<EntityName>*` — never overwrite, only fill gaps

4. **Detect project test conventions** — read one existing `*IT.java` and one `*Test.java` to mirror:
   - The `@IntegrationTest` annotation and Testcontainers setup used by this project
   - Naming (`*Test` vs `*IT`/`*IntTest`), assertion library (AssertJ), mock style (Mockito)

5. **Generate unit tests** (`*Test.java` — fast, no Spring context):
   - **Validator**: one test method per business rule — valid case + each failing rule. If Collect-Then-Fail is used, assert the `MessageList` contains ALL expected errors in one pass, not just the first
   - **Service**: mock repository + mapper with Mockito; test orchestration (validator called before save, DTO returned, exception paths)
   - If entity has subtypes: one test per subtype through the polymorphic path (mapper switch, registry resolution)

6. **Generate integration test** (`<EntityName>ResourceIT.java`):
   - Full CRUD via MockMvc/TestRestTemplate against Testcontainers DB
   - One test asserting the RFC7807 Problem body on validation failure (status 400, `messages` array populated)
   - `@BeforeEach` cleanup mirroring the project's existing ITs

7. **Run the tests**:
   ```bash
   ./mvnw test -Dtest="<EntityName>*Test"
   ./mvnw verify -Dtest="<EntityName>ResourceIT"
   ```
   All generated tests must pass before finishing — fix or report failures, never leave red tests.

8. **Report** — list generated files and per-layer coverage summary (rules tested / total rules found).

## Notes

- Unit tests must NOT start Spring or Testcontainers — plain JUnit + Mockito only
- JHipster generates a baseline `*ResourceIT` at entity creation; if it exists, extend it instead of duplicating
- Test data: use builder/helper methods at the bottom of the test class, mirroring JHipster's `createEntity()` convention
