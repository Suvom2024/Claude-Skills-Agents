#!/bin/bash
k="$1"; S=${SKILLS_WORKDIR:?set SKILLS_WORKDIR}
d="$S/clones/$k"; [ -d "$d/.git" ] || exit 0
[ -f "$d/.fetched_md" ] && exit 0
mkdir "$S/locks/$k" 2>/dev/null || exit 0
cd "$d" || exit 0
git sparse-checkout init --no-cone >/dev/null 2>&1
printf '%s\n' '**/SKILL.md' '**/agents/*.md' '**/commands/**/*.md' '**/commands/*.md' '**/.claude-plugin/*.json' '!**/node_modules/**' > .git/info/sparse-checkout
GIT_TERMINAL_PROMPT=0 timeout 900 git checkout -q 2>/dev/null
touch .fetched_md
