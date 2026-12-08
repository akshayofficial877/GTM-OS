# Deliverability: before the first real send

Most failures in cold outreach aren't bad copy. They're emails that never reach the inbox. Tick every item before you switch the sender on.

## 1. Authenticate the sending domain

| Record | What it does | Check |
|---|---|---|
| SPF | Lists the servers allowed to send for your domain | Your mail provider's setup page shows it as verified |
| DKIM | Signs each email so it can't be forged | Verified in your mail provider |
| DMARC | Tells receivers what to do with failures | A `_dmarc` TXT record exists. Start with `p=none` and a reporting address. |

Send a test to a Gmail address, open it, choose **Show original**, and confirm SPF, DKIM and DMARC all say `PASS`.

## 2. Protect your main domain

If the company's main domain matters (customers, investors you already know), send cold outreach from a **separate domain** (for example `getacme.com` instead of `acme.com`), set it up with the same records, and point its website at your main site. Investor outreach at the volumes here is usually fine from the main domain, but it's your reputation at stake.

## 3. Warm up the mailbox

| Mailbox age | `batch_size` (new emails a day) |
|---|---|
| New (under 2 weeks of normal use) | Don't send cold email yet. Use it normally first. |
| 2–4 weeks | 5–10 |
| Over a month, healthy | 15 (the default) to 30 |

Stay at or below 30 new cold emails a day per mailbox. Follow-ups count towards what receivers see.

## 4. Keep each email clean

- Plain text. No images, no attachments, **no links in Email 1**, and no open or click tracking.
- A real name and signature. A reply-to address you read.
- The opt-out line stays in Email 1.
- Follow-ups go in the same thread (see `skills/outreach-send`). Never add a fake "Re:".

## 5. Keep the list clean

- Every address is checked before it reaches the Sheet. Invalid ones are dropped. Be cautious approving `catch-all` or `unknown`.
- Bounces are marked `Bounced` automatically and never emailed again.
- **Stop rules:** pause the sender if the bounce rate goes above 3%, or if anyone reports spam. Find the cause before you restart. The Dashboard tab in the Sheet shows both rates.

## 6. Check after the first week

- Reply rate under 5% after 50 sends: check the opener quality and the targeting before sending more.
- Replies saying they found you in spam: stop, re-check section 1, and lower `batch_size`.
