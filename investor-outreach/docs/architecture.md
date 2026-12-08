# Architecture

## Design principles

1. **A shared Sheet is the contract.** The research half writes rows. The send half reads them. Neither knows the other exists. You can replace Clay with a script, or Make with a mail merge, and the other side keeps working.
2. **Status is the state machine.** One column drives everything:

   ```
   Needs review ──(human)──▶ Ready ──▶ Sent 1 ──▶ Sent 2 ──▶ Sent 3
        │                      │          │          │
        └──▶ Do not send       ├──────────┴──────────┴──▶ Bounced   (set by the bounce check, never emailed again)
                               └──────────┴──────────┴──▶ Replied   (set by the reply check)
                                                              │  AI reads the reply
                                                              ├──▶ Interested      → written to the CRM ──(you)──▶ Meeting
                                                              ├──▶ Not interested  → never written
                                                              ├──▶ Later           → "come back at seed": dated, kept as next round's warm pipeline
                                                              ├──▶ back to Sent N  → out of office, sequence carries on
                                                              └──  stays Replied   → you read it
   ```

   Make only acts on `Ready`, `Sent 1` and `Sent 2`. Anything else is ignored, so a human can stop any row by changing one cell.
3. **Dedupe twice.** Early, before paid research, by LinkedIn handle. Late, before writing to the Sheet, by email address. Early saves credits. Late protects the inbox.
4. **Two agents, not one.** A writer drafts from research. A separate reviewer, with no web access, can only use the evidence it's handed. This catches invented facts and AI-sounding phrasing better than one longer prompt does.
5. **Fail closed.** No email, a poor fit, an unknown status or an empty batch all mean "do nothing", never "send anyway".

## Components

| Component | Role | Runs | Writes to |
|---|---|---|---|
| Scheduled search | Finds candidates for the ICP | Weekly (Monday 08:00, recipient timezone) | Workflow run |
| Early dedupe | Known list + history lookup by LinkedIn handle | Each candidate | — |
| Research agent | Firm, stage, sector, tax relief, deals, fit score + reason | Each new candidate | History store |
| Early fit gate | `fit_gate.py`: only Strong or Possible continue | Each researched candidate | History store (poor fits) |
| Signal agent | One recent public signal (post, interview, deal) | Each new candidate | History store |
| Writer agent | Draft opener | Each new candidate | History store |
| Reviewer agent | Fact-check + humanise the opener | Each new candidate | History store |
| Email waterfall + check | Work email (needs firm domain), then personal, then verified; invalid addresses are dropped | Each new candidate | History store |
| Sheet prep (code) | Flatten to one row, decide `qualifies` | Each new candidate | — |
| Late dedupe | Look up email in the Sheet | Qualifying candidates | — |
| Add row | Append as `Needs review` | New, qualifying candidates | Sheet |
| Sender | Reply and bounce check, then Email 2 and Email 3 (threaded under Email 1), then Email 1 (up to `batch_size`) | Weekdays 09:00 recipient time | Mailbox, Sheet |
| Reply classifier + CRM sync | Label each reply; write clear positives to the CRM | After each reply match | Sheet, CRM |

**History store:** the pipeline needs a memory of everyone it has researched, including people who never reach the Sheet, so the early dedupe works across weeks. By default that's Clay Audiences, which keeps the full research record. Alternatively it's a `Seen` tab in the Sheet, which keeps the LinkedIn, name, fit and outcome only (see [sheet.md](sheet.md#seen-tab-optional-instead-of-clay-audiences)). Neither is a sales CRM. Once investors reply, the optional CRM sync (`skills/outreach-crm-sync`) adds only the clearly interested ones to HubSpot, Attio, Pipedrive or a Pipeline tab.

## Why the sender runs routes in this order

1. **Reply check first.** Anyone who replied since the last run is marked `Replied` before any follow-up goes out.
2. **Follow-ups before new sends.** People already in the sequence get their next step on time, even if the daily cap is hit.
3. **New batch last**, capped (15 a day by default) to protect sender reputation.

## Timezones

The scheduler's timezone might not match the recipients'. For example, a scheduler running in IST that should send at 09:00 UK time needs 14:30 IST in winter and 13:30 IST in summer. That offset changes when the clocks change. Either re-check it twice a year or set the scheduler's own timezone to the recipients'.
