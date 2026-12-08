---
name: investor-outreach
description: Set up, run or troubleshoot a human-in-the-loop investor outreach pipeline for an early-stage start-up (find investors, research, write, AI review, approve, send, stop on reply). Use when a founder wants to reach investors, build or change the outreach pipeline, or asks why it isn't sending, finding or replying as expected.
---
# Investor outreach (entry point)

This skill drives the GTM-OS `investor-outreach` toolkit. Find the toolkit folder first: look for `investor-outreach/config/pipeline.example.toml` in the workspace. If it's not there, ask the user to clone `https://github.com/akshayofficial877/GTM-OS` and stop. Below, `TOOLKIT` means that folder.

## Rules that apply at every stage

1. **Nothing is sent without approval.** New rows always enter the Sheet as `Needs review`. Never switch on a sender, run a send, or change a row to `Ready` unless the user explicitly says so for that action.
2. **Size every Clay run before spending.** Follow "Run size and credits" below for every run, including tests and weekly runs after a change.
3. **Never put real contact data in the repo.** It lives in the user's Sheet and Clay workspace only.
4. **Test on one row to the user's own address** before anything reaches a real person.

## Order of work

| Step | Skill | Done when |
|---|---|---|
| 1. Config | this skill | `TOOLKIT/config/pipeline.toml` is filled in, `python tools/render.py` exits 0, and the Clay plan (free or paid) is known |
| 2. Sheet | `outreach-sheet` | The Sheet matches `docs/sheet.md`, with the templates pasted |
| 3. Find | `outreach-find-prospects` | The search query is validated and the early dedupe is wired |
| 4. Research | `outreach-research` | Research and signal agents have been tested on one record |
| 5. Write and review | `outreach-write-and-review` | The reviewer's opener is wired to the Sheet row |
| 6. Queue | `outreach-sheet` | One test row arrives as `Needs review` |
| 7. Send | `outreach-send` | One test send, then reply detection, passes on the user's address |
| 8. CRM sync (optional) | `outreach-crm-sync` | Test replies: positive → one CRM record, negative → none, unclear → left for the user |

## Step 1: config

1. `cp config/pipeline.example.toml config/pipeline.toml`.
2. Interview the user for each field: company name, `about_us` (facts only), round, the ICP fields, send time and batch size. Don't invent facts or traction.
   Ask which CRM, if any, positive replies should go to (`[crm] provider`).
   Ask where to keep the history of researched people (`[history] store`): Clay Audiences (default, keeps full research) or a Seen tab in the Sheet (no Audiences dependency, keeps the outcome only).
3. Run `python tools/render.py`. If it reports unfilled tokens, fill those fields and re-run.

## Run size and credits

Do this before **every** Clay run. Never skip it because a run "looks small".

1. **Find the plan.** Ask the user, or check Clay → Settings → Plans & billing (or the CLI's credits command, if available). Treat a trial as **free**. If you're unsure, treat it as free.
2. **First run ever:** limit **10** rows, whatever the plan. It checks quality and measures the real cost per record.
3. **Free or trial plan:** limit **20** rows per run. If the user asks for more, explain the cap and run 20.
4. **Paid plan:** **ask how many rows to run.** Don't assume a number. Then give a heads-up before going further:
   - the estimated credits: rows × `credits_per_record`, using the cost measured on the first run once you have it;
   - the current balance and what's left after the run;
   - the size will be reduced if the run would leave less than `credit_reserve_pct` of the balance.
5. Run `python tools/run_size.py --plan <free|paid> [--rows N] [--balance B] [--first-run]`. Use its limit, and tell the user about any adjustment it made and why.
6. Set the search trigger's `limit` to that number. After a test, update `credits_per_record` in `pipeline.toml` with the real cost per record.
7. Get an explicit yes for the final size and estimate. Approve Clay's spend prompt only after that yes.

A weekly scheduled search runs at the size last set. If the plan or balance changes, re-run this check and update the limit.

## Tool availability

Check what the user has before building (see `TOOLKIT/docs/integrations.md`): Clay (`clay whoami`), Make, a mailbox with an API, Google Sheets. For any missing tool, use the fallback in that doc and tell the user what it costs them in time.

## Troubleshooting map

| Symptom | Look at |
|---|---|
| No new rows for weeks | `outreach-find-prospects`: the query is exhausted |
| Rows arrive with a bad opener | `outreach-write-and-review` |
| A person was emailed twice | `TOOLKIT/docs/data-quality.md` |
| Follow-ups were sent after a reply | `outreach-send`: reply check |
| "Empty recipients" error | `outreach-send`: missing recipient-exists filter |
| Interested investor missing from the CRM, or a negative one added | `outreach-crm-sync` |
