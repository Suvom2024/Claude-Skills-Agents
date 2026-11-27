# Context Settings

Settings controlling context window management, compaction, promotion, branch summaries, and TTSR.

## Context Promotion

- **contextPromotion.enabled** (boolean, default: `true`)
  - *Auto-Promote Context* — Promote to a larger-context model on context overflow instead of compacting

## Compaction

- **compaction.enabled** (boolean, default: `true`)
  - *Auto-Compact* — Automatically compact context when it gets too large

- **compaction.strategy** (enum, default: `"context-full"`)
  - *Compaction Strategy* — Choose in-place context-full maintenance, auto-handoff, or disable auto maintenance (`off`)

- **compaction.thresholdPercent** (number, default: `-1`)
  - *Compaction Threshold* — Percent threshold for context maintenance; set to Default (`-1`) to use legacy reserve-based behavior

- **compaction.thresholdTokens** (number, default: `-1`)
  - *Compaction Token Limit* — Fixed token limit for context maintenance; overrides percentage if set

- **compaction.handoffSaveToDisk** (boolean, default: `false`)
  - *Save Handoff Docs* — Save generated handoff documents to markdown files for the auto-handoff flow

- **compaction.remoteEnabled** (boolean, default: `true`)
  - *Remote Compaction* — Use remote compaction endpoints when available instead of local summarization

- **compaction.remoteEndpoint** (string, default: `undefined`)
  - Custom remote compaction endpoint URL (no UI)

- **compaction.reserveTokens** (number, default: `16384`)
  - Tokens to reserve during compaction (no UI)

- **compaction.keepRecentTokens** (number, default: `20000`)
  - Recent tokens to preserve during compaction (no UI)

- **compaction.autoContinue** (boolean, default: `true`)
  - Auto-continue after compaction completes (no UI)

### Idle Compaction

- **compaction.idleEnabled** (boolean, default: `false`)
  - *Idle Compaction* — Compact context while idle when token count exceeds threshold

- **compaction.idleThresholdTokens** (number, default: `200000`)
  - *Idle Compaction Threshold* — Token count above which idle compaction triggers

- **compaction.idleTimeoutSeconds** (number, default: `300`)
  - *Idle Compaction Delay* — Seconds to wait while idle before compacting

## Branch Summaries

- **branchSummary.enabled** (boolean, default: `false`)
  - *Branch Summaries* — Prompt to summarize when leaving a branch

- **branchSummary.reserveTokens** (number, default: `16384`)
  - Tokens to reserve for branch summary (no UI)

## TTSR (Time Traveling Stream Rules)

- **ttsr.enabled** (boolean, default: `true`)
  - *TTSR* — Interrupt agent when output matches patterns

- **ttsr.contextMode** (enum, default: `"discard"`)
  - *TTSR Context Mode* — What to do with partial output when TTSR triggers (`discard` or `keep`)

- **ttsr.interruptMode** (enum, default: `"always"`)
  - *TTSR Interrupt Mode* — When to interrupt mid-stream vs inject warning after completion (`never`, `prose-only`, `tool-only`, `always`)

- **ttsr.repeatMode** (enum, default: `"once"`)
  - *TTSR Repeat Mode* — How rules can repeat: once per session or after a message gap (`once`, `after-gap`)

- **ttsr.repeatGap** (number, default: `10`)
  - *TTSR Repeat Gap* — Messages before a rule can trigger again
