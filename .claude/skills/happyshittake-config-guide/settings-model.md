# Model Settings

Settings controlling model selection, behavior, sampling parameters, and model roles.

## Sampling and Behavior

- **defaultThinkingLevel** (enum, default: `"high"`)
  - *Thinking Level* — Reasoning depth for thinking-capable models

- **hideThinkingBlock** (boolean, default: `false`)
  - *Hide Thinking Blocks* — Hide thinking blocks in assistant responses

- **repeatToolDescriptions** (boolean, default: `false`)
  - *Repeat Tool Descriptions* — Render full tool descriptions in the system prompt instead of a tool name list

- **temperature** (number, default: `-1`)
  - *Temperature* — Sampling temperature (0 = deterministic, 1 = creative, -1 = provider default)

- **topP** (number, default: `-1`)
  - *Top P* — Nucleus sampling cutoff (0-1, -1 = provider default)

- **topK** (number, default: `-1`)
  - *Top K* — Sample from top-K tokens (-1 = provider default)

- **minP** (number, default: `-1`)
  - *Min P* — Minimum probability threshold (0-1, -1 = provider default)

- **presencePenalty** (number, default: `-1`)
  - *Presence Penalty* — Penalty for introducing already-present tokens (-1 = provider default)

- **repetitionPenalty** (number, default: `-1`)
  - *Repetition Penalty* — Penalty for repeated tokens (-1 = provider default)

- **serviceTier** (enum, default: `"none"`)
  - *Service Tier* — OpenAI processing priority (none = omit parameter)

## Retry and Fallback

- **retry.maxRetries** (number, default: `3`)
  - *Retry Attempts* — Maximum retry attempts on API errors

- **retry.fallbackRevertPolicy** (enum, default: `"cooldown-expiry"`)
  - *Fallback Revert Policy* — When to return to the primary model after a fallback

## Model Roles

`modelRoles` is a `Record<string, string>` mapping role names to `provider/model` selectors. Set via `omp config set modelRoles.<role> <selector>`.

Built-in roles:

| Role | Tag | Purpose | Fallback Priority |
|------|-----|---------|-------------------|
| `default` | DEFAULT | Primary session model | — |
| `compaction` | COMPACT | Context compaction and summarization | sonnet, opus, o1, o3, deepseek |
| `smol` | SMOL | Fast/cheap tasks | Cerebras ZAI-GLM, haiku, flash, mini |
| `slow` | SLOW | Deep reasoning tasks | GPT-5, Codex, Opus, Pro |
| `vision` | VISION | Image understanding | — |
| `plan` | PLAN | Architecture and planning | — |
| `designer` | DESIGNER | UI/UX design tasks | Gemini Pro |
| `commit` | COMMIT | Commit message generation | — |
| `task` | TASK | Subagent delegation | — |

When a role is not explicitly configured, the system uses `priority.json` fallback patterns (matching model IDs against available models), then falls through to the current session model.

## Model Cycling

- **cycleOrder** (array of strings, default: `["smol", "default", "slow"]`)
  - Defines the order models cycle through when using the model cycle keybinding. Can include any role name (built-in or custom).

- **modelTags** (record, default: `{}`)
  - Assign metadata (name, color) to custom roles for UI display. Format: `{ "my-role": { "name": "My Role", "color": "accent" } }`.

- **modelProviderOrder** (array of strings, default: `[]`)
  - Preferred provider order when resolving ambiguous model selectors.

## Other Model Settings

- **enabledModels** (array, default: `[]`)
  - Explicit allow-list of model selectors. When non-empty, only these models are available.

- **disabledProviders** (array, default: `[]`)
  - Provider IDs to hide from the model selector.
