# Skills

| Skill | Use it for |
|---|---|
| `company-brain` | Set up, fill, use and review a shared GTM brain that every agent reads first |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r company-brain/skills/* .claude/skills/      # this project only
# or
cp -r company-brain/skills/* ~/.claude/skills/                                 # every project
```

Then ask: *"Set up a company brain for us"*, *"Turn this correction into a rule"* or *"Run the weekly brain review."* Other agents that read `SKILL.md` folders (Codex and similar) can load the same folder.
