# Limitations and compliance

## Known limits

| Limit | Impact | Mitigation |
|---|---|---|
| Search returns at most 50 people per search (plan-dependent) | After the first run, the weekly search mostly returns people already processed | Rotate or widen the query; the dedupe keeps costs at zero for repeats |
| Search exclusions are plan-gated | Can't exclude known people at search time | Dedupe in the workflow (default) |
| Reply check matches the exact sender address (comma-wrapped list, so no partial matches) | A reply from a different address (an assistant, a personal account) is missed | Check the inbox yourself; mark `Replied` by hand |
| Reply check reads the last 100 inbox messages | High-volume inboxes can push a reply out of the window between runs | Run daily; raise the limit or filter by date |
| Scheduler timezone offset | A fixed offset drifts by an hour when the clocks change | Re-check in March and October, or use the recipients' timezone |
| Agents can be wrong | A wrong person, a stale signal or a misread deal | Human approval step; `sources` and `signal_url` on every row |
| Bounce detection reads mailer-daemon messages | A provider that reports bounces another way (or silently drops mail) isn't caught | Watch the Dashboard bounce rate; mark `Bounced` by hand |
| Threading needs reply-to-message support in your mail module | Without it, follow-ups arrive as separate emails with the same subject | Use Zoho's reply API or Gmail's `threadId`; otherwise accept separate emails |
| Catch-all domains can't be verified | `catch-all` addresses may still bounce | Approve them with care; watch the bounce rate |
| Free Make plan: 1,000 operations a month | Roughly 15 new sends a day plus follow-ups and reply checks | Lower the batch size or upgrade |
| A same-name person can slip through | Early dedupe misses a different LinkedIn URL | Late dedupe on email |
| A positive reply isn't a meeting | Reply and positive rates overstate real pipeline | Track `Meeting` yourself; the Dashboard shows the meeting rate |
| The reply classifier can mislabel | An interested reply waits for you, or a neutral one is mislabelled | Only Positive + High confidence is written automatically; negatives are never written; uncertain replies stay `Replied` for you |

## Compliance (UK/EU, not legal advice)

- **Work addresses (B2B):** under UK PECR you can usually email corporate subscribers with relevant offers. You still need a legitimate-interest basis under UK GDPR, a clear sender identity and an easy opt-out.
- **Personal addresses** (individual angels using gmail and similar): PECR treats these as individual subscribers. Unsolicited marketing generally needs consent. Investor outreach is a grey area. Treat these rows with more care, keep volumes low and honour any opt-out at once.
- Every Email 1 includes the line: "If it's not a fit, just say and I won't follow up." Change the row to `Do not send` the moment someone asks.
- Keep the Sheet, Clay Audiences and your CRM private. They hold personal data.
- If an AI step reads replies, the reply text goes to that provider. Only write the summary, never the full reply, to the CRM.
- A "please stop" reply is classified Negative, so the row becomes `Not interested` and is never emailed again.
- Delete records you no longer have a reason to keep.

## What this repo does not include

- Any real prospect data, sheet IDs, workspace IDs, scenario IDs or credentials.
- A hosted service. You run it in your own accounts.
- Clay workflow or Make blueprint exports. Both contain account-specific IDs. The setup steps rebuild them.
