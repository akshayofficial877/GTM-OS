#!/usr/bin/env bash
# Builds a brain for a made-up company, adds a few sourced rows and a correction,
# then packs context for a task and runs the weekly review. Writes to ./out (safe to delete).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SKILL="$HERE/../skills/company-brain"
OUT="$HERE/out/northwind-brain"
rm -rf "$HERE/out"

python3 "$SKILL/scripts/scaffold.py" "$OUT" --company "Northwind Ledger (fictional)" \
  --owner "RevOps lead" --approver "Head of Sales"

# A proof point with a source, and a phrase buyers keep using
cat "$HERE/proof-rows.md" >> "$OUT/context/proof.md"
cat "$HERE/buyer-words-rows.md" >> "$OUT/context/buyer-words.md"

# A manager corrects an agent's email; it becomes a rule every agent reads first
python3 "$SKILL/scripts/brain.py" rule "$OUT" \
  --text "Never claim a time saving unless proof.md has a sourced number for it" \
  --mistake "Draft email said 'saves 10 hours a week' with no source" \
  --source "Head of Sales, review of week 3 drafts" --applies-to all

python3 "$SKILL/scripts/brain.py" index "$OUT"
python3 "$SKILL/scripts/brain.py" check "$OUT" || true
echo "--- context pack for an outbound email (first 25 lines) ---"
python3 "$SKILL/scripts/brain.py" pack "$OUT" --task "write a cold email to a finance controller" --budget 3000 | head -25
echo "--- weekly review ---"
python3 "$SKILL/scripts/brain.py" review "$OUT" --out "$HERE/out/review.md" || true
echo "(review also saved to examples/out/review.md)"
