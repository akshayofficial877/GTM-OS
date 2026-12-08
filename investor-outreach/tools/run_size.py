"""Decide how many records a Clay run should process, before any credits are spent.

Rules (defaults from [search] in config/pipeline.toml):
  1. First run ever: at most first_run_limit (10).
  2. Free or trial plan: at most free_plan_max (20) per run.
  3. Paid plan: the user must say how many rows. No default is assumed.
  4. Never more than max_per_search (50).
  5. If the credit balance is known, never plan a run that leaves less than
     credit_reserve_pct of the balance; shrink the run to fit.

    python tools/run_size.py --plan free
    python tools/run_size.py --plan paid --rows 40 --balance 600
    python tools/run_size.py --plan paid --rows 40 --balance 600 --first-run

Standard library only (Python 3.11+). Prints the decision and the credit estimate.
"""
import argparse
import math
import pathlib
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULTS = {"first_run_limit": 10, "free_plan_max": 20, "max_per_search": 50,
            "credits_per_record": 11, "credit_reserve_pct": 15}


def load_settings(path=None):
    s = dict(DEFAULTS)
    for p in ([pathlib.Path(path)] if path else [ROOT / "config" / "pipeline.toml", ROOT / "config" / "pipeline.example.toml"]):
        if p.exists():
            s.update({k: v for k, v in tomllib.loads(p.read_text(encoding="utf-8")).get("search", {}).items() if k in DEFAULTS})
            break
    return s


def plan_run(plan, rows=None, first_run=False, balance=None, settings=None):
    """Return {"limit", "estimated_credits", "notes", "needs_answer"}."""
    s = dict(DEFAULTS, **(settings or {}))
    notes = []
    if plan not in ("free", "paid"):
        raise ValueError("plan must be 'free' or 'paid'")
    if plan == "paid" and rows is None:
        return {"limit": 0, "estimated_credits": 0, "needs_answer": True,
                "notes": ["Paid plan: ask the user how many rows to run before going further."]}
    limit = rows if rows is not None else s["free_plan_max"]
    if limit < 1:
        raise ValueError("rows must be at least 1")
    if plan == "free" and limit > s["free_plan_max"]:
        notes.append(f"Free/trial plan: capped at {s['free_plan_max']} rows per run (asked for {limit}).")
        limit = s["free_plan_max"]
    if first_run and limit > s["first_run_limit"]:
        notes.append(f"First run: capped at {s['first_run_limit']} rows to check quality and real cost first.")
        limit = s["first_run_limit"]
    if limit > s["max_per_search"]:
        notes.append(f"Capped at {s['max_per_search']}, the per-search result limit.")
        limit = s["max_per_search"]
    cost = s["credits_per_record"]
    if balance is not None:
        usable = balance * (1 - s["credit_reserve_pct"] / 100)
        affordable = max(0, math.floor(usable / cost))
        if limit > affordable:
            notes.append(f"Balance {balance} credits: {affordable} rows keeps a {s['credit_reserve_pct']}% reserve "
                         f"(asked for {limit}).")
            limit = affordable
    if limit == 0:
        notes.append("Not enough credits for a single row with the reserve kept. Top up or lower the reserve.")
    notes.append(f"Estimate: {limit} rows x ~{cost} credits = ~{limit * cost} credits. "
                 "Clay asks for approval before spending; confirm with the user first.")
    return {"limit": limit, "estimated_credits": limit * cost, "notes": notes, "needs_answer": False}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plan", required=True, choices=["free", "paid"])
    ap.add_argument("--rows", type=int, help="rows the user asked for (required on a paid plan)")
    ap.add_argument("--balance", type=float, help="current credit balance, if known")
    ap.add_argument("--first-run", action="store_true")
    ap.add_argument("--config", help="path to pipeline.toml")
    a = ap.parse_args(argv)
    r = plan_run(a.plan, a.rows, a.first_run, a.balance, load_settings(a.config))
    if r["needs_answer"]:
        print(r["notes"][0])
        return 2
    print(f"Run limit: {r['limit']} rows (~{r['estimated_credits']} credits)")
    for n in r["notes"]:
        print(" - " + n)
    return 0 if r["limit"] > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
