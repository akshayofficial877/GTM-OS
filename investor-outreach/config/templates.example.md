# Email templates

Two kinds of token:

- Angle-bracket tokens in capitals are filled from `config/pipeline.toml` by `python tools/render.py`.
- `{first}` and `{opener}` are filled per row by the Sheet formulas (see docs/sheet.md).

Paste the rendered versions (in `build/templates.md`) into the Sheet's Templates tab: subject in B2, emails in B3, B4 and B5.

## Subject
```
<COMPANY>: <ROUND> round, <SUBJECT_HOOK>
```

## Email 1
```
Hi {first},

{opener}

<ABOUT_US>

<ROUND_LINE>

Would you like to see the deck? Just reply and I'll send it over. If it's not a fit, just say and I won't follow up.

Best,
<SENDER_NAME>
```

## Email 2
```
Hi {first},

Bumping this in case it got buried.

<FOLLOWUP_REASON>

If that's of interest, reply and I'll send the deck.

Best,
<SENDER_NAME>
```

## Email 3
```
Hi {first},

I'll leave it here so I'm not filling your inbox.

If an early-stage <CATEGORY> company fits what you back, reply "deck" and I'll send it. If not, no reply needed.

Best,
<SENDER_NAME>
```
