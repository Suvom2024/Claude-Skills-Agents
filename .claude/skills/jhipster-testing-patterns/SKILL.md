---
name: JHipster Testing Patterns
description: Activates when writing or reviewing tests in a JHipster 8.x project — unit tests, integration tests, Testcontainers setup, validator testing, or when the user mentions test coverage, JUnit, Mockito, or MockMvc in a Spring Boot/JHipster context.
---

# JHipster Testing Patterns

## Test Taxonomy

| Kind | Naming | Speed | Spring context | Database |
|---|---|---|---|---|
| Unit test | `*Test.java` | ms | ❌ none | ❌ none |
| Integration test | `*IT.java` / `*IntTest.java` | seconds | ✅ full | ✅ Testcontainers |

Maven wiring: surefire runs `*Test`, failsafe runs `*IT` (via `./mvnw verify`). A misnamed test silently runs in the wrong phase — check the suffix first.

## Golden Rules

1. **Mirror existing tests before writing new ones.** Read one `*Test.java` and one `*IT.java` from the project and copy their setup (annotations, base classes, cleanup style). A test that invents its own infrastructure is a bug.
2. **Unit tests never start Spring.** Plain JUnit 5 + Mockito + AssertJ. If you need `@SpringBootTest`, it's an integration test — rename it `*IT`.
3. **Never leave red tests.** Generated tests must pass before the task is done.
4. **Extend, don't duplicate.** JHipster generates a baseline `<Entity>ResourceIT` at entity creation — add methods to it rather than creating a parallel class.

## Layer-by-Layer Patterns

### Validator (unit)
One test method per business rule: the valid case plus each failing rule.

- **Collect-Then-Fail projects**: assert the `MessageList` contains ALL expected errors in one pass — testing only the first error defeats the pattern's purpose:
  ```java
  BusinessException ex = catchThrowableOfType(() -> validator.validate(entity), BusinessException.class);
  assertThat(ex.getMessageList()).extracting("field").containsExactlyInAnyOrder("nom", "montant", "dateDebut");
  ```
- **Fail-fast projects**: assert the exception type and message of the first violated rule.
- **Strategy+Registry**: one test per subtype validator, plus one coordinator test asserting an unknown subtype is rejected (not silently skipped).

### Service (unit)
Mock repository + mapper with Mockito. Test the orchestration, not the framework:
- validator called **before** `repository.save(...)` (use `InOrder`)
- DTO returned, never the entity
- exception paths propagate (no swallowed `BusinessException`)

### Mapper (unit)
For polymorphic mappers: one round-trip test per subtype (`dto → entity → dto`), asserting the concrete type and discriminator survive the trip.

### Resource (integration)
Full HTTP → DB flow with MockMvc/TestRestTemplate against Testcontainers:
- CRUD happy paths with DB-state assertions (`repository.findAll()` count after POST)
- One test asserting the RFC7807 Problem body on validation failure: status 400 + populated `messages`/`fieldErrors` array
- Security: one 401 test on a protected endpoint without a token

## Testcontainers Setup

JHipster 8 wires this via `@IntegrationTest` (meta-annotation bundling `@SpringBootTest` + container config). Do NOT redeclare containers per test class — reuse the project's shared config (`src/test/java/**/config/*TestContainer*.java`). Container startup is the expensive part; the shared singleton pattern keeps `./mvnw verify` from spawning one DB per class.

## Test Data Convention

Follow JHipster's `createEntity()` pattern: static factory methods at the bottom of the test class building a valid default entity, with each test mutating only the field under test. Never inline 15-field constructors in test bodies.

## Coverage Expectations

- Every hand-written validator rule: ≥ 1 test
- Every service orchestration branch (validate → save → map): covered
- Every REST endpoint: happy path + at least one error path
- JaCoCo report: `target/site/jacoco/index.html` after `./mvnw verify`

## Anti-Patterns

- ❌ `@SpringBootTest` in a `*Test.java` file (wrong phase, 100× slower)
- ❌ Asserting only `assertThrows` without inspecting the accumulated errors
- ❌ `Thread.sleep()` for async — use Awaitility
- ❌ Test order dependencies — every test must pass alone (`-Dtest=X#method`)
- ❌ Mocking the class under test
