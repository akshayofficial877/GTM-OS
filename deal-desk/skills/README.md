# Skills

| Skill | Use it for |
|---|---|
| `deal-desk` | Discovery prep, objection maps, demo follow-ups, pricing and discount guardrails, deal risk, forecast checks and a Monday pipeline brief |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r deal-desk/skills/* .claude/skills/      # this project only
# or
cp -r deal-desk/skills/* ~/.claude/skills/                                 # every project
```

Then ask: *"Prep my discovery call with <account>"*, *"Which deals in this export are at risk?"* or *"Write the Monday pipeline brief."* Other agents that read `SKILL.md` folders can load the same folder.
