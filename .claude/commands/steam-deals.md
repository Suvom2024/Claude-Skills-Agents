---
name: steam-deals
description: Check current Steam deals, free game giveaways, and get personalized recommendations based on your library
argument-hint: "[free|budget <amount>]"
allowed-tools: ["Bash", "Read", "Write", "AskUserQuestion"]
---

Check Steam for current deals and generate personalized game recommendations.

## Modes

- **No arguments**: Show all — free giveaways first, then discounted games matching the user's taste profile
- **`free`**: Show only free game giveaways (100% discount, free to keep)
- **`budget <amount>`**: Show deals within the specified budget in the user's display_currency

## Execution Steps

1. Load the `steam-deals` skill for full workflow details
2. Read user settings from the plugin's `.local.md` file
3. If settings are missing, inform the user to run `/steam-setup` first
4. Follow the skill's core workflow: update cache → fetch deals → filter → recommend
5. If `budget` mode and wallet cookie is available, use real wallet balance as the cap
6. Present recommendations in the user's preferred language with full details:
   - Game name and pricing (converted to display_currency)
   - Genre, mechanics, why it matches their taste
   - Deal expiration date
   - Steam Deck / Linux compatibility
7. After showing deals, check if there's a game needing a deep insight question — ask about one if so
