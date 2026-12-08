# Contributing

Thanks for helping. Useful contributions:

- Fallbacks for other tools (Apollo, HubSpot, Gmail, n8n, Airtable).
- Better reply detection (thread-based, not address-based).
- Prompt improvements, with before-and-after examples on **fictional** records.
- Fixes to docs that were wrong for your setup.

## Rules

1. **No real personal data.** Use fictional names and `example.com` addresses in examples and tests.
2. **No IDs or secrets.** No sheet IDs, workspace or scenario IDs, API keys, OAuth tokens or mailbox IDs. Use `<PLACEHOLDER>`.
3. Code nodes must stay standard-library Python and run in under one second. They run in sandboxes with no network.
4. Keep the human approval step. PRs that remove it by default won't be merged.
5. Write docs in plain English. Short sentences. Tables for anything with more than three attributes.

## Process

1. Open an issue describing the change.
2. Fork, branch, commit, open a PR referencing the issue.
3. Run `python -m unittest discover -s code` (Python 3.11+) before submitting.
