#!/usr/bin/env bash
# Daily check: posts only when a deal breaks the discount guardrail or the forecast fails a check.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DR="$HERE/../skills/deal-desk/scripts/deal_risk.py"
CONFIG="${CONFIG:-$HERE/config.env}"
[ -f "$CONFIG" ] && set -a && . "$CONFIG" && set +a
: "${EXPORT:?set EXPORT in config.env}"; : "${MAPPING:=}" "${TARGET:=0}" "${MAX_DISCOUNT_PCT:=15}" "${OUT_DIR:=runs}" "${NOTIFY_SEND:=0}"
TODAY="${TODAY:-$(date +%F)}"; RUN="$OUT_DIR/$TODAY"; mkdir -p "$RUN"
DEALS="$EXPORT"
if [ -n "$MAPPING" ]; then python3 "$HERE/map_columns.py" "$EXPORT" "$MAPPING" --out "$RUN/deals.csv" 2>/dev/null; DEALS="$RUN/deals.csv"; fi
{ python3 "$DR" discount "$DEALS" --today "$TODAY" --max-pct "$MAX_DISCOUNT_PCT"; d=$?
  python3 "$DR" forecast "$DEALS" --today "$TODAY" --target "$TARGET" | sed -n '/problems/,$p'; f=${PIPESTATUS[0]}
  echo "codes $d $f"; } > "$RUN/guardrails.txt"
if grep -q "codes 0 0" "$RUN/guardrails.txt"; then echo "all checks pass; nothing posted"; exit 0; fi
sed -i '/^codes /d' "$RUN/guardrails.txt"; cat "$RUN/guardrails.txt"
SEND=(); [ "$NOTIFY_SEND" = "1" ] && SEND=(--send)
python3 "$HERE/notify.py" "$RUN/guardrails.txt" --title "Deal desk check $TODAY" "${SEND[@]}"
