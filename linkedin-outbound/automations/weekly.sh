#!/usr/bin/env bash
# Weekly LinkedIn review: acceptance, replies and results, posted to your own channel.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
LQ="$HERE/../skills/linkedin-outbound/scripts/li_queue.py"
CONFIG="${CONFIG:-$HERE/config.env}"
[ -f "$CONFIG" ] && set -a && . "$CONFIG" && set +a
: "${TRACKER:=data/tracker.csv}" "${OUT_DIR:=runs}" "${NOTIFY_SEND:=0}"
TODAY="${TODAY:-$(date +%F)}"; mkdir -p "$OUT_DIR"
python3 "$LQ" stats "$TRACKER" | tee "$OUT_DIR/weekly-$TODAY.txt"
SEND=(); [ "$NOTIFY_SEND" = "1" ] && SEND=(--send)
python3 "$HERE/notify.py" "$OUT_DIR/weekly-$TODAY.txt" --title "LinkedIn weekly review $TODAY" "${SEND[@]}"
