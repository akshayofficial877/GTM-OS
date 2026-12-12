# Skills

| Skill | Use it for |
|---|---|
| `linkedin-outbound` | Account-first LinkedIn prospecting: profile check, signal plays, a capped daily list, connection notes and follow-ups, a draft linter and weekly stats |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r linkedin-outbound/skills/* .claude/skills/      # this project only
# or
cp -r linkedin-outbound/skills/* ~/.claude/skills/                                 # every project
```

Then ask: *"Set up a LinkedIn outbound play for our tier 1 accounts"*, *"Draft connection notes for this list"* or *"Check these LinkedIn drafts."* Other agents that read `SKILL.md` folders can load the same folder.
