# LinkedIn Outbound

Account-first LinkedIn prospecting that a person sends by hand, from their own account, within LinkedIn's rules.

**profile check → accounts, then people → a sourced reason → capped daily list → draft → lint → a person sends → track → learn weekly**

- **Fewer, better people.** Target accounts first, one to three people each, ranked by tier and how fresh their signal is.
- **A reason with a source.** Every personal line points to where it came from (their post, a press release, a careers page). No source, no personal line.
- **No pitch in the first touch.** Connection notes stay short, with no link and no offer. Follow-ups give something useful first.
- **A daily list with caps.** 15 invites a day, 80 a week and 2 people per account a day by default, with a 90-day cooldown and the exclusion list applied.
- **A linter for drafts.** Flags notes that are too long, pitch, include a link, use stock phrases, claim a conversation that never happened, or lack a source.
- **No automation on LinkedIn.** Nothing here logs in, scrapes, visits profiles or sends. A person reviews and sends every message.

> Please read the [Disclaimer](#disclaimer) before using this with real people.

## Try it in two minutes

Python 3, standard library only, no network access.

```bash
bash linkedin-outbound/examples/run-example.sh
```

It builds today's list from 12 made-up prospects (showing who was skipped and why), lints four drafts (two fail on purpose) and prints weekly acceptance and reply stats.

## Use it for your team

1. Export prospects from Sales Navigator, your CRM or a licensed data provider into the columns in `skills/linkedin-outbound/templates/prospects.csv`.
2. Build the list and draft:

```bash
L=linkedin-outbound/skills/linkedin-outbound/scripts/li_queue.py
python3 $L queue prospects.csv --tracker tracker.csv --out queue.csv
python3 $L lint  drafts.csv           # exits 2 while any draft needs changes
python3 $L stats tracker.csv          # weekly
```

3. The sender reviews, edits and sends each message by hand, then logs it in `tracker.csv`.

Or install the skill and ask your agent: *"Set up a LinkedIn outbound play for our tier 1 accounts."* See [skills/README.md](skills/README.md). Works best with the [company-brain](../company-brain/) module, which supplies your ICP, buyers' own words, approved claims and exclusions.

## Automations

A daily run that builds the list, drafts and lints notes, and hands the sender one checklist, plus weekly stats and a reply sorter. Only the send stays manual. Runs from cron, GitHub Actions, n8n, Make, Zapier or a scheduled agent task, and posts only to your own Slack. See [automations/README.md](automations/README.md).

## Disclaimer

Provided as is under GPL-3.0, with no warranty. All example people and companies are made up. LinkedIn's User Agreement prohibits bots, scraping and tools that automate activity on the site; this module is built for manual sending and does none of those things, but you are responsible for how you use LinkedIn and for its current limits, which vary by account. You are also responsible for data-protection law where your prospects live (for example GDPR in the EU and UK). AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by LinkedIn or any other vendor.
