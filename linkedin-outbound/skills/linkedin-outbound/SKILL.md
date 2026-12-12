---
name: linkedin-outbound
description: Account-first LinkedIn outbound that a person sends by hand. Picks accounts and people from signals, builds a capped daily list, drafts connection notes and follow-ups that don't pitch too early, lints them, and tracks acceptance and replies. Use when the user wants LinkedIn prospecting, connection requests, LinkedIn messages or sequences, social selling, Sales Navigator lists or a LinkedIn play.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# LinkedIn outbound

LinkedIn works when it reads like one professional noticing another for a real reason. It fails when it reads like a sequence. This skill picks fewer, better people, gives each a reason grounded in a source, keeps the first touch free of a pitch, and leaves every send to a person in their own account.

## Before you start
Ask, in one short message, only what you can't find yourself:
1. What you sell and to whom (or read the company brain: `context/icp.md`, `personas.md`, `buyer-words.md`, `approved-claims.md`, `proof.md`, `exclusions.md`, `rules.md`, if the `company-brain` module is set up).
2. Who sends: which people's profiles, and how much time each has per day (about 20 minutes covers 10 to 15 people).
3. Where prospects come from: a Sales Navigator list, a CRM view, an enrichment table or a CSV. Which tools are connected and tested, and which are only named.
4. What counts as a win: accepted invite, reply, meeting, or pipeline.

## Steps
1. **Profiles first.** Check each sender's headline, about section and featured items against `references/playbook.md` (profile check). A stranger reads the profile before accepting.
2. **Accounts, then people.** Start from target accounts (tier 1 to 3), then pick one to three people per account by role. Remove anyone on the exclusion list, current customers, open opportunities owned by someone else, and anyone contacted in the last 90 days.
3. **A reason with a source.** For each person, record one signal (role change, hiring for a related team, a post they wrote, a company announcement, an event) with where it came from and the date. No source, no personal line.
4. **Build today's list.** `python3 scripts/li_queue.py queue prospects.csv --tracker tracker.csv --out outputs/queue.csv`. It ranks by tier and signal freshness, caps the day and the week, limits people per account, and skips anyone pending, excluded or recently contacted.
5. **Draft.** For each person, a connection note and two follow-ups using `references/messages.md`. Use buyers' own words from the brain; use only approved claims and sourced proof.
6. **Lint.** `python3 scripts/li_queue.py lint outputs/drafts.csv`. Fix every failure (length, pitch in a note, a link in a note, stock phrases, invented familiarity, no source).
7. **Hand over for sending.** `python3 scripts/li_queue.py handoff outputs/queue.csv outputs/drafts.csv --out outputs/handoff.md` gives the sender one checklist. They review, edit and send each one by hand, then log it with `li_queue.py log tracker.csv <id> invite`.
8. **Learn weekly.** `python3 scripts/li_queue.py stats tracker.csv`. Below 25% acceptance, fix targeting or the note before sending more. Move positive replies to the CRM only after the person approves the write. Turn corrections into rules in the brain.

## Rules that keep the account safe
- **A person sends, from their own account.** No tools that log in as them, auto-send invites or messages, auto-visit profiles, or scrape LinkedIn. These break LinkedIn's User Agreement and can get the account restricted.
- **Stay well under limits.** Defaults: 15 invites a day, 80 a week, 2 people per account a day. LinkedIn's own limits vary by account and change, so treat these as a ceiling to tune down, not a target.
- **Withdraw invites that sit unanswered for about 3 weeks**, so pending invites don't pile up.
- **No surveillance lines.** Never "I saw you viewed my profile" or "I saw you liked…". Reference only what they chose to publish or what is public about the company.
- **Respect a no.** "Not interested" or no reply after the second follow-up ends the sequence, and the person goes on the exclusion list with a date.
- Data about people comes from sources allowed to provide it (your CRM, Sales Navigator, a licensed data provider). Keep only what the play needs, and follow the data-protection law where they live.

## Automations
The module's `automations/` folder (next to `skills/` in GTM-OS) runs everything up to the send: `daily.sh` (capped list, drafts from an optional headless agent, lint, the sender's hand-off, invites to withdraw, a Slack summary), `weekly.sh` (stats) and `reply-prompt.md` (sorts replies and proposes CRM writes for approval). The send itself stays manual. `li_queue.py log` records each send and `li_queue.py stale` lists invites to withdraw.

## Approval gates (never skip)
Prepare fully, then stop and get explicit approval with a short summary of what will happen, to whom, how many, and how to undo it:
- sending any invite, message, InMail or comment
- bulk create, update or merge in a CRM
- turning on or triggering live webhooks or scheduled automations
- changing production routing, scoring or sequence rules

Research, lists, drafts, lint reports and stats are always fine.

## Files in this skill
- `scripts/li_queue.py`: `queue`, `lint`, `handoff`, `log`, `stale` and `stats` (Python 3, standard library, no network access).
- `references/playbook.md`: profile check, account and persona selection, signal plays, cadence, engaging before reaching out, measurement.
- `references/messages.md`: connection notes, follow-ups, replies to common answers, with good and bad examples.
- `templates/prospects.csv`, `templates/tracker.csv`, `templates/drafts.csv`: the column layouts the script reads.
