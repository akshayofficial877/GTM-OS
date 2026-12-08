# Investor Outreach Toolkit

A human-in-the-loop pipeline that helps an early-stage start-up reach the right investors:

**find → research → write → AI review → you approve → send → stop on reply → positive replies to your CRM**

Describe your company and your ideal investor in one config file. The pipeline:

- finds matching investors every week;
- researches each one;
- writes a short personal opener and has a second agent fact-check it;
- queues the result in a Google Sheet for your approval;
- sends a 3-email sequence and stops as soon as someone replies;
- reads each reply and adds only the clearly interested investors to your CRM. Negative replies are never written, and unclear ones are left for you.

> **Please read [Disclaimers](#disclaimers) before using this with real people.**

---

## Is this for you?

| Use it if | Skip it if |
|---|---|
| You're raising a pre-seed or seed round and want a short, personal list (tens of investors, not thousands) | You want mass email blasts. This is deliberately low-volume. |
| You'll check each investor before they're emailed | You want fully hands-off sending. |
| You can use Google Sheets and either the default tools or the manual fallbacks | You can't legally email your target investors where you are. See [Compliance](docs/limitations.md#compliance-ukeu-not-legal-advice). |

It also works for customer or partner outbound: change the fit rubric and the templates.

---

## How it works

```
 RESEARCH (weekly)                  GOOGLE SHEET                    SEND (weekdays, 9am)
 ┌──────────────────────┐          ┌──────────────────┐           ┌──────────────────────┐
 │ 1 Find investors     │  adds    │ Needs review     │  reads    │ 1 Check for replies  │
 │ 2 Skip known people  │ ───────▶ │   ↓ YOU approve  │ ────────▶ │ 2 Send due Email 2   │
 │ 3 Research, fit gate │  rows    │ Ready            │           │ 3 Send due Email 3   │
 │ 4 Signal, write,     │          │   ↓              │ ◀──────── │ 4 Send Email 1       │
 │   review, find email │          │ Sent 1/2/3       │  updates  │   (max N a day)      │
 └──────────────────────┘          │ Replied ─▶ AI    │  status   └──────────────────────┘
                                   │  reads reply     │
                                   │ Interested ──────┼──▶ CRM (positive replies only)
                                   │ Later            │   ("come back at seed": dated, next round's warm pipeline)
                                   │ Not interested   │   (negative: never written)
                                   └──────────────────┘
```

**Fit scoring:** the research agent rates each person Strong, Possible or Poor against your ICP, citing sources. Poor fits stop straight after research, so they never cost writing or email credits, and never reach the Sheet.

The two halves never talk to each other. They share one Google Sheet, and one **Status** column drives everything. Nothing is emailed until **you** change a row from `Needs review` to `Ready`.

Visual version: [docs/system-map.html](docs/system-map.html). Details: [docs/architecture.md](docs/architecture.md).

---

## What you need

| Need | Default | Free? | If you don't have it |
|---|---|---|---|
| Spreadsheet | Google Sheets | Yes | Required. It can also replace Clay Audiences as the record of who's been researched (a `Seen` tab) |
| Mailbox with an API | Zoho Mail (Gmail or Outlook also work) | Free tiers exist | Required |
| Python 3.11+ | For `tools/render.py` | Yes | Required |
| Finding, research and AI agents | Clay | **No:** paid credits (a trial is enough to test). Runs are capped at 10 the first time and 20 on a free plan; a paid plan asks you how many, with a credit estimate. | Run the prompts in any AI chat and paste the results into the Sheet |
| Scheduled sending | Make | Free plan covers low volume | A Google Sheets mail-merge add-on or Apps Script |
| CRM for interested investors (optional) | HubSpot (free CRM), Attio or Pipedrive | HubSpot's free tier works | A `Pipeline` tab in the Sheet, or skip it |
| AI step to read replies (optional) | Make AI Tools, Claude or OpenAI module | Usage-based | Label replies yourself with a dropdown |
| An AI coding agent | Claude Code with the `skills/` | Paid | Follow [docs/setup.md](docs/setup.md) by hand |

Costs and fallbacks in detail: [docs/integrations.md](docs/integrations.md).

---

## Get started

**Time:** about 2 hours with the default tools, or an afternoon with the manual fallbacks.

### Option A: let Claude Code set it up

```bash
git clone https://github.com/akshayofficial877/GTM-OS.git
cd GTM-OS
mkdir -p .claude/skills && cp -r investor-outreach/skills/* .claude/skills/
```

Then ask Claude Code: **"Set up investor outreach for my start-up."** It interviews you for the config, builds each part, and stops for your approval before it spends credits or sends anything.

### Option B: do it yourself (7 steps)

| # | Step | Guide | Done when |
|---|---|---|---|
| 1 | Fill in your config and render it | `cp config/pipeline.example.toml config/pipeline.toml`, edit it, then `python tools/render.py` | Render reports no missing fields |
| 2 | Create the Sheet | [docs/sheet.md](docs/sheet.md) | A dummy row shows a filled-in Email 1 |
| 3 | Build the research half | [docs/setup.md § 3](docs/setup.md#3-research-half-clay) | One test investor arrives as `Needs review` |
| 4 | Set up the sending domain | [docs/deliverability.md](docs/deliverability.md) | SPF, DKIM and DMARC show `PASS`, and the mailbox is warmed up |
| 5 | Build the send half (leave it **off**) | [skills/outreach-send/SKILL.md](skills/outreach-send/SKILL.md) | The scenario is built |
| 6 | Test on yourself, then go live | [examples/end-to-end.md](examples/end-to-end.md) | Your test row goes `Sent 1`, Email 2 lands in the same thread, then `Replied` |
| 7 | Optional: send positive replies to your CRM | [skills/outreach-crm-sync/SKILL.md](skills/outreach-crm-sync/SKILL.md) | A "yes" reply creates one CRM record; a "no" creates none |

After that, your weekly routine is: open the Sheet, check each `Needs review` row, set it to `Ready` or `Do not send`, and answer replies yourself. Rows left as `Replied` are the ones the AI wasn't sure about, so read those first. "Come back later" replies are dated and collected in the **Next round** tab, your warm pipeline for the next raise. When a call is booked, set the row to `Meeting`, so the Dashboard shows real conversations, not just positive replies. Glance at the Dashboard tab: pause the sender if bounces go above 3%.

---

## Make it yours

| To change | Edit | Then |
|---|---|---|
| Who it targets | `[icp]` and `[search]` in `pipeline.toml` | Re-render; update the search and research agent |
| What you say about your company | `[company]` in `pipeline.toml` | Re-render; paste `build/templates.md` into the Templates tab |
| Tone and banned phrases | `prompts/review-opener.md` | Re-render; update the reviewer agent |
| Volume and timing | `[send]` in `pipeline.toml` | Update the sender's limit and schedule |
| Where interested investors go | `[crm]` in `pipeline.toml` | Update the CRM module in the reply route |

---

## What's in this folder

```
README.md                you are here
docs/
  setup.md               step-by-step build
  sheet.md               the Sheet: columns, formulas, optional Seen tab, what gets sent when
  architecture.md        design principles and components
  agents.md              the AI agents (four core, one optional for replies), handoffs, failure handling
  workflow.md            runbook for each stage, including the human checks
  data-quality.md        deduplication, conflicts, safe updates
  integrations.md        tool costs, availability checks, fallbacks
  limitations.md         known limits and compliance notes
  deliverability.md      SPF/DKIM/DMARC, warm-up, list hygiene, stop rules
  system-map.html        one-page visual
skills/                  Claude Code skills; start with investor-outreach/
prompts/                 the five agent prompts (filled in by render.py)
config/                  example config, Sheet header, email templates
tools/render.py          fills prompts and templates from your config into build/
tools/run_size.py        sizes each Clay run (first run 10, free plan 20, paid plan: you choose) with a credit estimate
code/                    small Python steps used in the workflow, plus tests
                         (route_reply.py: what happens after a reply; CRM write only for clear positives)
examples/                fictional sample data and an end-to-end walkthrough
```

---

## Disclaimers

**Project status.**
- The pipeline design (research → Sheet approval → weekday sending with a reply check) has run on real accounts.
- The generic version in this repo hasn't yet been rebuilt from scratch. That covers the config, the render tool, the Sheet formulas in `docs/sheet.md` and the follow-up timing rules.
- The code steps and the render tool are covered by unit tests (`python -m unittest discover -s code`).
- Expect to adjust details for your accounts, and please open an issue if a step doesn't work as written.

**Not legal advice.**
- Sending unsolicited email is regulated (for example UK PECR and GDPR, EU GDPR, US CAN-SPAM).
- You are responsible for having a lawful basis to contact each person, identifying yourself clearly, honouring opt-outs straight away and storing personal data securely.
- Take extra care with personal (non-work) addresses. See [docs/limitations.md](docs/limitations.md).

**Deliverability is your responsibility.**
- Emails are verified before they reach the Sheet and bounces stop a row automatically, but inbox placement depends on your domain setup, warm-up and volume. Follow [docs/deliverability.md](docs/deliverability.md) before the first real send.

**AI output can be wrong.**
- The agents can mistake a namesake for the right person, misread a deal or cite an old post.
- The reply classifier can mislabel a reply, so only clear, high-confidence positives are written to the CRM automatically. Everything uncertain is left for you.
- The approval step exists for this reason. Check the signal link and the opener before you approve. Don't remove the approval step.

**Your accounts, your costs.**
- Clay uses paid credits, and other tools have plan limits.
- Runs are capped at 10 the first time and 20 on a free plan. On a paid plan you'll be asked how many rows to run and shown a credit estimate first.
- The estimate is approximate: the real cost depends on your Clay plan and which enrichments run. The authors aren't responsible for charges, sending-reputation damage or account restrictions arising from use.

**Third-party tools.**
- This project isn't affiliated with or endorsed by Clay, Make, Google, Zoho or Anthropic.
- Product names belong to their owners. Their features, limits and pricing change, so check the current documentation.

**Data.**
- If you use an AI step to read replies, the reply text is sent to that AI provider. Check this is allowed under your data-protection obligations.
- This repo contains no real contact data, account IDs or credentials, and yours shouldn't end up in it either.
- `config/pipeline.toml` and `build/` are git-ignored for this reason.

**No warranty.**
- This is provided as is, under the GPL-3.0 licence, without warranty of any kind.

---

## Contributing and licence

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Never commit real names, emails, sheet IDs or API keys.

Licensed under GPL-3.0. See [LICENSE](../LICENSE).
