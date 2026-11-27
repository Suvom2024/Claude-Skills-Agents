---
name: render
description: Create Future Video Studio videos through the hosted MCP. Use for API-key account renders, Link pay-as-you-go quotes, status polling, cancellation, and finished video retrieval.
---

# Future Video Studio Render

Use this skill when the user wants Claude to create, quote, monitor, cancel, or retrieve a Future Video Studio render.

The plugin provides the hosted MCP server at `https://mcp.future.video/mcp` under the MCP server name `future-video-studio`.

## Billing Paths

Choose the billing path before submitting anything that spends money.

Account/API-key mode:

- Use `fvs_submit_render` only after the user explicitly approves spending FVS wallet credits.
- The MCP connector reads `FVS_AGENT_API_KEY` from the user's environment and forwards it as `X-FVS-Agent-Key`.
- If the key is not configured, do not ask the user to paste it into chat. Tell them to set `FVS_AGENT_API_KEY` in the environment where Claude Code runs.
- Show the render summary, target duration, resolution, selected models when known, and any available estimate or budget cap before submission.

Pay-as-you-go mode:

- Use `fvs_create_paid_render_quote` when the user has no FVS API key, wants a visible price before paying, or specifically asks for pay-as-you-go.
- Do not ask for raw card details.
- Return the `payment_url` and explain that payment must happen through Link or the approved agent payment surface.
- After payment, poll with `fvs_get_paid_render_status` using the returned `status_url`, or `quote_id` plus `claim_token`.

## Core Workflow

1. Convert the user's brief into an FVS render request.
2. Ask for clarification only when the missing detail affects cost, legality, or feasibility.
3. Pick account/API-key mode or pay-as-you-go mode.
4. For account mode, get explicit approval before calling `fvs_submit_render`.
5. For pay-as-you-go mode, call `fvs_create_paid_render_quote` and return the payment link.
6. Poll status until the render is complete, halted for review, failed, or the user asks to stop.
7. Return the final signed `final_video_url` when available.

## Preferred MCP Tools

- `fvs_submit_render`: account/API-key render submission
- `fvs_create_paid_render_quote`: Link pay-as-you-go quote creation
- `fvs_get_render_status`: account render status
- `fvs_get_paid_render_status`: paid quote/render status
- `fvs_cancel_render`: cancel an account-owned running render
- `fvs_download_final_video`: download a finished signed video URL when the MCP server filesystem is the right destination
- `fvs_example_render_request`: inspect a known-good request shape before building a payload

## Request Guidance

Use `project_mode`:

- `scene` for a screenplay or shot list without uploaded music
- `music` for soundtrack-led music videos
- `custom` for reference-heavy or brand-guided work

Common request fields:

- `name`
- `project_mode`
- `screenplay`
- `instructions`
- `additional_lore`
- `visual_style_preset`
- `visual_style_custom_instructions`
- `scene_target_duration_seconds`
- `shot_count`
- `ingredients_mode_enabled`
- `image_model`, `image_resolution`
- `video_model`, `video_resolution`
- `music_model`

When assets are needed through hosted MCP, use public HTTPS `upload_urls`. Local file paths are not available to the hosted MCP. For trusted local-file account workflows, use the bundled helper script in `scripts/future_video_render.py` instead of the hosted MCP.

## Safety And Cost Rules

- Never submit an account/API-key render without explicit approval to spend credits.
- Never conceal that a pay-as-you-go quote requires payment before rendering.
- Do not invent final URLs. Poll status and return only URLs returned by FVS.
- If a render fails or halts, report the exact FVS error and avoid submitting a new paid render unless the user approves.
- Keep `scene_target_duration_seconds` between 4 and 600.
- Keep `shot_count` between 1 and 64.

## Reference

For payload details, route names, and examples, load `references/api.md`.
