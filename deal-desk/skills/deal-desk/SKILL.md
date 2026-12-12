---
name: deal-desk
description: Deal desk for the middle and end of the funnel. Discovery call prep, objection maps with proof, demo follow-up emails, pricing (value metric, tiers, discount guardrails), deal risk reads with reasons, forecast sanity checks and a Monday pipeline brief from a CRM export. Use when the user asks to prep a call, handle objections, follow up a demo, set or defend pricing, review risky deals or check a forecast.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Deal desk

Most GTM builds stop at the booked meeting. Revenue is won or lost after it: in the discovery call, the demo follow-up, the price and the honesty of the forecast. This skill turns those moments into repeatable steps that read the company brain and the CRM, draft for a person to send, and flag risk with a reason for every point.

## Before you start
- Read the company brain files the task needs (the `company-brain` module in GTM-OS sets one up): `context/icp.md`, `personas.md`, `positioning-and-messaging.md`, `approved-claims.md`, `proof.md`, `competitors.md`. If there is no brain, research the account and the company's own site first, then ask only what's left.
- Check which CRM and call-recording tools are verified (a read-only call worked), only visible in a tool catalog, or only named by the user, and say which. Work from a CSV export when nothing is verified.

## Jobs
| Job | Output | Reference |
|---|---|---|
| Discovery prep | One-page brief: account facts with sources, likely pains, stakeholder map, five questions, the one outcome the call must reach | `references/calls-and-demos.md` |
| Objection map | Each objection with what's really behind it, the proof that answers it, and the question to ask back | `references/calls-and-demos.md` |
| Demo follow-up | Draft email in the seller's voice: what they said, what we showed, agreed next step with a date | `references/calls-and-demos.md` |
| Value metric and tiers | The unit the price scales with, three tiers with fences, and a test plan | `references/pricing.md` |
| Discount guardrails | Bands, who approves each, what must be traded for a discount; `deal_risk.py discount` flags breaches | `references/pricing.md` |
| Deal risk read | Risk score per open deal with every reason listed | `scripts/deal_risk.py risk` |
| Forecast sanity check | Commit vs stage-weighted value, coverage, commit deals that shouldn't be there | `scripts/deal_risk.py forecast` |
| Monday pipeline brief | Deals needing a decision, forecast problems, deals closing in 14 days | `scripts/deal_risk.py brief`, `references/pipeline-health.md` |

## Steps
1. Pull the account or the open-pipeline export (read-only).
2. Run the job above; label every fact as known, researched (with source and date), inferred or assumed.
3. Put drafts and reports in `outputs/` for review.
4. Record what changed (pricing decisions, new objections, lost reasons) in the brain and `decisions/`, and feed won and lost patterns back into the ICP, offer and channel choices each month.

## Automations
The module's `automations/` folder (next to `skills/` in GTM-OS) runs the checks on a schedule from a CRM export: `monday.sh` (the pipeline brief plus the discount check), `daily-guardrails.sh` (posts only when a deal breaks a rule), `map_columns.py` with example HubSpot and Salesforce mappings, and prompts that draft call briefs and post-call follow-ups. All read-only; posts go to the team's own Slack. Offer to set them up after the first manual run works.

## Approval gates (never skip)
These steps reach real people or change production systems. Prepare them fully, then stop and get explicit human approval with a short summary of what will happen, to whom, how many, and how to undo it:
- sending any follow-up, email, LinkedIn or other message
- bulk create, update or merge in a CRM (stage, close date, forecast category or amount changes included)
- turning on or triggering live webhooks or scheduled automations
- changing production routing, scoring, pricing or discount rules

Drafting emails, briefs, pricing options and reports is always fine. A price or discount offered to a customer is the owner's decision.

## Files in this skill
- `scripts/deal_risk.py`: risk, forecast, brief and discount commands over a CSV export (Python 3, standard library, read-only; exit 2 when a check fails).
- `references/calls-and-demos.md`: discovery prep, stakeholder map, objection map, demo follow-up.
- `references/pricing.md`: value metric, tier builder, discount guardrails, price tests.
- `references/pipeline-health.md`: deal risk signals, forecast categories and sanity checks, the Monday brief, and where warehouse reporting takes over.
