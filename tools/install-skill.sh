#!/usr/bin/env bash
# Install any skill listed in catalog/skills/*.tsv into .claude/skills without cloning the whole repo.
#
#   tools/install-skill.sh <owner/repo> <path-to-skill-dir> [target-name] [dest-dir]
#   tools/install-skill.sh search <words...>      # grep the catalog
#
# Examples:
#   tools/install-skill.sh search terraform drift
#   tools/install-skill.sh anthropics/skills skills/pdf
#   tools/install-skill.sh gitlab.osti.gov/genesis/genesis-skills skills/lit-search lit-search
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ "${1:-}" == "search" ]]; then
  shift
  [[ $# -gt 0 ]] || { echo "usage: $0 search <words...>" >&2; exit 2; }
  pattern="$1"; shift
  results=$(grep -aih -- "$pattern" "$ROOT"/catalog/skills/*.tsv || true)
  for w in "$@"; do results=$(grep -ai -- "$w" <<<"$results" || true); done
  if [[ -z "$results" ]]; then echo "no matches"; exit 1; fi
  # columns: name  repo  path  description  vendored_as
  awk -F'\t' '{ v = ($5 != "") ? "  [already in .claude/skills/" $5 "]" : ""; printf "%-40s %s  %s%s\n    %s\n", $1, $2, $3, v, $4 }' <<<"$results" | head -n 120
  exit 0
fi

repo="${1:?usage: $0 <owner/repo> <skill-dir> [name] [dest]}"
path="${2-}"
name="${3:-$(basename "${path:-$repo}")}"
dest="${4:-$ROOT/.claude/skills}"

case "$repo" in
  gitlab.*) url="https://${repo}.git" ;;
  *)        url="https://github.com/${repo}.git" ;;
esac

if [[ -e "$dest/$name" ]]; then
  echo "error: $dest/$name already exists (pass a different target name as 3rd arg)" >&2
  exit 1
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
git clone -q --depth 1 --filter=blob:none --sparse "$url" "$tmp/src"
if [[ -n "$path" ]]; then
  git -C "$tmp/src" sparse-checkout set --no-cone "/$path/**"
fi
src="$tmp/src/${path}"
[[ -f "$src/SKILL.md" ]] || { echo "error: no SKILL.md at $repo/$path" >&2; exit 1; }

echo "---- review before installing (first 40 lines of SKILL.md) ----"
sed -n '1,40p' "$src/SKILL.md"
echo "----------------------------------------------------------------"
if grep -rEnI '(curl|wget)[^|]*\|\s*(sudo\s+)?(ba|z)?sh|base64\s+(-d|--decode)|/dev/tcp/|nc\s+-e' "$src" >/dev/null 2>&1; then
  echo "WARNING: this skill contains shell-download or decode patterns - read its scripts before use:" >&2
  grep -rEnI '(curl|wget)[^|]*\|\s*(sudo\s+)?(ba|z)?sh|base64\s+(-d|--decode)|/dev/tcp/|nc\s+-e' "$src" | head -n 10 >&2
fi

mkdir -p "$dest"
rsync -a --exclude '.git' "$src/" "$dest/$name/" 2>/dev/null || cp -R "$src" "$dest/$name"
rm -rf "$dest/$name/.git"
echo "installed -> $dest/$name"
