#!/usr/bin/env bash
# Daily LinkedIn run: today's capped list -> drafts (optional agent) -> lint -> hand-off -> stale invites -> notify.
# It never logs in to LinkedIn, scrapes or sends. A person sends from the hand-off.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
LQ="$HERE/../skills/linkedin-outbound/scripts/li_queue.py"
CONFIG="${CONFIG:-$HERE/config.env}"
[ -f "$CONFIG" ] && set -a && . "$CONFIG" && set +a
: "${PROSPECTS:?set PROSPECTS in config.env}"; : "${TRACKER:=data/tracker.csv}"; : "${OUT_DIR:=runs}"
: "${DAILY_CAP:=15}" "${WEEKLY_CAP:=80}" "${PER_ACCOUNT:=2}" "${COOLDOWN_DAYS:=90}" "${STALE_DAYS:=21}"
: "${DRAFTER:=}" "${NOTIFY_SEND:=0}"
TODAY="${TODAY:-$(date +%F)}"; RUN="$OUT_DIR/$TODAY"; mkdir -p "$RUN"
TRK=(); [ -f "$TRACKER" ] && TRK=(--tracker "$TRACKER")

python3 "$LQ" queue "$PROSPECTS" --today "$TODAY" "${TRK[@]}" --daily "$DAILY_CAP" --weekly "$WEEKLY_CAP" \
  --per-account "$PER_ACCOUNT" --cooldown-days "$COOLDOWN_DAYS" --out "$RUN/queue.csv" 2> "$RUN/queue-log.txt"
cat "$RUN/queue-log.txt"

if [ -n "$DRAFTER" ] && [ ! -f "$RUN/drafts.csv" ]; then
  # The agent reads the prompt and writes $RUN/drafts.csv. It has no way to send anything.
  sed "s|\${RUN_DIR}|$RUN|g" "$HERE/draft-prompt.md" | $DRAFTER > "$RUN/drafter-log.txt" 2>&1 || echo "drafter failed; see $RUN/drafter-log.txt"
fi
if [ -f "$RUN/drafts.csv" ]; then
  python3 "$LQ" lint "$RUN/drafts.csv" > "$RUN/lint.txt"; echo "lint: $(tail -1 "$RUN/lint.txt")"
  python3 "$LQ" handoff "$RUN/queue.csv" "$RUN/drafts.csv" --out "$RUN/handoff.md"
else
  python3 "$LQ" handoff "$RUN/queue.csv" --out "$RUN/handoff.md"
fi
[ -f "$TRACKER" ] && python3 "$LQ" stale "$TRACKER" --today "$TODAY" --days "$STALE_DAYS" > "$RUN/stale.txt" && cat "$RUN/stale.txt"

{ head -1 "$RUN/queue-log.txt" 2>/dev/null || true
  grep -c "^## " "$RUN/handoff.md" | sed 's/^/people in the hand-off: /'
  [ -f "$RUN/lint.txt" ] && tail -1 "$RUN/lint.txt"
  [ -f "$RUN/stale.txt" ] && head -1 "$RUN/stale.txt"
  echo "Hand-off: $RUN/handoff.md"; } > "$RUN/summary.txt"
SEND=(); [ "$NOTIFY_SEND" = "1" ] && SEND=(--send)
python3 "$HERE/notify.py" "$RUN/summary.txt" --title "LinkedIn hand-off for $TODAY" "${SEND[@]}"
