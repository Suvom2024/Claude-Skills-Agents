---
description: View Spoki analytics, reports, and account metrics
---

Help the user understand their Spoki account performance and analytics.

## Available Data

### Account Reports
Use `get_account_report` with `account_id` to view current usage metrics including:
- Message counts (sent, delivered, read)
- Credit balance
- Active conversations

### Usage Reports
Use `list_reports` to see historical usage reports with filtering:
- `granularity`: "Day", "Month", or "Year"
- `start_date` / `end_date`: for date range filtering
- `ordering`: sort by period or ID

### Automation Analytics
Use `get_automation_analytics` with an automation `id` to see:
- Contacts who entered the automation
- Completion rates
- Step-by-step performance

### Campaign Overview
Use `list_campaigns` to see all campaigns and their statuses.

### Contact Stats
Use `list_contacts` with various filters to analyze contact data.

## Approach

1. Ask what metrics the user is interested in
2. Fetch the relevant data using the appropriate tools
3. Present the data in a clear, summarized format
4. Offer insights and suggestions based on the numbers
