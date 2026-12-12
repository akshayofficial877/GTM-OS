#!/usr/bin/env bash
# Builds today's list from 12 made-up prospects, lints four drafts (two pass, two fail on purpose)
# and prints weekly stats. No network access, nothing is sent. Writes to ./out (safe to delete).
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
LQ="$HERE/../skills/linkedin-outbound/scripts/li_queue.py"
mkdir -p "$HERE/out"
echo "=== today's list ==="
python3 "$LQ" queue "$HERE/prospects.csv" --today 2026-12-12 --tracker "$HERE/tracker.csv" --daily 6 --out "$HERE/out/queue.csv"
cat "$HERE/out/queue.csv"
echo; echo "=== lint drafts ==="
python3 "$LQ" lint "$HERE/drafts.csv"; echo "(exit $?; 2 means some drafts need changes)"
echo; echo "=== weekly stats ==="
python3 "$LQ" stats "$HERE/tracker.csv"
