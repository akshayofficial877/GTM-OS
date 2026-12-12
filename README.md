# GTM-OS

Reusable GTM Engineering systems: the operating models, AI agent prompts, code and step-by-step guides behind real go-to-market builds. Each one is free of personal and company data, so you can adapt it for your own start-up.

## Modules

| Module | What it does | Default stack | Start here |
|---|---|---|---|
| [investor-outreach](investor-outreach/) | Finds and researches investors, writes a personal opener and has AI fact-check it. You approve each one, it sends a 3-email sequence and stops when they reply, then it adds only the interested investors to your CRM. | Clay · Google Sheets · Make · Zoho Mail · Claude Code · optional CRM | [README](investor-outreach/README.md) |
| [company-brain](company-brain/) | One shared folder every person and AI agent reads before GTM work: ICP, personas, buyers' own words, approved claims and sourced proof. Corrections become rules every agent follows, and a weekly review shows what is still a guess. | Any agent that reads files · Python 3 | [README](company-brain/README.md) |
| [deal-desk](deal-desk/) | Call prep, objection maps, demo follow-ups, pricing and discount guardrails, plus a deal risk read, forecast check and Monday pipeline brief from a CRM export. | CSV export from any CRM · Python 3 · Claude Code | [README](deal-desk/README.md) |
| [linkedin-outbound](linkedin-outbound/) | Account-first LinkedIn prospecting a person sends by hand: a capped daily list ranked by sourced signals, connection notes with no pitch, a draft linter and weekly stats. No automation on LinkedIn. | Sales Navigator or CRM export · Python 3 · Claude Code | [README](linkedin-outbound/README.md) |

## How every module is built

- **A human approves** before anything reaches a real person.
- **One shared table** sits between systems, so you can always see the state and change it.
- **A manual fallback for every paid tool.**
- **Automations up to the human step** in each module's `automations/` folder: scheduled runs, Slack summaries and agent prompts, with every send and CRM write left for a person to approve.
- **No real contact data, IDs or credentials** in this repo.
- **Skills for Claude Code** in each module's `skills/` folder, if you'd like an AI agent to do the setup.

## Disclaimer

These are reference implementations, provided as is under GPL-3.0 with no warranty. They are not legal advice, and you are responsible for complying with email, data-protection and platform rules (such as LinkedIn's User Agreement) where you operate. AI output can be wrong, so keep the human review steps. Not affiliated with or endorsed by any tool vendor named here. Each module's README has its full disclaimers and testing status.

## Licence

GPL-3.0. See [LICENSE](LICENSE).
