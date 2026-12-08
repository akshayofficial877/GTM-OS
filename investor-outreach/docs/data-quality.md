# Data quality

## Identity resolution

| Entity | Primary key | Normalisation | Secondary keys |
|---|---|---|---|
| Person (before email is known) | LinkedIn handle | lower-case, strip trailing `/`, take the part after `/in/` | full name + firm |
| Person (after email is known) | email address | lower-case, trim | LinkedIn handle |
| Firm | domain | lower-case, strip `www.` and the path | firm name |

Why two keys: the person is first known from search, with LinkedIn but no email. They only get an email much later. The LinkedIn handle is stable across weeks. The email is what the mailbox and the Sheet care about.

**Known gotcha:** the same person can appear with two LinkedIn URLs (vanity handle vs numeric ID). The early dedupe misses this and the late, email-based dedupe catches it.

## Deduplication rules

1. **Early (before spend):** skip if the handle is in the `KNOWN` list in `code/already_processed.py` (people already processed or rejected), or if the history store (Clay Audiences or the Seen tab) already contains `/in/<handle>`.
2. **Late (before the Sheet):** skip if the email is already anywhere in the Sheet. A substring match over the lookup result is used on purpose. It's tolerant of column order and formatting.
3. **Sheet hygiene:** before the first send, clean the candidate list by:
   - merging rows on email, then LinkedIn;
   - keeping the row with the most filled fields;
   - standardising name case, city and country spelling, and fit labels.

## Conflict handling

| Conflict | Rule |
|---|---|
| Work and personal email both found | Use work email. Record `email_type`. |
| Two research runs disagree on fit | Keep the most recent run. With Audiences the older one stays in its history; the Seen tab keeps the first outcome only |
| Sheet row edited by a human and the pipeline has newer data | **Human wins.** The pipeline only appends new rows; it never overwrites an existing row. |
| Status set by a human (for example `Do not send`) | Never changed by the pipeline. Make only moves rows forward from `Ready`, `Sent 1` and `Sent 2`, plus `Replied`. |

## Safe updates

- **Append only** from the research side. The research side never edits or deletes a Sheet row.
- **Write-back is narrow.** The sender writes only:
  - the status;
  - the timestamp of the step it just did;
  - `Replied` with the reply time.
- **Formulas live in header cells** (ARRAYFORMULA in row 1). New rows fill themselves and nobody can break a formula by pasting over a row.
- **Test with your own address first.** Put a row with your own email at the top as `Ready` and run once.
- **Reversible:** keep a CSV export of the Sheet before any bulk change.
