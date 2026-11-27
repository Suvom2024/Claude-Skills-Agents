#!/bin/bash
s="$1"; S=${SKILLS_WORKDIR:?set SKILLS_WORKDIR}
IFS='-' read -ra P <<< "$s"; n=${#P[@]}
for ((i=1;i<n;i++)); do
  o=$(IFS=-; echo "${P[*]:0:i}"); r=$(IFS=-; echo "${P[*]:i}")
  if GIT_TERMINAL_PROMPT=0 timeout 20 git ls-remote -q "https://github.com/$o/$r.git" HEAD >/dev/null 2>&1; then echo "$o/$r" >> $S/cph_resolved_new.txt; exit 0; fi
done
echo "$s" >> $S/cph_dead.txt
