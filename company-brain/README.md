# Company Brain

One shared folder that every person and AI agent reads before doing go-to-market work, so they all start from the same ICP, messaging, proof and rules instead of guessing.

**scaffold → fill with sourced facts → every agent reads it first → corrections become rules → weekly review**

- **One map.** `AGENTS.md` tells any agent which files a task needs (outreach copy, content, call prep, list building, competitive work, setting up a new agent).
- **No source, no use.** Proof points, buyer words and competitor notes each carry a source. Agents leave a gap and ask rather than invent a number.
- **Mistakes into rules.** When someone corrects an agent, one command adds a rule to `context/rules.md`, which every agent reads before every task. One correction fixes every agent.
- **A head start for new agents.** `context/readers.csv` lists which agents and tools read the brain; a new one gets the rules and the files for its task on day one.
- **Small on purpose.** `brain.py pack` gives an agent only the files its task needs, within a token budget. Facts about customers and deals stay in your CRM.

> Please read the [Disclaimer](#disclaimer) before using this with real data.

## Try it in two minutes

Python 3, standard library only.

```bash
bash company-brain/examples/run-example.sh
```

It builds a brain for a made-up company, adds a sourced proof point and a buyer phrase, records a correction as a rule, packs the context for a cold email and runs the weekly review. Output goes to `company-brain/examples/out/` (safe to delete).

## Use it for your company

```bash
S=company-brain/skills/company-brain/scripts
python3 $S/scaffold.py ./my-brain --company "Your company" --owner "RevOps lead" --approver "Head of Sales"
# fill context/*.md with sourced facts, then:
python3 $S/brain.py index ./my-brain                     # one-line index per file
python3 $S/brain.py check ./my-brain                     # empty files, stale review dates, oversized files
python3 $S/brain.py pack  ./my-brain --task "cold email to a finance controller"
python3 $S/brain.py rule  ./my-brain --text "..." --mistake "..." --source "who and where"
python3 $S/brain.py review ./my-brain --fail-on-guesses  # exits 2 while any row is a guess
```

Or install the skill and ask your agent: *"Set up a company brain for us."* See [skills/README.md](skills/README.md).

## What's in the folder it creates

| File | Holds |
|---|---|
| `AGENTS.md`, `CLAUDE.md` | The map: what to read for each task, the rules, approvals |
| `context/rules.md` | Rules made from corrections, newest first |
| `context/icp.md`, `personas.md`, `exclusions.md` | Who to sell to, who they are, who never to contact |
| `context/positioning-and-messaging.md`, `approved-claims.md`, `brand-voice.md` | What we say and how |
| `context/proof.md`, `buyer-words.md`, `competitors.md` | Sourced evidence, buyers' own phrases, competitive notes |
| `context/pricing.md` | Prices and discounts actually given (internal only) |
| `context/readers.csv` | Which agents and tools read the brain |
| `memory/`, `decisions/`, `outputs/` | Current state and history, decisions with reasons, drafts for review |

## Automations

Weekly review with a Slack summary, a git hook that blocks secrets, and an agent prompt that turns new calls, deals and corrections into sourced updates. Runs from cron, GitHub Actions, n8n, Make, Zapier or a scheduled agent task, and posts only to your own Slack. See [automations/README.md](automations/README.md).

## Disclaimer

Provided as is under GPL-3.0, with no warranty. All example companies and data are made up. Keep passwords, API keys and personal-data exports out of the brain folder; it is meant to be read by AI agents. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
