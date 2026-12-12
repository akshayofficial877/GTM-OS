#!/usr/bin/env bash
# Runs the four deal desk checks on six made-up open deals. Read-only; writes to ./out (safe to delete).
# Some checks exit 2 on purpose: that is how they flag a problem.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RISK="$HERE/../skills/deal-desk/scripts/deal_risk.py"
CSV="$HERE/open_deals.csv"
mkdir -p "$HERE/out"
for cmd in risk forecast discount brief; do
  echo "=== $cmd ==="
  python3 "$RISK" "$cmd" "$CSV" --today 2026-12-12 --target 150000 --max-pct 15 --out "$HERE/out/$cmd.md"
  echo "(exit $?; saved to examples/out/$cmd.md)"
done
