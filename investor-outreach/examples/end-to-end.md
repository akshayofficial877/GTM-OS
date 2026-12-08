# End-to-end example (fictional record)

**Input:** Jane Doe, General Partner, Example Consumer Ventures, London.

| Stage | Result |
|---|---|
| Early dedupe | Handle `jane-doe-example` not known, not in the history store, so `is_new = true` |
| Research | Firm domain `exampleconsumer.example`. Stage: pre-seed and seed. Two UK consumer-brand deals. **Fit: Strong.** |
| Signal | Oct 2026 LinkedIn post: small consumer brands should prove themselves in independent retail first |
| Writer draft | "Your recent post about independent retail really stood out, especially the point that 70% of brands that win in 2026 start in indies." |
| Reviewer | **Rewritten.** "Your October post on independent retail being the proving ground for small consumer brands is exactly the route we're taking, which is why I thought of you." Note: removed "stood out", the year and an unsupported statistic. |
| Email waterfall + check | Domain known, so a work email is found and verified. `email_type = Work`, `email_check = valid`. |
| Gate | Strong + email, so `qualifies = true` |
| Late dedupe | Not in Sheet, so add row |
| Sheet | Row appended as **Needs review**. Formulas build Subject and Emails 1–3 from the templates. |
| Human | Opens the signal URL, confirms, sets **Ready** |
| Make (next weekday 09:00) | Reply and bounce check: none. Email 1 sent as plain text. Row becomes `Sent 1` with a timestamp and the message ID in AE. |
| +4 days | Email 2 sent as a reply to Email 1 (same thread), `Sent 2` |
| Jane replies "Happy to take a look, send the deck" | Next run's reply check matches her address, so `Replied`. Email 3 never goes out. |
| Classifier | `Positive`, confidence `High`, summary "Asked for the deck", next step "Send deck" |
| Route | `route_reply` → write to the CRM. Status `Interested`, CRM synced at = now. One contact and deal created, upserted by email. |
| If she'd said "Not for us" | `Negative`, so Status `Not interested`. **Nothing written to the CRM.** |
| If she'd said "Love it, come back when you raise your seed" | `Not now`, so Status `Later`, Later at = today, Reconnect when = "At seed round". No more emails. She appears in the **Next round** tab, your warm pipeline for the seed raise. |
| If an auto-reply said "Away until Monday" | `Out of office`, so Status goes back to `Sent 2` and Email 3 still goes out on time. |
| If the address had bounced | The mailer-daemon message marks the row `Bounced`. Never emailed again. |
| You | Send her the deck yourself. When the call is booked, set `Meeting` |

## Testing it yourself

1. Add a row with **your own** email, status `Ready`, at the top of the sheet.
2. Run the sender once manually. You should receive Email 1 and the row should become `Sent 1`.
3. Reply. Run again. The row should become `Replied`.
4. Delete the test row.
