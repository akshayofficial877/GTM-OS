#!/usr/bin/env bash
# Weekly brain review: rebuild the index, check files, list what is unsourced or stale, and post a summary.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
BR="$HERE/../skills/company-brain/scripts/brain.py"
CONFIG="${CONFIG:-$HERE/config.env}"
[ -f "$CONFIG" ] && set -a && . "$CONFIG" && set +a
: "${BRAIN:?set BRAIN in config.env}"; : "${STALE_DAYS:=14}" "${OUT_DIR:=runs}" "${NOTIFY_SEND:=0}"
TODAY="${TODAY:-$(date +%F)}"; RUN="$OUT_DIR/$TODAY"; mkdir -p "$RUN"
python3 "$BR" index "$BRAIN"
python3 "$BR" check "$BRAIN" --today "$TODAY" > "$RUN/check.txt"; tail -1 "$RUN/check.txt"
python3 "$BR" review "$BRAIN" --today "$TODAY" --stale-days "$STALE_DAYS" --out "$RUN/review.md" > /dev/null
{ sed -n '1,4p' "$RUN/review.md"; grep -E "^(ERROR|WARN)" "$RUN/check.txt" | head -15; grep -E "rows? ha(s|ve) no source" "$RUN/review.md" || true; } > "$RUN/summary.txt"
cat "$RUN/summary.txt"
SEND=(); [ "$NOTIFY_SEND" = "1" ] && SEND=(--send)
python3 "$HERE/notify.py" "$RUN/summary.txt" --title "Company brain weekly review $TODAY" "${SEND[@]}"
