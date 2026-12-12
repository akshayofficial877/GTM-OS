# Deal Desk

Repeatable steps for the part of the funnel most GTM builds skip: everything after the meeting is booked.

**prep the call → map objections → follow up the demo → price and discount with guardrails → read deal risk → check the forecast → Monday brief**

- **Call prep and objection maps** built from the account and your company brain, with a source for every fact.
- **Demo follow-up drafts** in the seller's voice, for the seller to send.
- **Pricing**: a value metric, three tiers with fences, discount bands with approvers, and what must be traded for a discount.
- **Deal risk read** from a CRM export: a score per open deal with every reason listed.
- **Forecast sanity check**: commit against stage-weighted value and coverage, and commit deals that shouldn't be there.
- **Monday pipeline brief**: deals that need a decision, forecast problems and deals closing in 14 days.

> Please read the [Disclaimer](#disclaimer) before using this with real deals.

## Try it in two minutes

Python 3, standard library only.

```bash
bash deal-desk/examples/run-example.sh
```

It runs the risk, forecast, discount and brief checks on six made-up open deals (`examples/open_deals.csv`). The forecast and discount checks exit with code 2 on purpose: that is how they flag a problem, so you can use them in a scheduled job.

## Use it with your pipeline

Export open deals from your CRM to CSV with the columns in `examples/open_deals.csv` (rename yours to match), then:

```bash
D=deal-desk/skills/deal-desk/scripts/deal_risk.py
python3 $D risk     deals.csv
python3 $D forecast deals.csv --target 250000
python3 $D discount deals.csv --max-pct 15
python3 $D brief    deals.csv --out monday-brief.md
```

Everything is read-only: the script never writes to your CRM. Or install the skill and ask your agent: *"Prep my discovery call with Ulmoro Foods"* or *"Which deals in this export are at risk?"* See [skills/README.md](skills/README.md).

Works best with the [company-brain](../company-brain/) module, which gives the deal desk your ICP, proof and approved claims.

## Automations

A Monday brief and daily guardrail checks from a scheduled CRM export (with HubSpot and Salesforce column mappings), plus agent prompts for call prep and post-call follow-ups. Runs from cron, GitHub Actions, n8n, Make, Zapier or a scheduled agent task, and posts only to your own Slack. See [automations/README.md](automations/README.md).

## Disclaimer

Provided as is under GPL-3.0, with no warranty. All example companies and deals are made up. Risk scores are a prompt for a conversation, not a prediction. Prices and discounts offered to customers are the owner's decision; nothing here sends a message or changes a CRM. AI output can be wrong, so keep the human review steps. Not legal or financial advice. Not affiliated with or endorsed by any tool vendor.
