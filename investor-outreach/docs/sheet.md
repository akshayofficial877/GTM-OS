# The Sheet: the contract between research and sending

One spreadsheet, two tabs: `Investors` and `Templates`, plus a `Dashboard` tab, a `Next round` tab (your warm pipeline) and an optional `Seen` tab (see below). The research side appends rows to A–Q. Formulas fill R–U. The sender reads R–U and writes V–Y and the status in A. Nobody else writes to the sheet except you.

## Investors tab

| Col | Header | Written by | Notes |
|---|---|---|---|
| A | Status | Research side (`Needs review`), **you** (`Ready`, `Do not send`, `Interested`), sender (`Sent 1/2/3`, `Replied`, `Interested`, `Not interested`) | Dropdown: `Needs review, Ready, Sent 1, Sent 2, Sent 3, Replied, Interested, Meeting, Later, Not interested, Bounced, Do not send, No email`. `Later` = asked to reconnect later (set by the reply router). `Meeting` = a call is booked (set by **you**) |
| B | First name | Research side | Used as `{first}` |
| C | Full name | Research side | |
| D | Email | Research side | Dedupe key |
| E | Email type | Research side | `Work` or `Personal` |
| F–I | Title, Firm, City, Country | Research side | |
| J | Fit | Research side | `Strong` or `Possible`. Poor fits are stopped by the early fit gate and never reach the sheet |
| K | Tax relief | Research side | Optional |
| L | LinkedIn | Research side | |
| M–O | Signal, Signal date, Signal URL | Research side | Check O before approving |
| P | Opener | Research side (reviewer output) | Edit freely before approving. Used as `{opener}` |
| Q | Review note | Research side | What the reviewer changed |
| R | Subject | Formula | |
| S–U | Email 1, Email 2, Email 3 | Formula | Templates with `{first}` and `{opener}` filled |
| V–X | Email 1/2/3 sent at | Sender | `YYYY-MM-DD HH:mm` |
| Y | Replied at | Sender | |
| Z | Notes | You | |
| AA | Reply type | Reply classifier (or you) | `Positive`, `Not now`, `Negative`, `Neutral` or `Out of office` |
| AB | Reply summary | Reply classifier | One sentence |
| AC | CRM synced at | CRM sync | Set once, so nobody is written to the CRM twice |
| AD | Email check | Research side (`email_check` output) | `valid`, `catch-all` or `unknown`. Invalid addresses never reach the sheet. Think twice before approving `catch-all` or `unknown`. |
| AE | Email 1 message ID | Sender | Saved when Email 1 is sent, so follow-ups are sent as real replies in the same thread |
| AF | Later at | Reply router | Date the "come back later" reply arrived (`YYYY-MM-DD`). Set only when Status becomes `Later` |
| AG | Reconnect when | Reply classifier (`reconnect_when`) or you | Their condition, in their words: "At seed round", "After first revenue", "Q3" |

`code/prepare_sheet_row.py` returns a `row` list in exactly the order A–Q, so the add-row step can map columns by position.

### Header formulas

Put these in row 1, replacing the header text. They fill every new row automatically, and nobody can break them by pasting over a row.

```
R1  ={"Subject";   ARRAYFORMULA(IF(D2:D="","",Templates!$B$2))}
S1  ={"Email 1";   ARRAYFORMULA(IF(D2:D="","",SUBSTITUTE(SUBSTITUTE(Templates!$B$3,"{first}",B2:B),"{opener}",P2:P)))}
T1  ={"Email 2";   ARRAYFORMULA(IF(D2:D="","",SUBSTITUTE(Templates!$B$4,"{first}",B2:B)))}
U1  ={"Email 3";   ARRAYFORMULA(IF(D2:D="","",SUBSTITUTE(Templates!$B$5,"{first}",B2:B)))}
```

Change a template and every unsent email updates.

## Templates tab

| Cell | Content |
|---|---|
| B2 | Subject (from `build/templates.md`) |
| B3–B5 | Emails 1–3 (from `build/templates.md`) |
| B9 | Everyone emailed so far, for the reply check, wrapped in commas so matches are exact: `=","&IFERROR(LOWER(TEXTJOIN(",",TRUE,FILTER(Investors!D2:D,ISNUMBER(SEARCH("sent",Investors!A2:A))))),"")&","` |

## Next round tab: your warm pipeline

Everyone who said "come back later" is a warm lead for your next raise: they've read your story and asked to hear more. This tab lists them, oldest first, with the date they said it and the condition they gave.

```
A1 ={"Name","Firm","Email","Later at","Reconnect when","What they said";
     IFERROR(SORT(FILTER({Investors!C2:C,Investors!G2:G,Investors!D2:D,Investors!AF2:AF,Investors!AG2:AG,Investors!AB2:AB},
     Investors!A2:A="Later"),4,TRUE),{"","","","","",""})}
```

When the next round opens:
- Write to each person **yourself**, quoting their own condition ("You asked me to come back at seed. We've now…"). Don't put them back into the automated sequence.
- Update their row's Status by hand (`Replied`, `Interested` or `Meeting`) as the conversation moves.
- Anyone who said "Later" more than 12 months ago may have changed focus. Check before writing.

If `[crm] sync_later = true`, the same people are also written to your CRM once, at `later_stage`, so the warm pipeline lives there too.

## Seen tab (optional: instead of Clay Audiences)

Use this if you'd rather not depend on Clay Audiences as the history store (`[history] store = "seen_tab"` in `pipeline.toml`). It records **everyone** the pipeline has researched, including poor fits and people with no email, so next week's search can skip them before spending credits.

| Col | Header | Written by | Notes |
|---|---|---|---|
| A | LinkedIn | Research side | The early dedupe matches on this |
| B | Full name | Research side | |
| C | Fit | Research side | Strong, Possible or Poor |
| D | Outcome | Research side, or **you** | `Qualified`, `No email`, `Poor fit` or `No opener`. Add your own rows with `Do not contact` to block someone. |
| E | Processed at | Research side | Date added |

`code/prepare_sheet_row.py` returns `seen_row` (A–D) and `outcome` for every record, whether or not it qualifies. Add that row **before** the `qualifies` gate, so poor fits are remembered too.

| | Clay Audiences (default) | Seen tab |
|---|---|---|
| Keeps | Full research for everyone | LinkedIn, name, fit and outcome only |
| Depends on | Clay | Just the Sheet |
| Extra cost | None | One more Sheet write per researched person |
| Where to block someone | `KNOWN` list in `code/already_processed.py` | A `Do not contact` row in the Seen tab, or `KNOWN` |

## Pipeline tab (optional: when `[crm] provider = "sheet"`)

Headers: `Name, Firm, Email, Stage, Summary, Next step, Date`. Only clear positive replies are appended (see `skills/outreach-crm-sync`).

## Dashboard tab (recommended)

Check it weekly. If the bounce rate goes above 3%, or the reply rate stays under 5% after 50 sends, pause and fix the list or the copy before you send more.

```
A1 Emailed            B1 =COUNTA(FILTER(Investors!V2:V,Investors!V2:V<>""))
A2 Replied (any)      B2 =COUNTA(FILTER(Investors!Y2:Y,Investors!Y2:Y<>""))
A3 Reply rate         B3 =IFERROR(B2/B1,0)
A4 Positive replies   B4 =COUNTIF(Investors!AA2:AA,"Positive")
A5 Positive rate      B5 =IFERROR(B4/B1,0)
A6 Bounced            B6 =COUNTIF(Investors!A2:A,"Bounced")
A7 Bounce rate        B7 =IFERROR(B6/B1,0)
A8 Awaiting approval  B8 =COUNTIF(Investors!A2:A,"Needs review")
A9 Meetings booked    B9 =COUNTIF(Investors!A2:A,"Meeting")
A10 Meeting rate      B10 =IFERROR(B9/B1,0)
A11 Reconnect later   B11 =COUNTIF(Investors!A2:A,"Later")
```

## What the sender picks each run

| Route | Rows | Condition |
|---|---|---|
| Email 1 | Status = `Ready` | First `batch_size` rows, top to bottom |
| Email 2 | Status = `Sent 1` | `Email 1 sent at` + `email_2_after_days` ≤ now. Sent as a reply to AE |
| Email 3 | Status = `Sent 2` | `Email 2 sent at` + `email_3_after_days` ≤ now. Sent as a reply to AE |

The order is approval order, so move a row up to send it sooner. Rows marked `Replied`, `Interested`, `Meeting`, `Later`, `Not interested` or `Bounced` are never emailed again.
