#!/usr/bin/env python3
"""Create a company brain folder from templates/workspace/.

Fills in the company name, owner, approver and dates. Never overwrites existing files.

  python3 scaffold.py ./acme-brain --company "Acme" --owner "RevOps lead" --approver "Head of Sales"
"""
import argparse
import datetime as dt
import pathlib
import shutil

TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "templates" / "workspace"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("target")
    p.add_argument("--company", required=True)
    p.add_argument("--owner", default="TBD")
    p.add_argument("--approver", default="TBD", help="who approves sends, bulk writes and live automations")
    p.add_argument("--review-months", type=int, default=3)
    a = p.parse_args()
    target, today = pathlib.Path(a.target), dt.date.today()
    values = {"{company}": a.company, "{owner}": a.owner, "{approver}": a.approver,
              "{date}": today.isoformat(),
              "{review_date}": (today + dt.timedelta(days=30 * a.review_months)).isoformat()}
    created, skipped = [], []
    for src in sorted(TEMPLATE.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(TEMPLATE)
        dest = target / rel
        if dest.exists():
            skipped.append(str(rel)); continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix == ".md":
            text = src.read_text(encoding="utf-8")
            for k, v in values.items():
                text = text.replace(k, v)
            dest.write_text(text, encoding="utf-8")
        else:
            shutil.copyfile(src, dest)
        created.append(str(rel))
    claude = target / "CLAUDE.md"
    if not claude.exists():
        claude.write_text("Read AGENTS.md first. It is the map for this folder.\n", encoding="utf-8")
        created.append("CLAUDE.md")
    print(f"created {len(created)} files in {target}" + (f"; kept {len(skipped)} existing" if skipped else ""))


if __name__ == "__main__":
    main()
