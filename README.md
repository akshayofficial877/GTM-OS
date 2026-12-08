# GTM-OS

Reusable GTM Engineering systems: the operating models, AI agent prompts, code and step-by-step guides behind real go-to-market builds. Each one is free of personal and company data, so you can adapt it for your own start-up.

## Modules

| Module | What it does | Default stack | Start here |
|---|---|---|---|
| [investor-outreach](investor-outreach/) | Finds and researches investors, writes a personal opener and has AI fact-check it. You approve each one, it sends a 3-email sequence and stops when they reply, then it adds only the interested investors to your CRM. | Clay · Google Sheets · Make · Zoho Mail · Claude Code · optional CRM | [README](investor-outreach/README.md) |

## How every module is built

- **A human approves** before anything reaches a real person.
- **One shared table** sits between systems, so you can always see the state and change it.
- **A manual fallback for every paid tool.**
- **No real contact data, IDs or credentials** in this repo.
- **Skills for Claude Code** in each module's `skills/` folder, if you'd like an AI agent to do the setup.

## Disclaimer

These are reference implementations, provided as is under GPL-3.0 with no warranty. They are not legal advice, and you are responsible for complying with email and data-protection law where you operate. AI output can be wrong, so keep the human review steps. Not affiliated with or endorsed by any tool vendor named here. Each module's README has its full disclaimers and testing status.

## Licence

GPL-3.0. See [LICENSE](LICENSE).
