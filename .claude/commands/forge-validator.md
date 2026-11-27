---
name: forge-validator
description: Generate a Strategy+Registry validator layer for an entity, with per-subtype validators and error accumulation
argument-hint: "[EntityName]"
allowed-tools: [Bash, Read, Write, Edit, Glob, Grep]
---

Generate the validation layer for a JHipster entity, applying Strategy+Registry when the entity has subtypes.

## Steps

1. **Verify JHipster project** — check `.yo-rc.json` exists.

2. **Determine entity name**:
   - If `$ARGUMENTS` provided, use it
   - Otherwise ask: "Which entity needs a validation layer?"

3. **Detect the project's validation style** — read one or two existing validators in `src/main/java/**/service/valid*/`:
   - **Collect-Then-Fail**: `MessageList` accumulated, single `BusinessException` thrown at the end
   - **Fail-fast**: exceptions thrown at the first violated rule
   - Follow the existing style. If no validator exists yet, default to Collect-Then-Fail and say so.

4. **Analyze the entity** — read `src/main/java/**/domain/**/<EntityName>.java`:
   - Grep for `@DiscriminatorValue` subtypes and the discriminator enum
   - Collect the business rules to validate: ask the user for rules not derivable from annotations ("Which business rules should be enforced beyond the JPA constraints?")

5. **Generate — entity WITH subtypes** (Strategy + Registry):
   - `<EntityName>EventValidator.java`: functional interface with a single `validate(<EntityName> entity, MessageList messages)` method
   - `<EntityName>Validator.java`: coordinator that
     - injects `Map<String, <EntityName>EventValidator>` (Spring auto-populates it from bean names)
     - runs common-rule validation first, then resolves the subtype validator via `PREFIX + entity.getType().name()`
     - throws one `BusinessException` with the full `MessageList` if non-empty
   - One `@Component("<PREFIX>_<TYPE>")` validator class per subtype — every `@DiscriminatorValue` must have one
   - Declare the bean-name prefix as a constant (single source of truth for registry keys)

6. **Generate — flat entity**: single `<EntityName>Validator.java` component with common-rule methods, same accumulation style.

7. **Wire into the service** — locate `<EntityName>Service`/`ServiceImpl` and inject the validator, calling it before every `repository.save(...)`. If no service exists, note that `/jhipster-forge:forge-service` should run first.

8. **Compile check**:
   ```bash
   ./mvnw compile -q
   ```

9. **Post-generation** — suggest `/jhipster-forge:forge-test <EntityName>` to cover each rule with a test, and the `forge-reviewer` agent for a full-layer audit.

## Notes

- Registry resolution is by Spring bean name — adding a subtype later = one new `@Component("<PREFIX>_<NEW_TYPE>")` class, zero changes to the coordinator (Open/Closed)
- A subtype without a registered validator should be an explicit error in the coordinator, not a silent skip
- Validators contain business rules only — structural constraints (`@NotNull`, `@Size`) belong on the entity/DTO and are enforced by Bean Validation
- Use `LoggerFactory`, never `@Slf4j`
