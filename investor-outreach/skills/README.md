# Skills

Agent skills for the investor-outreach toolkit. They follow the standard `SKILL.md` format (folder per skill, YAML front matter), so Claude Code and other agents that read skills can load them.

| Skill | Use it for |
|---|---|
| `investor-outreach` | **Start here.** Order of work, the approval and cost rules, troubleshooting |
| `outreach-sheet` | The Sheet contract and the research side's append step |
| `outreach-find-prospects` | Weekly search and early dedupe |
| `outreach-research` | Research and signal agents |
| `outreach-write-and-review` | Writer and reviewer agents |
| `outreach-send` | Sender, follow-ups and reply check |
| `outreach-crm-sync` | Classify replies; write only clear positives to the CRM (optional) |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r investor-outreach/skills/* .claude/skills/      # this project only
# or
cp -r investor-outreach/skills/* ~/.claude/skills/                                 # every project
```

Then ask: *"Set up investor outreach for my start-up."* The skills read files from the toolkit folder (`TOOLKIT`), so keep the repo cloned in your workspace.
