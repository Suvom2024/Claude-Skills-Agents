#!/usr/bin/env bash
# Answer an incoming Travel Rule request when the asked wallet is NOT yours.
# The exchange ends at unconfirmedOwnership, which is final.
# Usage: reject_ownership.sh TRANSACTION_ID
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
: "${SUMSUB_APP_TOKEN:?}" "${SUMSUB_SECRET_KEY:?}"
TXN_ID="${1:?Usage: reject_ownership.sh TRANSACTION_ID}"
exec bash "$SCRIPT_DIR/sumsub_curl.sh" POST "/resources/kyt/txns/${TXN_ID}/ownership/unconfirmed"
