---
name: Steam Deals Analyzer
description: This skill should be used when the user asks to "check Steam deals", "find free Steam games", "Steam sales", "recommend games", "what's on sale on Steam", "show Steam discounts", or mentions Steam game recommendations based on their library. Provides Steam API knowledge, library analysis, and personalized game recommendations with currency conversion.
version: 0.1.0
---

# Steam Deals Analyzer

Monitor Steam store for free game giveaways and discounted titles, analyze the user's library to build a taste profile, and generate personalized recommendations with detailed explanations.

## Core Workflow

### 1. Load User Settings

Read the plugin's `.local.md` settings file to obtain:
- `steam_id` or profile URL
- `api_key` (Steam Web API key)
- `language` (ru/en, affects descriptions and output)
- `display_currency` (currency for displaying prices, e.g. RUB, USD, EUR)
- `budget` (max price in display_currency, 0 = use wallet balance, -1 = no limit)
- `check_interval` (how often to auto-check: 6h/12h/24h/48h/manual)

Wallet balance is extracted automatically from Steam's browser cookies — no manual cookie configuration needed. Steam must be running and logged in.

If settings are missing, prompt the user to run `/steam-setup`.

### 2. Check and Update Library Cache

Run the cache manager to determine if the library needs refreshing:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cache_manager.py should_check <interval>
```

If a check is needed or forced:

1. Fetch current library:
   ```bash
   python3 ${CLAUDE_PLUGIN_ROOT}/scripts/fetch_library.py <api_key> <steam_id_or_url>
   ```
2. Diff against cache:
   ```bash
   echo '<library_json>' | python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cache_manager.py diff
   ```
3. If new games found, fetch their details and update the taste profile
4. Update the cache:
   ```bash
   echo '<library_json>' | python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cache_manager.py update
   ```

### 3. Fetch Current Deals

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/fetch_deals.py <country_code> [max_price_cents]
```

Country code is derived from the Steam account's region (kz, ru, us, etc.). Optional `max_price_cents` filters deals server-side (in store currency cents, e.g. 1797 for 17.97₸). Use wallet balance or converted budget as this value.

### 4. Fetch Wallet Balance

Auto-extracts cookies from Steam's embedded browser — no manual cookie setup needed. Just requires Steam to be running and logged in.

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/fetch_balance.py
```

Returns `{balance, currency, balance_text}`. Convert to display_currency if needed:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/convert_currency.py <amount> <from> <to>
```

If extraction fails (Steam not running or cookies expired), fall back to manual budget from settings.

### 5. Filter and Match Deals

For each deal, fetch app details if not already cached:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/fetch_app_details.py <appid1,appid2,...> <language> <cc>
```

Apply filters:
- **Free giveaways**: Always include (discount_percent == 100)
- **Budget filter**: If wallet balance or manual budget is set, convert deal price to display_currency and compare
- **Already owned**: Exclude games already in the user's library

### 6. Generate Recommendations

Read the user's taste profile:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cache_manager.py profile
```

For each matching deal, generate a detailed recommendation including:
- Game name, current price (in display_currency), original price, discount percentage
- Expiration date of the deal
- Genre and core gameplay mechanics
- Why this game matches the user's preferences — reference specific games from their library, playtime patterns, and deep insights
- Platform availability (especially Linux/Steam Deck compatibility)

Format recommendations in the user's preferred language.

### 7. Deep Insights Collection

Check `needs_insight` in the taste profile. If there are games with 100+ hours and no recorded insight, ask the user about ONE game per session using AskUserQuestion with expressive, natural answer options.

Example for a user with 800h in Garry's Mod:
- Question: "У тебя 806 часов в Garry's Mod — что именно затянуло?"
- Options: ["Sandbox и постройки", "Мультиплеер с друзьями", "Моды и аддоны", "Всего понемногу", "Расскажу подробнее"]

Save the insight:
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cache_manager.py add_insight <appid> '<json>'
```

## Currency Handling

Steam prices arrive in the store's regional currency (e.g. KZT for Kazakhstan). The user may prefer a different display currency (e.g. RUB). Always:
- Convert prices to `display_currency` before showing
- Accept budget input in `display_currency`
- Show both original and converted price if currencies differ

## Notification Logic

After finding relevant deals:
1. If a Telegram plugin is available, send notification there
2. Otherwise, save to `${CLAUDE_PLUGIN_ROOT}/data/pending_notifications.json`
3. Show pending notifications on next session start

Mark the check as complete:
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cache_manager.py mark_checked
```

## Scripts Reference

All scripts are in `${CLAUDE_PLUGIN_ROOT}/scripts/`:

| Script | Purpose | Input |
|--------|---------|-------|
| `fetch_library.py` | Get user's owned games | api_key, steam_id/url |
| `fetch_deals.py` | Current sales and free games | country_code |
| `fetch_app_details.py` | Detailed game info | appid(s), language, cc |
| `fetch_balance.py` | Wallet balance (needs cookie) | steamLoginSecure |
| `cache_manager.py` | Library cache and taste profile | subcommand + args |
| `convert_currency.py` | Currency conversion | amount, from, to |

## Data Files

Stored in `${CLAUDE_PLUGIN_ROOT}/data/`:

| File | Purpose |
|------|---------|
| `library_cache.json` | Cached game library with playtimes |
| `user_profile.json` | Taste profile: genres, categories, deep insights |
| `last_check.json` | Timestamp of last deal check |
| `pending_notifications.json` | Unread deal notifications |
| `exchange_rates.json` | Cached currency exchange rates |
