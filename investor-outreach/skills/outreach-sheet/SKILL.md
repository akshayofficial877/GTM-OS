---
name: outreach-sheet
description: Create or repair the Google Sheet that sits between research and sending in the investor-outreach toolkit, and wire the research side's append-row step. Use when setting up the Sheet, when emails render wrongly, or when rows are duplicated or missing.
---
# Outreach Sheet

The contract is in `TOOLKIT/docs/sheet.md`. Follow it exactly. The sender depends on the column letters.

## Build

1. Create `Investors` and `Templates` tabs. Paste the header from `TOOLKIT/config/sheet-schema.csv` into `Investors!A1`.
2. Add the Status dropdown on column A.
3. Replace R1–U1 with the header formulas from `docs/sheet.md`. Add the Dashboard tab and the Next round tab (the warm pipeline of "come back later" replies).
4. Paste subject and emails from `TOOLKIT/build/templates.md` into `Templates!B2:B5`, and the B9 formula.
5. Check: add a fake row with first name `Test`, email `test@example.com` and opener `Hello.`. S2 must show Email 1 with both filled in. Then delete the row.

## Wire the research side's append (Clay)

After the reviewer and the email waterfall:

0. **Verify the email** after the waterfall: use an email-validation action (Clay has several), mapped to `email_check` as `valid`, `catch-all`, `unknown` or `invalid`. Invalid addresses never reach the Sheet.
1. A code node with `TOOLKIT/code/prepare_sheet_row.py`. Inputs: best_email, work_email, email_check, fit, full_name, first_name, title, firm, city, country, tax_relief, linkedin, signal, signal_date, signal_url, opener (**from the reviewer**), review_note.
2. A conditional: `qualifies` is true.
3. Sheets "lookup row", by column `Email`, value = `email`.
4. A code node with `TOOLKIT/code/not_in_sheet.py` (inputs `email` and the lookup result), then a conditional on `not_in_sheet`.
5. Sheets "add row" into `Investors`. Map columns A–Q from the `row` output, and AD from `email_check`.

**If `[history] store = "seen_tab"`:** create a `Seen` tab with headers `LinkedIn, Full name, Fit, Outcome, Processed at`. Straight after the `prepare_sheet_row` node and **before** the `qualifies` gate, add a Sheets "add row" into `Seen` from `seen_row`, plus today's date. That way every researched person is remembered, including poor fits.

**Human review point:** this is the approval gate. Tell the user to check the signal URL and the opener, then set `Ready`.

**Known issue:** Clay's Google connection may only see files the user picked. If the Sheet isn't listed, ask the user to pick it in Clay's UI. Don't work around it.

**Rule:** the research side only appends. It never edits or deletes a row.
