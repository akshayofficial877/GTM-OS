---
name: outreach-send
description: Build, test and operate the weekday sender that emails approved rows, sends follow-ups on schedule and stops when someone replies. Use when building the Make scenario (or a fallback), when sends fail, or when follow-ups go to people who already replied.
---
# Send and stop on reply

The contract: `TOOLKIT/docs/sheet.md`, section "What the sender picks each run".

## Build (Make)

One scenario, weekdays at `send.local_time` in the recipients' timezone. Convert to the scheduler's timezone and note the date the clocks next change. One router. Routes in this order:

| # | Route | Modules |
|---|---|---|
| 0 | Reply and bounce check | Get `Templates!B9` → mail "list messages" (limit `reply_check.inbox_window`) → Iterator. **Bounce branch:** if the sender is a mailer-daemon or postmaster, find the failed address in the message, search rows where Email = it, and set Status `Bounced`. **Reply branch:** filter where B9 contains `"," + lower(sender) + ","`, so the match is exact (B9 is wrapped in commas). Put this filter straight after the Iterator so non-matching messages cost no Make operations. Then search rows where Email = sender and Status starts with `Sent` (keep this Status as `previous_status`) → update row: Status `Replied`, Y = now → **hand over to `outreach-crm-sync`** (classify the reply and write positives to the CRM). |
| 1 | Email 2 | Search rows Status = `Sent 1`. Filter: `addDays(parseDate(V; "YYYY-MM-DD HH:mm"); email_2_after_days) <= now`. **Send T as a reply to message AE**, so it threads under Email 1 (Zoho: reply-to-message API; Gmail: send with `threadId` / `In-Reply-To`). If your mail tool can't reply in thread, send with subject R unchanged. Never add a fake "Re:". Then update: Status `Sent 2`, W = now |
| 2 | Email 3 | Same with `Sent 2`, W, `email_3_after_days` → send U as a reply to AE → Status `Sent 3`, X = now |
| 3 | Email 1 | Search rows Status = `Ready`, limit `batch_size` → send S with subject R as **plain text, with no links and no open tracking** → Status `Sent 1`, V = now, AE = the sent message's ID |

- Put a **"recipient exists"** filter before every send module. Otherwise an empty search still passes one empty bundle, and the send fails with "Empty recipients".
- Write timestamps as `formatDate(now; "YYYY-MM-DD HH:mm")`.
- Zoho "Make an API call": use `/accounts/{id}/messages/view`, with no `/api/` prefix.
- Make's API allows about 30 calls a minute. On "Too Many Requests", wait about 60s and retry once.

## Before the first real send

Work through `TOOLKIT/docs/deliverability.md` with the user: SPF, DKIM and DMARC pass, the mailbox has been warmed up, and `batch_size` fits the mailbox's age. Don't activate until every item is ticked.

## Test, then go live

1. Leave the scenario **off**. Add one row with the user's own email as `Ready`. Run once and check that it becomes `Sent 1` and the email arrives.
2. Wait for the follow-up day, or temporarily set `email_2_after_days = 0`. Run again and check that Email 2 arrives **in the same thread**.
3. Reply to it, run again, and check that it becomes `Replied`.
4. Add a row with a made-up address at your own domain. Run, and check the bounce marks it `Bounced`. Delete the test rows.
5. **Ask the user explicitly** before activating. Name the scenario and the number of `Ready` rows that will be emailed.

**Fallback without Make:** a Google Apps Script on a daily trigger that follows the same three route rules, or a mail-merge add-on for Email 1 only, with replies checked by hand.
