#!/usr/bin/env python3
"""Deal desk checks on an open-pipeline CSV: deal risk, forecast sanity and a Monday brief.

Read-only. Takes a CSV export of open deals and writes a report; it never changes the CRM.

  deal_risk.py risk     deals.csv [--today YYYY-MM-DD] [--json]
  deal_risk.py forecast deals.csv --target 250000 [--today YYYY-MM-DD]
  deal_risk.py brief    deals.csv --target 250000 [--today YYYY-MM-DD] [--out brief.md]
  deal_risk.py discount deals.csv [--max-pct 15]

Columns used (missing ones count as unknown, never as good news):
deal_id, account, amount, stage, forecast_category (commit/best_case/pipeline),
close_date, created_date, last_activity_date, next_step, next_step_date,
champion (y/n), economic_buyer_met (y/n), stakeholders_engaged, close_date_pushes,
discount_pct, competitor, owner

Exit codes: 0 ok; 2 forecast fails a sanity check, or a discount breaks the
guardrail without an approver; 1 bad input.
"""
import argparse, csv, datetime as dt, json, sys

STAGE_ORDER = ["discovery", "demo", "evaluation", "proposal", "negotiation", "verbal"]
# rough win odds by stage, used only to sanity-check a forecast, never as a forecast itself
STAGE_ODDS = {"discovery": 0.1, "demo": 0.2, "evaluation": 0.35, "proposal": 0.5,
              "negotiation": 0.65, "verbal": 0.85}


def d(s):
    try:
        return dt.date.fromisoformat((s or "").strip()[:10])
    except ValueError:
        return None


def yes(s):
    return (s or "").strip().lower() in {"y", "yes", "true", "1"}


def num(s, default=0.0):
    try:
        return float(str(s).replace(",", "").strip())
    except ValueError:
        return default


def load(path):
    try:
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    except OSError as e:
        sys.exit(f"cannot read {path}: {e}")
    if not rows or "deal_id" not in rows[0]:
        print("need a CSV with at least a deal_id column", file=sys.stderr)
        sys.exit(1)
    return rows


def risk(row, today):
    """Return (score 0-100, reasons). Higher is riskier. Every point has a reason."""
    pts, why = 0, []
    stage = (row.get("stage") or "").strip().lower()
    late = stage in {"proposal", "negotiation", "verbal"}
    last = d(row.get("last_activity_date"))
    if last is None:
        pts += 15; why.append("no last activity date")
    else:
        idle = (today - last).days
        if idle > 21:
            pts += 25; why.append(f"no activity for {idle} days")
        elif idle > 10:
            pts += 12; why.append(f"quiet for {idle} days")
    if not (row.get("next_step") or "").strip():
        pts += 15; why.append("no next step")
    else:
        nsd = d(row.get("next_step_date"))
        if nsd is None:
            pts += 8; why.append("next step has no date")
        elif nsd < today:
            pts += 10; why.append("next step date has passed")
    close = d(row.get("close_date"))
    if close is None:
        pts += 10; why.append("no close date")
    elif close < today:
        pts += 20; why.append("close date has passed")
    pushes = int(num(row.get("close_date_pushes"), 0))
    if pushes >= 2:
        pts += 15; why.append(f"close date pushed {pushes} times")
    elif pushes == 1:
        pts += 5; why.append("close date pushed once")
    if not yes(row.get("champion")):
        pts += 10 if late else 5; why.append("no confirmed champion")
    if late and not yes(row.get("economic_buyer_met")):
        pts += 15; why.append("late stage without meeting the economic buyer")
    if late and int(num(row.get("stakeholders_engaged"), 0)) < 2:
        pts += 8; why.append("single-threaded at a late stage")
    if (row.get("competitor") or "").strip() and late:
        pts += 5; why.append(f"competing with {row['competitor'].strip()}")
    if num(row.get("discount_pct")) > 20:
        pts += 5; why.append("discount above 20%")
    return min(pts, 100), why


def band(score):
    return "high" if score >= 50 else "medium" if score >= 25 else "low"


def cmd_risk(rows, today, as_json):
    out = []
    for r in rows:
        s, why = risk(r, today)
        out.append({"deal_id": r["deal_id"], "account": r.get("account", ""), "amount": num(r.get("amount")),
                    "stage": r.get("stage", ""), "risk": s, "band": band(s), "reasons": why})
    out.sort(key=lambda x: (-x["risk"], -x["amount"]))
    if as_json:
        print(json.dumps(out, indent=2))
    else:
        print("deal_id,account,amount,stage,risk,band,reasons")
        for o in out:
            print(f'{o["deal_id"]},{o["account"]},{o["amount"]:.0f},{o["stage"]},{o["risk"]},{o["band"]},"{"; ".join(o["reasons"])}"')
    return out


def forecast(rows, today, target):
    """Sanity checks, not a forecast. Returns (summary dict, list of problems)."""
    cats = {"commit": 0.0, "best_case": 0.0, "pipeline": 0.0}
    weighted, problems = 0.0, []
    for r in rows:
        amt = num(r.get("amount"))
        cat = (r.get("forecast_category") or "pipeline").strip().lower()
        cats[cat if cat in cats else "pipeline"] += amt
        stage = (r.get("stage") or "").strip().lower()
        weighted += amt * STAGE_ODDS.get(stage, 0.1)
        s, why = risk(r, today)
        if cat == "commit" and s >= 50:
            problems.append(f'{r["deal_id"]} is in commit but high risk: {"; ".join(why)}')
        if cat == "commit" and stage in {"discovery", "demo"}:
            problems.append(f'{r["deal_id"]} is in commit at the {stage} stage')
        close = d(r.get("close_date"))
        if cat == "commit" and close and close < today:
            problems.append(f'{r["deal_id"]} is in commit with a close date in the past')
    total = sum(cats.values())
    coverage = (total / target) if target else 0
    summary = {"target": target, "commit": cats["commit"], "best_case": cats["best_case"],
               "pipeline": cats["pipeline"], "open_total": total, "stage_weighted": round(weighted),
               "coverage": round(coverage, 2)}
    if target:
        if cats["commit"] > weighted * 1.3:
            problems.append(f"commit ({cats['commit']:.0f}) is more than 1.3x the stage-weighted value ({weighted:.0f}); ask what makes each commit deal certain")
        if coverage < 3:
            problems.append(f"pipeline coverage is {coverage:.1f}x the target; under 3x usually needs new pipeline, not better forecasting")
        if cats["commit"] + cats["best_case"] < target:
            problems.append("commit plus best case is below the target")
    return summary, problems


def cmd_forecast(rows, today, target):
    summary, problems = forecast(rows, today, target)
    for k, v in summary.items():
        print(f"{k}: {v}")
    print(f"problems: {len(problems)}")
    for p in problems:
        print("  -", p)
    return 2 if problems else 0


def cmd_brief(rows, today, target, out):
    scored = sorted(((risk(r, today), r) for r in rows), key=lambda x: (-x[0][0], -num(x[1].get("amount"))))
    summary, problems = forecast(rows, today, target)
    lines = [f"# Monday pipeline brief ({today.isoformat()})", "",
             f"Target {target:,.0f} · open {summary['open_total']:,.0f} ({summary['coverage']}x) · commit {summary['commit']:,.0f} · best case {summary['best_case']:,.0f} · stage-weighted {summary['stage_weighted']:,.0f}", "",
             "## Deals that need a decision this week"]
    hot = [(s, r) for s, r in scored if band(s[0]) == "high"]
    for (s, why), r in hot[:5]:
        lines.append(f"- **{r['deal_id']} {r.get('account','')}** ({num(r.get('amount')):,.0f}, {r.get('stage','')}, owner {r.get('owner','?')}): risk {s}. {'; '.join(why)}.")
    if not hot:
        lines.append("- None high risk.")
    lines += ["", "## Forecast checks"] + ([f"- {p}" for p in problems] or ["- No problems found."])
    closing = [r for _, r in scored if d(r.get("close_date")) and 0 <= (d(r["close_date"]) - today).days <= 14]
    lines += ["", "## Closing in the next 14 days"] + ([f"- {r['deal_id']} {r.get('account','')}: {r.get('next_step') or 'no next step'}" for r in closing] or ["- None."])
    lines += ["", "Read-only report from a CRM export. No CRM fields were changed."]
    text = "\n".join(lines) + "\n"
    if out:
        with open(out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {out}")
    else:
        print(text)
    return 0


def cmd_discount(rows, max_pct):
    bad = 0
    for r in rows:
        pct = num(r.get("discount_pct"))
        if pct > max_pct and not (r.get("discount_approver") or "").strip():
            bad += 1
            print(f"{r['deal_id']}: {pct:.0f}% discount is above the {max_pct:.0f}% guardrail and has no approver")
    print(f"{bad} deal(s) break the discount guardrail")
    return 2 if bad else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["risk", "forecast", "brief", "discount"])
    p.add_argument("csv")
    p.add_argument("--today", help="YYYY-MM-DD (default: today)")
    p.add_argument("--target", type=float, default=0.0, help="period revenue target")
    p.add_argument("--max-pct", type=float, default=15.0, help="largest discount allowed without an approver")
    p.add_argument("--json", action="store_true")
    p.add_argument("--out")
    a = p.parse_args()
    today = d(a.today) if a.today else dt.date.today()
    if today is None:
        sys.exit("bad --today date")
    rows = load(a.csv)
    if a.command == "risk":
        cmd_risk(rows, today, a.json); return 0
    if a.command == "forecast":
        return cmd_forecast(rows, today, a.target)
    if a.command == "brief":
        return cmd_brief(rows, today, a.target, a.out)
    return cmd_discount(rows, a.max_pct)


if __name__ == "__main__":
    sys.exit(main())
