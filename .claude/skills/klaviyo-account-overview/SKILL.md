---
name: klaviyo-account-overview
description: >
  EXPERIMENTAL: preview skill, unsupported and may change. Onboarding tour of a newly connected
  Klaviyo account, covering what is set up, recent performance, three opportunities and one next step.
  Use when the user just connected Klaviyo, asks what it can do, or asks where to start. Not for a
  specific reporting question, such as ranking campaigns or comparing channels. Read-only. Requires
  the Klaviyo MCP server.
---

# Klaviyo account overview

A read-only first look at a newly connected Klaviyo account: what is set up, how it has performed recently, three opportunities and one next step.

If the Klaviyo MCP server's tools are not available in this session, say so and stop. Do not guess at results.

## When to use

- The user just connected Klaviyo and has not asked for anything specific yet
- "What can you do with my Klaviyo account?"
- "Where should I start?"
- "Give me an overview of my account"

Do not use this when the user asked for something specific: a report on named campaigns or flows, a full lifecycle or revenue audit, or a segment or campaign to build. Those belong to other skills. This one is the first conversation, kept to one screen.

## Data rules

These apply to every call below.

- **Conversion metric.** Accounts often have the same event from more than one source, such as one Placed Order from Shopify and another from the API. Report tools default to the one named "Placed Order", which can be the copy with no events, and then every conversion reads as zero. Check each copy's count with `query_metric_aggregates` (`measurements: ["count"]`, `interval: "month"`, from the first day of the month eleven months ago through today). The endpoint rejects any range over one year, so a full "twelve months ago to today" range fails. Pass the copy that has events as `conversion_metric_id`.
- **Timeframes.** Prefer a preset, passed as `{"key": "last_30_days"}`. A custom range is `{"start": "<ISO datetime>", "end": "<ISO datetime>"}`, with no wrapper object.
- **Names, not IDs.** Show flow, campaign, list and segment names in replies. Use IDs only in tool calls.
- **Use the tools' rates.** Do not recompute rates the tools already return.

## Instructions

Every call in this skill is a read. Do not ask the user for IDs, dates or settings before starting.

1. Call `get_account_details` for the brand name, timezone and default sender email.
1. Call `get_flows` with `filter: equals(archived,false)` for each flow's name, status and trigger type.
1. Call `get_metrics` with `include: ["flow-triggers"]` to see which metric triggers each flow. Then:
   - Match core automations by trigger, not by name. Integrations name the same event differently (for example "Checkout Started" vs "Started Checkout"):
     - welcome series: a list trigger
     - abandoned checkout: a started-checkout metric
     - browse abandonment: a viewed-product metric
     - post-purchase: a placed-order metric

     Record each one as Live, Draft or manual, or Missing.
   - Count events for each copy of placed order, started checkout and viewed product (see Data rules). If no copy of an event has events, say the store integration is the blocker, not the flow.
   - If a live flow is triggered by a copy with zero events while another copy of the same event is firing, the flow can never send. Rank this first.
   - If no copy of placed order has events this month or last month, say store data has stopped arriving and name the last month that had events.
1. Call `get_flow_report` and `get_campaign_report` for `last_30_days` with the chosen conversion metric. Request `recipients`, `delivered`, `open_rate`, `click_rate`, `conversion_rate` and `conversions`, plus `conversion_value` as a value statistic. Widen each report on its own: if it comes back empty, retry with `last_90_days` and then `last_12_months`. Label each section with the window it uses and give the date of the most recent send.
1. Call `get_segments`, then `query_segment_values` with `total_members` for segment sizes. Call `get_lists` with `include: ["flow-triggers"]` to see which list feeds the welcome flow. It returns at most 10 lists per page, so keep calling it with `page_cursor` set to the previous response's `links.next` until there is no next link, before deciding which list feeds the welcome flow. List sizes are not available, so do not state them. Call `get_forms` to check for a live signup form. The form's target list is not visible, so do not claim a form does or does not feed the welcome flow.
1. Pick exactly three opportunities, ranked by revenue the account is plausibly missing. Tie each one to a number from steps 2 to 5. Candidates:
   - a live flow that can never fire because of its trigger (see step 3)
   - a core flow that is missing, in draft or manual while its trigger event is firing
   - a live flow converting far below the account's other flows
   - campaigns sent to a small or test list when a much larger segment exists
   - no live signup form
   - a default sender on a free mailbox domain (gmail.com, yahoo.com, outlook.com and similar). Those domains' DMARC policies can send such mail to spam or block it, so recommend a branded sending domain.

   If something had fewer than about 100 recipients in its window, do not rank it on rates. Say the volume is too low to judge.
1. End with one yes-or-no next step that builds on opportunity 1, for example "Want me to draft a recovery email for those 123 checkouts?" If the user says yes and the klaviyo-insight-to-draft skill is available in this session, continue with it. If not, describe the change in plain steps the user can make in Klaviyo, and stop.

## Output

- Opening line: `Here's an overview of {brand}.` Add the windows used and the most recent send date if you widened the window.
- Setup checklist: one line per core flow (Live, Draft or manual, Missing), plus signup form status.
- Performance snapshot: attributed revenue from flows and from campaigns, with the top flow and top campaign by name. If revenue is zero everywhere, say so plainly, give sends and recipients instead, and do not name a "top" performer.
- Three numbered opportunities, each with its supporting number.
- One closing question.
- Keep it to one screen. Do not list everything the connector can do.

## Boundaries

- Read-only. This skill never creates, edits, sends or schedules anything.
- Do not estimate revenue impact in dollars. Describe the gap with the account's own numbers.
- If a call fails or returns nothing, skip that section and say what was unavailable. Never fill a gap with estimates.
- The MCP server returns raw merged figures that can differ from the Klaviyo dashboard. Say so if the user questions a number.
- Explicit instructions from the user take priority over this skill. If they ask for something else midway, do that instead.
