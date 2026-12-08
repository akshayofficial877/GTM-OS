# Agent roles and coordination

The pipeline uses four LLM agents for research and writing, an optional fifth that reads replies, and an orchestrator. Each agent has one job, a fixed input contract and a fixed output schema, so any one of them can be swapped or re-run alone.

| Agent | Job | Tools | Inputs | Outputs |
|---|---|---|---|---|
| **Research** | Profile the person and firm and score fit | Web search | name, title, company, LinkedIn URL | firm_name, firm_domain, investor_type, stage_focus, sector_focus, relevant_investments, tax_relief, fit (Strong/Possible/Poor), fit_reason, sources |
| **Signal** | Find one recent public thing worth mentioning | Web search | name, firm, LinkedIn URL | signal_summary, signal_type, signal_date, signal_url |
| **Writer** | Draft the opener | none | research + signal outputs, first sentence of the offer | opener |
| **Reviewer** | Fact-check and humanise the opener | **none (deliberately)** | evidence fields + draft opener | opener, review (Kept/Rewritten), review_note |
| **Reply classifier** (optional) | Label each reply | none | reply text, last email | reply_type (Positive/Not now/Negative/Neutral/Out of office), confidence, summary, next_step, reconnect_when |
| **Orchestrator** | Build, test, monitor and repair the pipeline | CLI/API for each platform | your instructions | changes, test runs, reports |

The orchestrator can be an AI coding agent (for example Claude Code) working through each platform's CLI or API. It must never send email itself without explicit approval.

## Handoffs

```
Research ──▶ Signal ──▶ Writer ──▶ Reviewer ──▶ (email waterfall) ──▶ Sheet prep
   │            │          │           │
   └────────────┴──────────┴───────────┴──▶ all outputs saved to the history store record
```

- Each agent reads named fields from earlier steps, never "the previous output" as a blob. This keeps prompts stable when a step is added in between.
- The reviewer gets **only** the evidence fields and the draft. Without web access it can't bring in a new, unchecked fact.
- Downstream steps read the **reviewer's** opener, not the writer's. Email bodies are assembled in the Sheet from the templates, so the offer text exists in one place only.

## Why a separate reviewer

Used alone, the writer tends to produce openers that are accurate but read as AI-written. They lean on phrases like "stood out", "concrete example" and "resonated", summarise a whole post, and often include a year and several numbers. Making the writer prompt longer fixes some of this and breaks other things. A second pass with a narrow brief fixes it reliably: keep the draft if it passes, otherwise rewrite to 35 words or fewer, with one detail and no banned phrases. It explains any change in `review_note`, and costs roughly 1 credit per record in Clay.

## Why the classifier doesn't decide the CRM write

The classifier only labels. A tested rule (`code/route_reply.py`) decides: write to the CRM only for a Positive, High-confidence reply, and only once; never for a Negative; everything else goes to a human. This keeps a mislabel from adding the wrong person to your CRM, or from treating a "no" as a lead.

## Error handling

| Failure | Behaviour |
|---|---|
| Research finds nothing | fit = Poor, so the early fit gate stops it before any other paid step. It's saved to the history store and never reaches the Sheet |
| No signal | Writer and reviewer fall back to a comparable investment or the sector focus |
| Reviewer output empty | `prepare_sheet_row` sets `qualifies = false`, so the row never reaches the Sheet |
| No firm domain | Skip work-email lookup, go straight to personal email |
| No email at all | `qualifies = false`, not added to the Sheet |
| Platform rate limit | Wait and retry once (Make's API allows about 30 calls a minute) |
| Spend needs approval | The run pauses until a human approves the credit spend |

## Fallbacks when an agent or tool is unavailable

| Unavailable | Fallback |
|---|---|
| Clay agents | Run `prompts/*.md` in any LLM chat or API, one record at a time, and paste outputs into the Sheet |
| Web search | Give the research agent the LinkedIn "About" text and firm website text manually |
| The reviewer | Apply `prompts/review-opener.md` rules by hand. The checklist is short. |
| The orchestrator (AI coding agent) | Everything in `docs/setup.md` can be done in each tool's UI |

See [integrations.md](integrations.md) for detecting which tools are available.
