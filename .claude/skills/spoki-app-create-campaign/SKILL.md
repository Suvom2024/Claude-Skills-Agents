---
description: Create and schedule a WhatsApp marketing campaign via Spoki
---

Guide the user through creating a WhatsApp marketing campaign in Spoki.

## Steps

1. **Choose a template**: Use `list_templates` to show available approved templates. The user must select one since WhatsApp campaigns require approved templates.

2. **Select recipients**: Ask how to target contacts:
   - Use `list_lists` to show existing contact lists
   - Or use `list_contacts` to find specific contacts
   - Ask user to select one or more lists

3. **Configure campaign details**:
   - Campaign name
   - Scheduled send time (or send immediately)

4. **Create the campaign** using `create_campaign` with:
   - `name`: campaign name
   - `template_id`: selected template ID
   - `list_ids`: selected list IDs (as JSON array string)
   - `scheduled_at`: ISO 8601 datetime (optional, for scheduled sends)

5. **Review**: Show the campaign summary including template name, recipient count, and scheduled time.

6. Confirm the campaign was created and remind the user they can check campaign status later using `list_campaigns`.
