#!/usr/bin/env bash
# Answer an incoming Travel Rule request when the asked wallet is yours:
# confirm the address and say whose it is, in one call. Pass an applicantId,
# or '-' to read a JSON body ({"applicantId": ...} or
# {"applicantParticipant": {...}}) from stdin.
# Usage: confirm_ownership.sh TRANSACTION_ID APPLICANT_ID
#        confirm_ownership.sh TRANSACTION_ID - < body.json
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
: "${SUMSUB_APP_TOKEN:?}" "${SUMSUB_SECRET_KEY:?}"
TXN_ID="${1:?Usage: confirm_ownership.sh TRANSACTION_ID APPLICANT_ID|-}"
WHO="${2:?Usage: confirm_ownership.sh TRANSACTION_ID APPLICANT_ID|-}"
case "$WHO" in confirmed|unconfirmed) echo "error: pass an applicantId or '-'; to reject use reject_ownership.sh" >&2; exit 2;; esac
if [[ "$WHO" == "-" ]]; then
  exec bash "$SCRIPT_DIR/sumsub_curl.sh" POST "/resources/kyt/txns/${TXN_ID}/ownership/confirmed" -
fi
BODY_FILE="$(mktemp)"
trap 'rm -f "${BODY_FILE}"' EXIT
printf '{"applicantId":"%s"}' "$WHO" >"$BODY_FILE"
exec bash "$SCRIPT_DIR/sumsub_curl.sh" POST "/resources/kyt/txns/${TXN_ID}/ownership/confirmed" "$BODY_FILE"
