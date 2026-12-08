"""Render the agent prompts and email templates from config/pipeline.toml.

    python tools/render.py                 # uses config/pipeline.toml
    python tools/render.py --example       # uses config/pipeline.example.toml

Writes build/prompts/*.md and build/templates.md. Exits non-zero if any
<UPPER_CASE> placeholder is left unfilled. Standard library only (Python 3.11+).
"""
import argparse
import datetime
import pathlib
import re
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOKEN = re.compile(r"<([A-Z][A-Z0-9_]+)>")


def first_sentence(text):
    m = re.match(r"(.+?[.!?])(\s|$)", text.strip())
    return (m.group(1) if m else text.strip()).rstrip(".!?")


def values(cfg, today=None):
    c, i = cfg["company"], cfg["icp"]
    today = today or datetime.date.today()
    round_line = f"We're raising a {c['round']} round."
    if c.get("round_detail"):
        round_line += " " + c["round_detail"].strip()
    tax = i.get("tax_scheme", "").strip()
    return {
        "COMPANY": c["name"], "COMPANY_ONE_LINER": c["one_liner"], "ABOUT_US": c["about_us"].strip(),
        "FIRST_SENTENCE_OF_ABOUT_US": first_sentence(c["about_us"]), "CATEGORY": c["category"],
        "ROUND": c["round"], "ROUND_LINE": round_line, "FOLLOWUP_REASON": c["followup_reason"],
        "SUBJECT_HOOK": c["subject_hook"], "SENDER_NAME": c["sender_name"],
        "SENDER_FIRST_NAME": c["sender_name"].split()[0],
        "REGION": i["region"], "CORE_SECTOR": i["core_sector"], "RELEVANT_SECTORS": i["relevant_sectors"],
        "RELEVANT_TOPICS": i["relevant_topics"], "MONTH_YEAR": today.strftime("%B %Y"),
        "TAX_RELIEF_FIELD": (f'- tax_relief: whether they invest through {tax}. Choose "No evidence" if you did not find any.'
                             if tax else '- tax_relief: leave empty.'),
    }


def fill(text, vals):
    return TOKEN.sub(lambda m: vals.get(m.group(1), m.group(0)), text)


def leftovers(text):
    return sorted(set(TOKEN.findall(text)))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--example", action="store_true")
    ap.add_argument("--out", default=str(ROOT / "build"))
    a = ap.parse_args(argv)
    cfg_path = ROOT / "config" / ("pipeline.example.toml" if a.example else "pipeline.toml")
    if not cfg_path.exists():
        sys.exit(f"{cfg_path} not found. Copy config/pipeline.example.toml to config/pipeline.toml first.")
    vals = values(tomllib.loads(cfg_path.read_text(encoding="utf-8")))
    out = pathlib.Path(a.out)
    (out / "prompts").mkdir(parents=True, exist_ok=True)
    problems = {}
    sources = [(p, out / "prompts" / p.name) for p in sorted((ROOT / "prompts").glob("*.md"))]
    sources.append((ROOT / "config" / "templates.example.md", out / "templates.md"))
    for src, dst in sources:
        text = fill(src.read_text(encoding="utf-8"), vals)
        dst.write_text(text, encoding="utf-8")
        if leftovers(text):
            problems[dst.name] = leftovers(text)
    for name, toks in problems.items():
        print(f"unfilled in {name}: {', '.join(toks)}")
    print(f"rendered {len(sources)} files to {out}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
