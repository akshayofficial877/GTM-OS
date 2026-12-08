# Workflow runbook

Each stage lists its input, output, what can go wrong, and where a human steps in.

## 1. Find (weekly)

- **Input:** ICP search query (title keywords, location, industry, seniority). Limit from `tools/run_size.py`: 10 on the first run, at most 20 on a free plan, and your chosen number on a paid plan (with a credit estimate first).
- **Output:** one workflow run per person.
- **Errors:** the search returns the same people every week once you've processed them all. Exclusion filters may need a higher plan, so the pipeline dedupes after the search instead (stage 2).
- **Human:** define and occasionally widen the ICP. If several weeks pass with no new rows, the query is exhausted.

## 2. Early dedupe

- **Input:** LinkedIn URL.
- **Logic:** `code/already_processed.py`. Normalise to the `/in/<handle>` slug. Skip if it's in the known or rejected list, or already in the history store (Clay Audiences or the Seen tab).
- **Output:** `is_new` true/false.
- **Why here:** research is the expensive step, so stop duplicates before it.

## 3–4. Research and signals

- **Input:** name, title, company, LinkedIn URL.
- **Output:** see [agents.md](agents.md).
- **Errors:** a wrong person with the same name. The research prompt asks for sources, and `fit_reason` must cite them.
- **Early fit gate:** `code/fit_gate.py` stops Poor fits here, before the signal, writer, reviewer and email steps. They're saved to history so they're never researched again. This is the biggest credit saving in the pipeline.
- **Rubric:** Strong = documented early-stage deals in your core sector, active in your region. Possible = adjacent focus or relevant operator background. Poor = anything else. Tune it in `prompts/research.md`.
- **Human:** spot-check `sources` on a few rows each week.

## 5–6. Write and review

- **Input:** research + signal fields.
- **Output:** the reviewed opener (plus `review` and `review_note`). The emails are built from it in the Sheet.
- **Rules:** British English, at most 35 words in the opener, one detail, no dashes, no semicolons, no year, banned-phrase list. See `prompts/review-opener.md`.

## 7. Contact waterfall

- Work email first (needs a firm domain), then a personal email if none is found.
- The address is then verified into `email_check`. `invalid` means the email is dropped, so the row never qualifies.
- `email_type` records which one was used. That matters for compliance (see [limitations.md](limitations.md)).

## 8. Gate and late dedupe

- `code/prepare_sheet_row.py` sets `qualifies` = email present AND fit is Strong or Possible AND the reviewer returned an opener.
- Look up the email in the Sheet. `code/not_in_sheet.py` returns true only if it's absent.

## 9. Queue for approval (human checkpoint)

- The row is appended with status **Needs review**.
- **Before approving, check:**
  - The opener is true. Open `signal_url`.
  - The person is the right person. Open the LinkedIn profile.
  - The fit makes sense.
  - The email domain matches the firm.
- Approve: set status to **Ready**. Reject: **Do not send**.

## 10. Send (weekdays)

Router order:

1. Reply and bounce check.
2. Email 2 to `Sent 1` rows due.
3. Email 3 to `Sent 2` rows due.
4. Email 1 to the first `Ready` rows, up to `batch_size`.

- Each send module has an "only if a recipient exists" filter, so an empty route sends nothing.
- After each send, the row's status and timestamp are written back. Email 1's message ID goes into AE.
- Emails 2 and 3 are sent as replies to that message, so each investor sees one thread. If your mail tool can't thread, the subject is reused unchanged; never a fake "Re:".
- Email 1 is plain text with no links or tracking. See [deliverability.md](deliverability.md).

## 11. Reply check

- Pull the latest inbox messages (`reply_check.inbox_window`, default 100).
- Compare sender addresses against the list of emailed addresses (a formula cell in the Templates tab).
- The match is exact: the list is wrapped in commas, so `ann@fund.com` can't match `joann@fund.com`.
- Mark matches `Replied`. Follow-ups only go to `Sent 1` and `Sent 2`, so a replied row drops out automatically.
- **Bounces:** a message from a mailer-daemon or postmaster marks the failed address's row `Bounced`. It's never emailed again.
- **Stop rule:** pause the sender if the Dashboard shows bounces above 3%, or anyone reports spam.
- **Human:** you answer replies yourself. The pipeline never replies.

## 12. Classify replies and update the CRM (optional)

- **Input:** the matched reply's text and the last email sent.
- **Logic:** the classifier labels it (`prompts/classify-reply.md`). Then `code/route_reply.py` rules apply:
  - Positive with High confidence: write to the CRM once, Status `Interested`.
  - Negative: no CRM write, Status `Not interested`.
  - Out of office: back to the previous `Sent N`, so the follow-ups carry on.
  - Not now ("come back at seed"): Status `Later`, AF Later at = today, AG Reconnect when = their condition. The sequence stops and the row joins the **Next round** tab, your warm pipeline for the next raise. CRM write only if `sync_later = true`.
  - Anything else: stays `Replied` for you to read.
- **Output:** AA Reply type, AB Reply summary, AC CRM synced at, AF/AG for `Later` rows, and the CRM record for positives.
- **Human:** read every row still marked `Replied`. Set `Interested` yourself to sync one to the CRM. When a call is actually booked, set `Meeting`.
- **Why the extra stages:** a positive reply isn't a conversation. Track `Interested` → `Meeting` separately, and keep `Later` replies as a warm list for your next round.
- **Errors:** a mislabel. Because only clear positives are automatic, the worst case is an interested investor waiting for you to read their reply.
