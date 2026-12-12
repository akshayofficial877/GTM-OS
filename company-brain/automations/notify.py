#!/usr/bin/env python3
"""Post a short report to your team's Slack (or any incoming webhook) after a scheduled run.

Dry run by default: it prints what it would post. It posts only with --send and a webhook URL
in the environment variable named by --env (default SLACK_WEBHOOK_URL). Keep the URL in your
scheduler's secrets, never in the repo. This posts to your own internal channel only; it never
messages a prospect or customer.

  python3 notify.py report.md --title "Monday pipeline brief"            # dry run
  python3 notify.py report.md --title "Monday pipeline brief" --send     # posts
"""
import argparse
import json
import os
import sys
import urllib.request

MAX_CHARS = 3500


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", help="text or markdown file to post")
    p.add_argument("--title", default="GTM-OS report")
    p.add_argument("--env", default="SLACK_WEBHOOK_URL", help="environment variable that holds the webhook URL")
    p.add_argument("--send", action="store_true", help="actually post (default is a dry run)")
    a = p.parse_args()
    with open(a.file, encoding="utf-8") as f:
        body = f.read().strip()
    if len(body) > MAX_CHARS:
        body = body[:MAX_CHARS].rsplit("\n", 1)[0] + "\n… (cut; full report saved with the run)"
    text = f"*{a.title}*\n{body}"
    if not a.send:
        print("[dry run] would post:\n" + text)
        return 0
    url = os.environ.get(a.env, "").strip()
    if not url.startswith("https://"):
        print(f"not posted: set {a.env} to an https webhook URL in your scheduler's secrets", file=sys.stderr)
        return 1
    req = urllib.request.Request(url, data=json.dumps({"text": text}).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            print(f"posted ({r.status})")
    except Exception as e:  # report and fail the step; never retry in a loop
        print(f"not posted: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
