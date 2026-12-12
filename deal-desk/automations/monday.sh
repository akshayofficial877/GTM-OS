#!/usr/bin/env bash
# Monday pipeline brief: map the CRM export -> brief (risk + forecast + closing soon) -> discount check -> notify.
# Read-only: it never changes the CRM.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DR="$HERE/../skills/deal-desk/scripts/deal_risk.py"
CONFIG="${CONFIG:-$HERE/config.env}"
[ -f "$CONFIG" ] && set -a && . "$CONFIG" && set +a
: "${EXPORT:?set EXPORT in config.env}"; : "${MAPPING:=}" "${TARGET:=0}" "${MAX_DISCOUNT_PCT:=15}" "${OUT_DIR:=runs}" "${NOTIFY_SEND:=0}"
TODAY="${TODAY:-$(date +%F)}"; RUN="$OUT_DIR/$TODAY"; mkdir -p "$RUN"
DEALS="$EXPORT"
if [ -n "$MAPPING" ]; then python3 "$HERE/map_columns.py" "$EXPORT" "$MAPPING" --out "$RUN/deals.csv"; DEALS="$RUN/deals.csv"; fi
python3 "$DR" brief "$DEALS" --today "$TODAY" --target "$TARGET" --max-pct "$MAX_DISCOUNT_PCT" --out "$RUN/brief.md" >/dev/null
{ echo; echo "## Discount guardrail"; python3 "$DR" discount "$DEALS" --today "$TODAY" --max-pct "$MAX_DISCOUNT_PCT"; } >> "$RUN/brief.md"
echo "wrote $RUN/brief.md"
SEND=(); [ "$NOTIFY_SEND" = "1" ] && SEND=(--send)
python3 "$HERE/notify.py" "$RUN/brief.md" --title "Monday pipeline brief $TODAY" "${SEND[@]}"
