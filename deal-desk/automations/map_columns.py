#!/usr/bin/env python3
"""Turn any CRM's deal export into the columns deal_risk.py reads, using a small JSON mapping.

  python3 map_columns.py crm-export.csv mappings/hubspot.example.json --out deals.csv

Mapping file:
  {"columns": {"deal_id": "Record ID", "account": "Company name", ...},
   "values":  {"stage": {"Contract Sent": "negotiation", ...},
               "forecast_category": {"Commit": "commit", ...}},
   "skip": {"stage": ["Closed Won", "Closed Lost"]},
   "date_formats": ["%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y"]}
Columns you don't map are left empty (deal_risk.py treats them as unknown, never as good news).
Read-only: it never touches the CRM.
"""
import argparse
import csv
import datetime as dt
import json
import re
import sys

TARGET = ["deal_id", "account", "amount", "stage", "forecast_category", "close_date", "created_date",
          "last_activity_date", "next_step", "next_step_date", "champion", "economic_buyer_met",
          "stakeholders_engaged", "close_date_pushes", "discount_pct", "discount_approver", "competitor", "owner"]
DATES = {"close_date", "created_date", "last_activity_date", "next_step_date"}


def norm_date(v, formats):
    v = (v or "").strip()
    if not v:
        return ""
    for f in formats:
        try:
            return dt.datetime.strptime(v[:19], f).date().isoformat()
        except ValueError:
            continue
    return v[:10]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv"); p.add_argument("mapping"); p.add_argument("--out")
    a = p.parse_args()
    m = json.load(open(a.mapping, encoding="utf-8"))
    cols, vals = m.get("columns", {}), m.get("values", {})
    formats = m.get("date_formats", ["%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%m/%d/%Y", "%d/%m/%Y"])
    with open(a.csv, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    missing = [src for src in cols.values() if rows and src not in rows[0]]
    out = open(a.out, "w", newline="", encoding="utf-8") if a.out else sys.stdout
    w = csv.DictWriter(out, fieldnames=TARGET)
    w.writeheader()
    unmapped, skipped = {}, 0
    skip = {t: {v.lower() for v in vs} for t, vs in m.get("skip", {}).items()}
    for r in rows:
        if any((r.get(cols.get(t, ""), "") or "").strip().lower() in vs for t, vs in skip.items()):
            skipped += 1
            continue
        o = {}
        for t in TARGET:
            v = (r.get(cols[t], "") if t in cols else "").strip()
            if t in vals and v:
                key = v if v in vals[t] else v.lower()
                lookup = {k.lower(): x for k, x in vals[t].items()}
                if key.lower() in lookup:
                    v = lookup[key.lower()]
                else:
                    unmapped.setdefault(t, set()).add(v)
            if t in DATES:
                v = norm_date(v, formats)
            if t in ("amount", "discount_pct"):
                v = re.sub(r"[^0-9.\-]", "", v)
            o[t] = v
        w.writerow(o)
    if a.out:
        out.close()
    print(f"mapped {len(rows) - skipped} deals" + (f", skipped {skipped} closed" if skipped else ""), file=sys.stderr)
    if missing:
        print(f"WARN columns not found in the export: {', '.join(missing)}", file=sys.stderr)
    for t, s in unmapped.items():
        print(f"WARN {t} values with no mapping (kept as is): {', '.join(sorted(s))}", file=sys.stderr)


if __name__ == "__main__":
    main()
