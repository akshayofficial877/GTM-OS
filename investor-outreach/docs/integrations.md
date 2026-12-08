# Integrations, costs and fallbacks

| Integration | Used for | Account needed | Cost notes (as of late 2026, check current pricing) | Required? |
|---|---|---|---|---|
| Google Sheets | Queue, approval, status | Google account | Free | **Yes** (or any shared table: Airtable, Excel Online) |
| Email provider with API | Sending, reply check | Zoho Mail / Gmail / Outlook | Zoho Mail has a free tier; custom domain recommended | **Yes** |
| Clay | Search, enrichment waterfall, agents, history store (Audiences; optional) | Clay account | Paid, credit-based. Roughly 10–12 credits per fully researched record in testing; measure your own on the first 10-row run. Search may be capped at 50 results per search. Runs are sized by `tools/run_size.py`. | Optional |
| Make | Weekday scheduler, router, sending | Make account | Free plan: 2 active scenarios, 1,000 operations a month. Enough for about 15 sends a day. | Optional |
| CRM (optional) | Interested investors from positive replies | HubSpot / Attio / Pipedrive | HubSpot has a free CRM tier | Optional |
| AI model for replies (optional) | Classify replies | Make AI Tools, Anthropic or OpenAI | Usage-based, cents per reply | Optional |
| AI coding agent (e.g. Claude Code) | Builds and maintains everything through CLIs and APIs | Subscription | Paid | Optional |

## Detecting what's available

Run these checks before setup. Each one maps to a fallback.

| Check | How | If it fails |
|---|---|---|
| Clay CLI signed in | `clay whoami` returns your workspace | Use the manual research fallback |
| Clay search plan limit | Create a search with `limit 100`; a `quota_exceeded` per-request error means the cap is 50 | Keep `max_per_search = 50` in `pipeline.toml` |
| Clay search exclusions | Query using `exclude_people_identifiers`; a plan error means it's not available | Rely on the in-workflow dedupe (default) |
| Clay Google connection | Clay → Settings → Connections shows Google | Export new rows from Clay as CSV and paste them in weekly |
| Make connection health | Make → Connections → "Verify" on Google and mail | Re-authorise; a 403 means re-authorise the whole connection |
| Mail API path | `GET /accounts/{id}/messages/view?limit=1` returns 200 | For Zoho, drop any `/api/` prefix when using Make's "Make an API call" |

## Fallbacks

| Missing | Do this instead | Trade-off |
|---|---|---|
| Clay | Export a list from LinkedIn Sales Navigator or Apollo to CSV. Run `prompts/research.md`, `signals.md`, `write-sequence.md` and `review-opener.md` in any LLM. Paste into the Sheet as `Needs review`. | Manual, roughly 3–5 minutes a prospect |
| Clay email waterfall | Hunter, Apollo or a manual check of the firm site. Only use addresses you have a lawful basis to email. | Lower hit rate |
| Clay email validation | A standalone verifier (for example ZeroBounce, NeverBounce or Hunter's verifier) | Extra account; small per-check cost |
| Make | Google Sheets mail merge add-on, or a small Apps Script on a daily time trigger that reads `Ready` rows | No reply check unless you script it |
| Zoho | Gmail (Make has a native module) or Outlook | Swap the send and "list messages" modules |
| Reviewer agent | Use the checklist in `prompts/review-opener.md` by hand | Slower but just as safe |
| CRM | A `Pipeline` tab in the Sheet (`[crm] provider = "sheet"`) | No pipeline views or reminders |
| AI step for replies | A dropdown on AA (Reply type) that you fill in | Manual, but the CRM write still follows the same rules |
| Clay Audiences | A `Seen` tab in the Sheet as the history store ([sheet.md](sheet.md#seen-tab-optional-instead-of-clay-audiences)) | Keeps the outcome, not the full research |
