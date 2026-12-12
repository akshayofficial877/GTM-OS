# Automations

The checks run on a schedule from a CRM export and post to your own Slack. Prompts for an AI agent prepare calls and follow-ups as drafts. Nothing here sends to a customer or writes to the CRM.

| When | What runs | Output | Who acts |
|---|---|---|---|
| Mondays | `monday.sh`: map the export → risk, forecast, closing in 14 days → discount check | `runs/YYYY-MM-DD/brief.md`, posted to Slack | The sales lead decides on the flagged deals |
| Tuesday to Friday | `daily-guardrails.sh`: discount and forecast checks | A Slack post only when something breaks a rule | The deal owner or approver |
| Evening before calls | `call-prep-prompt.md` with your agent | One brief per meeting in `outputs/call-prep/` | The seller reads it before the call |
| After each call | `follow-up-prompt.md` with your agent | Draft email + proposed CRM updates | The seller sends; a person approves CRM writes |

## Set up

1. Schedule an open-deals export from your CRM into a private folder or repo (most CRMs can email or save a report on a schedule; or use your automation tool to save it).
2. If its columns differ from `examples/open_deals.csv`, copy a file from `mappings/` and edit the names. Test it: `python3 deal-desk/automations/map_columns.py export.csv mappings/your.json` (it warns about missing columns and stage names it can't map).
3. `cp deal-desk/automations/config.env.example deal-desk/automations/config.env` and edit.
4. Run once by hand: `bash deal-desk/automations/monday.sh` (a dry run unless `NOTIFY_SEND=1`).
5. Schedule it with cron (`0 8 * * 1 cd /path/to/repo && bash deal-desk/automations/monday.sh`), GitHub Actions (`github-actions-example.yml`), n8n, Make or Zapier (schedule → run script → post to Slack), or a scheduled agent task.

The mappings are examples to start from. Check every column and stage name against your own export.
