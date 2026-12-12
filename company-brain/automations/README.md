# Automations

Keeps the brain accurate without anyone remembering to. Nothing here sends a message or writes outside the brain folder.

| When | What runs | Output | Who acts |
|---|---|---|---|
| Mondays | `weekly-review.sh`: rebuild the index, check files, list unsourced rows and stale files | `runs/YYYY-MM-DD/review.md`, a summary in your Slack | The brain owner fills the gaps |
| Every commit to the brain | `pre-commit` hook (or the pull-request check in `github-actions-example.yml`) | Blocks secrets, missing owners and broken files | Whoever made the change |
| When new calls, deals or corrections arrive | `ingest-prompt.md` with your agent, over the brain's `inbox/` folder | Updated buyer words, proof, objections and rules, with sources | A person reviews the diff before merging |
| When someone corrects an agent | `brain.py rule` (one command, or via the ingest prompt) | A new line in `context/rules.md` that every agent reads first | The person who corrected it |

## Set up

1. Keep your brain folder in a **private** git repo.
2. `cp company-brain/automations/config.env.example company-brain/automations/config.env` and set `BRAIN`.
3. Run once: `bash company-brain/automations/weekly-review.sh` (a dry run unless `NOTIFY_SEND=1`).
4. Schedule it with cron (`0 9 * * 1 cd /path/to/repo && bash company-brain/automations/weekly-review.sh`), GitHub Actions (`github-actions-example.yml`), n8n, Make or Zapier, or a scheduled agent task.
5. Optional: drop call transcripts into `inbox/` automatically (most call recorders can export to a folder or Drive on a schedule), then schedule the ingest prompt. Keep the review of its changes with a person.
