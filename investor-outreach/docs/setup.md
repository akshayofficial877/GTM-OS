# Setup

Allow about 2 hours with the paid tools, or an afternoon for the manual route. If you use Claude Code, install the skills (`skills/README.md`) and ask it to "set up investor outreach". It follows these same steps.

## 1. Config

```bash
cp config/pipeline.example.toml config/pipeline.toml   # git-ignored
# fill it in
python tools/render.py                                  # needs Python 3.11+
```

`render.py` writes your filled-in prompts to `build/prompts/` and your emails to `build/templates.md`. It fails if any field is missing.

## 2. Google Sheet

Follow [sheet.md](sheet.md): the header row, the Status dropdown, the R–U formulas, the Templates tab from `build/templates.md`, the Dashboard tab and the Next round tab.

## 3. Research half (Clay)

First choose where the pipeline remembers who it has already researched (`[history] store` in `pipeline.toml`): **Clay Audiences** (default), or a **Seen tab** in your Sheet if you'd rather not depend on Audiences. See [sheet.md](sheet.md#seen-tab-optional-instead-of-clay-audiences).


| Step | Node | Details |
|---|---|---|
| 1 | Scheduled "Find people" trigger | Query from `pipeline.toml`. **Limit from `tools/run_size.py`** (see below). Weekly, skip while runs are active. **Keep it off while building.** |
| 2 | History lookup → code `already_processed.py` → conditional `is_new` | Early dedupe, before any spend. **Audiences:** "Lookup in Audiences" by LinkedIn URL. **Seen tab:** Sheets "lookup row" in `Seen` by LinkedIn. Wire the result to `history_lookup`. |
| 3 | Agent: research | `build/prompts/research.md`, web on. Scores fit Strong / Possible / Poor with sources |
| 4 | Code `fit_gate.py` → conditional `passes` | **Early fit gate.** Poor fits stop here, before any other paid step. On the stop branch, save them to history (Audiences upsert, or Sheets "add row" to `Seen` from `seen_row`) |
| 5 | Agent: signals | `build/prompts/signals.md`, web on |
| 6 | Agent: writer | `build/prompts/write-sequence.md`, no tools |
| 7 | Agent: reviewer | `build/prompts/review-opener.md`, **web off**, `draft_opener` = writer's opener |
| 8 | Email waterfall + check | If a firm domain exists, work email; else, or if none is found, personal email. Merge into `best_email`, then **verify** it (email-validation action) into `email_check`. |
| 9 | Save to history | **Audiences:** upsert all research fields. **Seen tab:** after step 10's code, Sheets "add row" to `Seen` from `seen_row`, before the `qualifies` gate. |
| 10 | Code `prepare_sheet_row.py` → conditional `qualifies` | Uses the **reviewer's** opener. Re-checks fit, so a gate wired wrong still fails closed |
| 11 | Sheets lookup by Email → code `not_in_sheet.py` → conditional | Late dedupe |
| 12 | Sheets add row | Columns A–Q from `row` |

Test with a manual trigger on one person. The row must arrive as `Needs review`. Note the credits a **qualifying** record used and put that in `credits_per_record`. Poor fits stop after research and cost much less, so the run estimate is an upper bound.

### Run size and credits

Size every run before it spends credits:

| Situation | Run limit |
|---|---|
| First run ever | **10** |
| Free or trial plan | **20** maximum per run |
| Paid plan | **You choose.** You'll get an estimate (rows × credits per record) and the run will shrink to keep a 15% reserve of your balance |

```bash
python tools/run_size.py --plan free --first-run          # -> 10
python tools/run_size.py --plan paid --rows 40 --balance 600
```

Set the search trigger's limit to the number it prints. Re-check whenever your plan or balance changes.

## 4. Send half (Make)

**First, the sending domain:** work through [deliverability.md](deliverability.md). Skipping it is the most common way a new domain ends up in spam.


Build the scenario in [skills/outreach-send/SKILL.md](../skills/outreach-send/SKILL.md): one router, routes in this order: reply check, Email 2, Email 3, Email 1. Leave it **off**.

## 4b. Optional: positive replies to your CRM

Follow [skills/outreach-crm-sync/SKILL.md](../skills/outreach-crm-sync/SKILL.md). It adds a classifier and a router to the reply-check route. Only clear positive replies are written to the CRM, and negative replies are never written.

## 5. End-to-end test

[examples/end-to-end.md](../examples/end-to-end.md): one row to your own address, then reply and check it becomes `Replied`.

## 6. Go live

Approve the first rows (`Needs review` → `Ready`), switch the sender on, and check the Sheet and the Dashboard daily for the first week. Pause if bounces go above 3%.
