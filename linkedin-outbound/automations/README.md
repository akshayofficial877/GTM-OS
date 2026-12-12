# Automations

Everything up to the send runs on a schedule. The send stays with a person, because LinkedIn's User Agreement bans tools that send invites or messages for you, and accounts that use them get restricted.

| When | What runs | Output | Who acts |
|---|---|---|---|
| Weekdays, early morning | `daily.sh`: today's capped list → drafts (optional agent) → lint → hand-off → invites to withdraw | `runs/YYYY-MM-DD/handoff.md`, a short summary in your Slack | The sender reviews and sends from the hand-off (about 20 minutes), then logs each send |
| After each send | `li_queue.py log tracker.csv <id> invite` (or `message`, `follow_up`, `accepted`, `replied`, `withdrawn`) | One row in the tracker | The sender |
| When replies come in | `reply-prompt.md` with your agent | Sorted replies, draft answers, proposed CRM writes | A person approves each CRM write and sends each answer |
| Mondays | `weekly.sh`: acceptance, replies, results | `runs/weekly-YYYY-MM-DD.txt`, posted to your Slack | You tune targeting and notes |

**Never automated here:** logging in to LinkedIn, sending invites, messages, InMails or comments, visiting profiles, scraping, and writing to the CRM without approval.

## Set up (10 minutes)

1. Keep your data in a **private** repo or folder: `data/prospects.csv` (columns in `../skills/linkedin-outbound/templates/prospects.csv`) and `data/tracker.csv`.
2. `cp linkedin-outbound/automations/config.env.example linkedin-outbound/automations/config.env` and edit the paths and caps.
3. Try it once by hand from the repo root: `bash linkedin-outbound/automations/daily.sh`. It posts nothing unless `NOTIFY_SEND=1`.
4. Optional, for drafts written automatically: set `DRAFTER` to a headless agent command that reads a prompt on stdin (for example `claude -p`, with its tools limited to reading files, writing the run folder and running `li_queue.py`). Without it, ask your agent in a chat: *"Draft notes for today's LinkedIn queue."*
5. Schedule it, using whichever you already have:
   - **cron:** `30 8 * * 1-5 cd /path/to/repo && bash linkedin-outbound/automations/daily.sh >> runs/cron.log 2>&1` and `0 9 * * 1 cd /path/to/repo && bash linkedin-outbound/automations/weekly.sh`
   - **GitHub Actions:** copy `github-actions-example.yml` into your private repo's `.github/workflows/` and add `SLACK_WEBHOOK_URL` as a repository secret.
   - **n8n, Make or Zapier:** a schedule trigger → run the script (or an "execute command" node) → post `summary.txt` to Slack. Keep the same rule: nothing in the flow sends on LinkedIn.
   - **A scheduled agent task** (Claude Code or similar): schedule the prompt *"Run linkedin-outbound/automations/daily.sh, draft any missing notes, and post the summary."*

## Getting prospects in automatically

Point `PROSPECTS` at a file your existing tools refresh: a scheduled CRM report, a Sales Navigator list export you update weekly, or an enrichment table (Clay, Apollo or similar) set to export on a schedule. Keep signal sources in the `signal_source` column; the queue skips signals without one.
