#!/bin/bash
r="$1"; S=${SKILLS_WORKDIR:?set SKILLS_WORKDIR}
k=$(echo "$r" | tr / __); d="$S/clones/$k"
[ -f "$S/trees/$k.txt" ] && exit 0
if [ ! -d "$d/.git" ]; then
  rm -rf "$d"
  GIT_TERMINAL_PROMPT=0 timeout 240 git clone -q --filter=blob:none --no-checkout --depth 1 "https://github.com/$r.git" "$d" >/dev/null 2>&1 || { echo -e "$r\tFAIL" >> $S/scan_fail.tsv; rm -rf "$d"; exit 0; }
fi
date=$(git -C "$d" log -1 --format=%cI 2>/dev/null)
git -C "$d" ls-tree -r --name-only HEAD > "$S/trees/$k.tmp" 2>/dev/null
{ echo "#DATE $date"; cat "$S/trees/$k.tmp"; } > "$S/trees/$k.txt"; rm -f "$S/trees/$k.tmp"
if ! grep -qE '(^|/)SKILL\.md$|(^|/)(agents|commands)/[^/]+\.md$|\.claude-plugin/' "$S/trees/$k.txt"; then rm -rf "$d"; fi
exit 0
