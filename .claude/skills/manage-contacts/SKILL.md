---
description: Search, create, update, and manage contacts in Spoki
---

Help the user manage their Spoki contacts. Determine what they want to do:

## Available Actions

### Search contacts
Use `list_contacts` with filters like `search`, `phone`, `email`, `first_name`, `last_name`, `tag`, `language`.

### View contact details
Use `get_contact` with the contact ID.

### Create or sync a contact
Use `sync_contact` with at minimum a `phone` number. Optional: `first_name`, `last_name`, `email`, `language`, `notes`.

### Update a contact
Use `update_contact` with the contact `id` and fields to update.

### Delete a contact
Use `delete_contact` with the contact `id`.

### Manage tags
- Use `list_tags` to see available tags
- Use `create_tag` to create a new tag

### Manage lists
- Use `list_lists` to see available lists
- Use `create_list` to create a new list
- Use `sync_contacts_to_list` to add contacts to a list
- Use `remove_contacts_from_list` to remove contacts

### Manage custom fields
- Use `list_custom_fields` to see available custom fields
- Use `create_custom_field` to create a new custom field

Always confirm actions before executing destructive operations (delete, remove).
