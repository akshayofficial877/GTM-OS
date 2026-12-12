# Pricing: value metric, tiers and discount guardrails

Pricing is a decision for the owner. This file helps prepare it with evidence; it never sets a live price.

## Value metric finder
The value metric is the unit the price grows with. A good one:
- grows as the customer gets more value (seats, contacts enriched, invoices processed, locations, usage);
- is easy for the buyer to predict and for you to measure;
- matches how the best customers expand (check the CRM and product usage).

Steps: list three to five candidate units; for the top 20 customers, check which unit tracks their spend and their outcomes; prefer the one that tracks both and that a buyer can estimate before signing.

## Tier builder
- Three tiers, each for a named segment from the ICP, not "small, medium, large".
- Fences between tiers: features, limits, support or terms that make each segment pick its own tier.
- One anchor tier you expect most customers to choose.
- Check the competitor claim map and the published prices of two or three alternatives, with sources and dates.

## Discount guardrails
| Discount | Who approves | What the customer trades |
|---|---|---|
| Up to 10% | Seller | Annual prepay or a case study |
| 10 to 15% | Sales lead | Multi-year term or earlier signature |
| 15 to 25% | Head of sales | Larger commitment and a reference |
| Over 25% | Founder or finance | Written reason, logged in decisions |

Set the bands with the owner. Record each deal's discount and approver in the CRM so `scripts/deal_risk.py discount deals.csv --max-pct 15` can flag any discount above the band with no approver (exit 2). Never discount without a trade.

## Testing a price
Change one thing at a time, on new deals only, for a set period or number of deals; compare win rate, deal size and cycle against the previous period. Pricing tests have small samples, so treat the result as directional and say so.
