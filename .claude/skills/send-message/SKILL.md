---
description: Send a WhatsApp message to a contact via Spoki
---

Help the user send a WhatsApp message through their Spoki account.

## Steps

1. Ask what type of message they want to send:
   - **Free text message**: A custom text message
   - **Template message**: A pre-approved WhatsApp template
   - **Note**: An internal note on the contact's conversation

2. For **template messages**:
   - Use `list_templates` to show available templates
   - Ask which template to use
   - If the template has variables/custom fields, ask for values

3. For **free text messages**:
   - Ask for the message text

4. Get the recipient:
   - Ask for the phone number (with country code, e.g., +39...)
   - Or use `list_contacts` to search for an existing contact

5. Send the message using `send_message` with the appropriate parameters:
   - `phone`: recipient phone number
   - `type`: "Message", "Template", or "Note"
   - `text`: message text (for free messages)
   - `template_id`: template ID (for template messages)
   - `content_type`: "Text"

6. Confirm the message was sent successfully.
