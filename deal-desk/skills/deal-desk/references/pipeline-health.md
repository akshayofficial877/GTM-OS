# Pipeline health: deal risk, forecast sanity and the Monday brief

## Deal risk signals (what `deal_risk.py risk` scores)
| Signal | Why it matters |
|---|---|
| No activity for over 10 or 21 days | Deals go quiet before they slip |
| No next step, no date, or a passed date | No agreed movement |
| Close date passed or pushed twice or more | The date isn't the buyer's |
| No confirmed champion | No one sells for you inside |
| Late stage without the economic buyer | The signer hasn't agreed |
| Single-threaded late | One departure kills the deal |
| Named competitor late | Price and proof pressure |
| Discount over 20% | Value not established |

Every point comes with its reason. Missing fields count as risk, not as good news, so the fix is often data hygiene first. Tune the weights to the company's own won and lost history once there are enough closed deals.

## Forecast categories
- **Commit:** the owner would bet on it this period. Needs the economic buyer met, a dated next step and a late stage.
- **Best case:** could close this period with a known blocker removed.
- **Pipeline:** everything else.

## Sanity checks (`deal_risk.py forecast --target N`)
- Commit deals that are high risk, early stage or past their close date.
- Commit above 1.3x the stage-weighted value: ask what makes each commit deal certain.
- Coverage under 3x target: usually a pipeline problem, not a forecasting one; feed it back to outbound and inbound plays.
- Commit plus best case below target.

These are checks, not a forecast. The stage odds are rough defaults; replace them with the company's own stage conversion once known.

## The Monday pipeline brief (`deal_risk.py brief`)
Target and coverage line, up to five deals needing a decision this week with reasons, forecast problems, deals closing in 14 days. Post it for the sales lead; it changes no CRM fields. Scheduling it as a weekly automation needs the owner's approval.

## When to move to the warehouse
Once forecast snapshots, slip history and stage conversion over time are needed, move the reporting into your data warehouse and keep one shared definition per metric.
