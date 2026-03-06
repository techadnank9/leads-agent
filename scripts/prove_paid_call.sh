#!/usr/bin/env bash
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: $0 <PUBLIC_BASE_URL> [PAYMENT_SIGNATURE]"
  exit 1
fi

BASE_URL="$1"
SIGNATURE="${2:-demo_payment_signature_123456789}"

curl -i -sS "$BASE_URL/leads?industry=software&city=San%20Francisco&limit=10" \
  -H "x-buyer-id: external-buyer" \
  -H "payment-signature: $SIGNATURE"

echo

echo "=== ECONOMY STATUS ==="
curl -sS "$BASE_URL/economy/status"
