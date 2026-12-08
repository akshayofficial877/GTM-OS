---
name: outreach-find-prospects
description: Define, validate and schedule the weekly investor search, plus the early dedupe that stops paying twice for the same person. Use when setting the ICP, widening a search that has run dry, or when known people are being researched again.
---
# Find prospects

**Input:** `[icp]` and `[search]` in `TOOLKIT/config/pipeline.toml`. **Output:** one workflow run per new candidate.

1. Check `clay whoami`. If Clay isn't available, use the CSV fallback in `docs/integrations.md` (export from any prospect database, then continue with `outreach-research`).
2. Validate the query against Clay's search reference before saving. Never invent field names or enum values. Show the user the query in plain words, with the expected volume, and get a yes.
3. **Set `limit` from "Run size and credits" in the `investor-outreach` skill:** 10 on the first run, at most 20 on a free or trial plan, and on a paid plan the number the user chose after a credit heads-up. A per-request quota error means lower the limit, not retry.
4. Wire: a scheduled "Find people" trigger (weekly, `search.timezone`, skip-while-running on), then the history lookup, then a code node with `TOOLKIT/code/already_processed.py` (wire the lookup result to `history_lookup`), then a conditional on `is_new`. The history lookup depends on `[history] store`:
   - `audiences`: "Lookup in Audiences" by LinkedIn URL.
   - `seen_tab`: Sheets "lookup row" in the `Seen` tab by LinkedIn.
5. To block people, put their LinkedIn handles into `KNOWN` in that code node (in the user's workspace only; never commit them), or with the Seen tab add a row with Outcome `Do not contact`.
6. **Turn the schedule off while editing.** Saving a workflow with an active schedule can publish it immediately.

**Errors:**
- 0 new people for 2+ weeks: the query is exhausted. Propose a wider title list or new keywords.
- Exclusion functions rejected by the plan: expected. The dedupe node handles it.
