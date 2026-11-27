from __future__ import annotations

from typing import TYPE_CHECKING, Any

from scripts.get_project import get_project

if TYPE_CHECKING:
    from collections.abc import Iterator

    from scripts.load_config import Config


def build_context(
    config: Config,
    *,
    include_conversations: bool = False,
    include_conversation_screenshots: bool = False,
    include_decisions: bool = False,
    include_decision_sketches: bool = False,
    include_guidelines_for_decisions: bool = False,
    include_guidelines_for_design_principles: bool = False,
    include_prd: bool = False,
) -> list[dict[str, Any]]:
    """Extract content blocks from a project for use in a Claude prompt.

    :param config: Project configuration. The project state is fetched via ``get_project``.
    :param include_conversations: Include the transcript of the conversation.
    :param include_conversation_screenshots: Also include screenshots captured in the conversations.
    :param include_decisions: Include the product/design decisions.
    :param include_decision_sketches: Also include sketches for each decision.
    :param include_guidelines_for_decisions: Include guidance for writing open-decision sections.
    :param include_guidelines_for_design_principles: Include the shared design principles.
    :param include_prd: Include the contents of all requirements files.
    :returns: Content blocks.
    """
    content_blocks: list[dict[str, Any]] = [
        {
            "type": "text",
            "text": "# Context",
        },
    ]

    project = get_project(config)

    if include_conversations:
        turns: list[dict[str, Any]] = [
            {
                "type": "message",
                "timestamp": message["timestamp"],
                "role": message["role"],
                "text": " ".join(message["text"].split()),
            }
            for conversation in project["conversations"]
            for message in conversation["messages"]
        ]

        if include_conversation_screenshots:
            turns.extend(
                {
                    "type": "screenshot",
                    "timestamp": screenshot["timestamp"],
                    "url": screenshot["image"]["url"],
                }
                for conversation in project["conversations"]
                for screenshot in conversation["screenshots"]
            )

        turns.sort(key=lambda turn: turn["timestamp"])

        if turns:
            content_blocks.append(
                {
                    "type": "text",
                    "text": "Here is full text of the conversation between the agent and user:",
                },
            )

            pending_messages: list[dict[str, Any]] = []

            for turn in turns:
                if turn["type"] == "screenshot":
                    if pending_messages:
                        content_blocks.append(
                            {
                                "type": "text",
                                "text": "\n".join(
                                    f"- {message['role']}: {message['text']}"
                                    for message in pending_messages
                                ),
                            },
                        )

                        pending_messages = []

                    content_blocks.append(
                        {
                            "type": "image",
                            "source": {
                                "type": "url",
                                "url": turn["url"],
                            },
                        },
                    )
                elif turn["text"]:
                    if pending_messages and pending_messages[-1]["role"] == turn["role"]:
                        pending_messages[-1]["text"] += " " + turn["text"]
                    else:
                        pending_messages.append(turn)

            if pending_messages:
                content_blocks.append(
                    {
                        "type": "text",
                        "text": "\n".join(
                            f"- {message['role']}: {message['text']}"
                            for message in pending_messages
                        ),
                    },
                )

    if include_decisions:
        decisions = {
            decision["open_question"]: {
                key: value
                for key, value in decision.items()
                if key not in ("open_question", "id")
                if include_decision_sketches or key not in ("sketches", "sketches_ready")
            }
            for decision in project["decisions"]
        }

        if decisions:
            content_blocks.append(
                {
                    "type": "text",
                    "text": "\n".join(
                        [
                            "Here are the product/design decisions raised during the conversation:",
                            *_as_bulleted_list(decisions),
                        ],
                    ),
                },
            )

    if include_prd and config.artifacts.prd_dir is not None and config.artifacts.prd_dir.is_dir():
        spec = "\n\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(config.artifacts.prd_dir.glob("requirements-*.md"))
        )

        if spec:
            content_blocks.append(
                {
                    "type": "text",
                    "text": "\n".join(
                        [
                            "Here is the latest PRD:",
                            spec,
                        ],
                    ),
                },
            )

    if include_guidelines_for_decisions:
        content_blocks.append(
            {
                "type": "text",
                "text": """\
## Open Decision Section Guidance

When writing or editing an open-decision section:

- The section should be useful to an engineer even before the decision is resolved: include the
  current best placeholder direction, but label it as provisional.
- The section should make the PM-owned uncertainty explicit: what fact, workflow, user need,
  business rule, data constraint, or edge case remains unresolved.
- The section should explain what changes when the answer changes: affected surfaces, hierarchy,
  data shown, user control, edge states, or implementation direction.
- Do not ask for visual preference. Do not leave vague notes like "TBD". Do not add unrelated new
  requirements while filling the section.
""",
            },
        )

    if include_guidelines_for_design_principles:
        content_blocks.append(
            {
                "type": "text",
                "text": """\
## Design Principles

1. Leverage the codebase of the app to understand the existing user journeys, capabilities, and
   design system. Great designers understand the product and how the design solution will fit in.
   Find the app and understand it.

2. Prioritize: The PM is not good at thinking about how all the requirements and user journeys
   should come together. As a result, the conversation will make it feel like all the requirements
   are equally important. That would lead to a really complex, unintuitive UX for users. Use your
   judgement and progressive disclosure to create a clean, simple, intuitive design change that
   solves for user needs.

3. Less is more: Avoid adding a visible UI element for every requirement.
   Add the least amount of UI possible to solve each problem. A bad outcome for users will be
   landing on a surface and being overwhelmed by all the information and actions that are on the
   page. Look for ways to make the default path clearer, and collapse secondary actions / defer
   advanced details.

 4. Full-featured does not mean everything is visible at once: Design the complete product behavior,
   including edge cases, permissions, approval paths, constraints, and failure states, but keep the
   default user experience focused on the single most important user question.

For each surface, clearly separate:
- Default visible state: what the user sees first.
- Secondary details: what is hidden behind disclosures, tabs, drawers, or follow-up screens.
- Edge states: loading, empty, warning, blocked, approval needed, success, and failure.
- Density rules: what should not be shown together because it would make the experience feel
  cluttered.

Use warnings, badges, status chips, and metadata only when they change the user's next decision. Do
not label every row or element just because the information exists. 5. Every Visible Detail Needs a
Reason: Do not put information on the screen just because it might be useful. The default UI should
only show information the user explicitly asked for, the conversation clearly implies, or the
workflow cannot succeed without. If a detail is not clearly required, either remove it or hide it
behind a disclosure. 6. Do Less When Guessing: When you are unsure what data belongs in a section,
do not invent more data and UI to house it. Uncertainty should make the design quieter, not more
detailed. Take less visual risk: when in doubt, under-add. 7. Space awareness: Do not cram
information into a space just because the information is related. Before placing content in a space,
ask whether it has enough room to breathe. Whitespace is an ESSENTIAL part of the design. Either
remove the info or use progressive disclosure. 8. Follow the design system: Ensure the change looks
and feels like the product in question. 9. Be visually specific: For every new or changed surface,
specify layout, hierarchy, density, component choice, interaction states, and the exact
design-system components/tokens to reuse. Use existing app spacing, radius, color, typography, and
elevation tokens. Only provide raw pixel values when the source app uses raw values or when a new
layout constraint is necessary.
""",
            },
        )

    return content_blocks


def _as_bulleted_list(
    values: list[Any] | dict[str, Any],
    *,
    indent: int = 0,
) -> Iterator[str]:
    if isinstance(values, list):
        for value in values:
            if isinstance(value, (list, dict)):
                yield from _as_bulleted_list(value, indent=indent)
            else:
                yield f"{'  ' * indent}- {value}"
    elif isinstance(values, dict):
        for key, value in values.items():
            if value in (None, "", [], {}):
                continue
            elif isinstance(value, (list, dict)):
                yield f"{'  ' * indent}- {key}:"
                yield from _as_bulleted_list(value, indent=indent + 1)
            else:
                yield f"{'  ' * indent}- {key}: {value}"
