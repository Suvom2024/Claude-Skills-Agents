---
description: Create a WhatsApp automation workflow in Spoki
---

Help the user create an automation workflow in Spoki.

## Understanding Automations

Spoki automations are triggered workflows that execute a series of steps when a contact enters the automation. Steps can include sending messages, delays, tagging, conditional logic, and more.

## Steps

1. **Understand the goal**: Ask the user to describe their desired automation in natural language. Examples:
   - "Send a welcome message, wait 1 hour, then send a follow-up"
   - "When a contact enters, add a tag and send a template"
   - "Create a drip campaign with 3 messages over 3 days"

2. **List existing resources**: Use relevant tools to gather context:
   - `list_templates` - for template messages
   - `list_tags` - for tagging contacts
   - `list_lists` - for list management
   - `list_automations` - to check for existing automations

3. **Check automation groups**: Use `list_automation_groups` to see available folders for organization.

4. **Explain the plan**: Present the automation steps to the user:
   - Step types: delay, free message, template message, add/remove tag, add/remove list, webhook, if/else conditions, etc.
   - Show the flow visually if possible

5. **Create the automation**: Use `start_automation` or the automation creation tools to build the workflow.

6. **Verify**: Use `get_automation` and `get_automation_steps` to confirm the automation was created correctly.

## Available Step Types
- Delay (wait for specified time)
- Free text message
- Template message
- Add/remove tags
- Add/remove from lists
- Webhooks (HTTP callbacks)
- If/else conditional branching
- Open/update tickets
- Custom field updates
- SMS messages
