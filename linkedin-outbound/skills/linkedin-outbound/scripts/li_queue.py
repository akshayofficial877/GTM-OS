#!/usr/bin/env python3
"""LinkedIn outbound helper: a capped daily list of people for a person to reach, a message
linter, and simple stats. Python 3, standard library only. It never logs in to LinkedIn,
scrapes, or sends anything: every send is done by a person from their own account.

  queue  prospects.csv [--today D] [--daily 15] [--weekly 80] [--per-account 2]
         [--cooldown-days 90] [--tracker tracker.csv] [--out queue.csv]
  lint   drafts.csv [--note-max 200] [--message-max 600]      exits 2 if any draft fails
  stats  tracker.csv
  stale  tracker.csv [--today D] [--days 21]                  invites to withdraw (no answer after N days)
  log    tracker.csv PERSON_ID ACTION [--accepted y] [--replied y] [--outcome X] [--date D]
  handoff queue.csv drafts.csv [--out handoff.md]             the morning checklist for the sender

prospects.csv columns: person_id, name, title, company, company_domain, profile_url, tier (1-3),
  signal, signal_source, signal_date, connection (none, pending, connected), excluded (y/n),
  last_contacted (YYYY-MM-DD or blank), owner
tracker.csv columns: date, person_id, action (invite, message, follow_up), accepted (y/n/blank),
  replied (y/n/blank), outcome
drafts.csv columns: person_id, kind (note, message, follow_up), text, source_used
"""
import argparse
import csv
import datetime as dt
import re
import sys

SIGNAL_HALF_LIFE_DAYS = 21
TIER_POINTS = {"1": 30, "2": 18, "3": 8}
BANNED = [
    (r"\bi saw (that )?you (liked|viewed|visited)", "don't mention tracking what they liked or viewed"),
    (r"\bhope (this|you)( message)? finds you", "stock opener"),
    (r"\bquick (call|chat)\b|\b15 min(ute)?s?\b|\bhop on a call\b", "asks for a meeting too early"),
    (r"\bas (promised|discussed)\b|\bwe spoke\b|\bfollowing up on our\b", "claims a conversation that didn't happen"),
    (r"\bguarantee[sd]?\b|\b10x\b|\bskyrocket", "hype or a promise you can't back"),
    (r"\bjust (checking in|bumping|following up)\b", "empty follow-up"),
]
PITCH = re.compile(r"\b(demo|pricing|price|discount|free trial|book a|calendar link|our (platform|product|tool|solution))\b", re.I)
LINK = re.compile(r"https?://|www\.", re.I)


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def date(s):
    try:
        return dt.date.fromisoformat((s or "").strip())
    except ValueError:
        return None


def score(row, today):
    pts = TIER_POINTS.get((row.get("tier") or "").strip(), 0)
    sd = date(row.get("signal_date"))
    if (row.get("signal") or "").strip() and sd:
        age = max((today - sd).days, 0)
        pts += round(50 * 0.5 ** (age / SIGNAL_HALF_LIFE_DAYS))
    return pts


def cmd_queue(a):
    today = date(a.today) or dt.date.today()
    rows = read(a.csv)
    week_start = today - dt.timedelta(days=today.weekday())
    sent_this_week = 0
    if a.tracker:
        for t in read(a.tracker):
            d = date(t.get("date"))
            if d and week_start <= d <= today and (t.get("action") or "").strip() == "invite":
                sent_this_week += 1
    room = max(0, min(a.daily, a.weekly - sent_this_week))
    picked, skipped, per_account = [], {}, {}

    def skip(r, why):
        skipped[why] = skipped.get(why, 0) + 1

    scored = []
    for r in rows:
        if (r.get("excluded") or "").strip().lower() in ("y", "yes", "true", "1"):
            skip(r, "on the exclusion list"); continue
        if not (r.get("signal_source") or "").strip() and (r.get("signal") or "").strip():
            skip(r, "signal has no source"); continue
        lc = date(r.get("last_contacted"))
        if lc and (today - lc).days < a.cooldown_days:
            skip(r, f"contacted in the last {a.cooldown_days} days"); continue
        conn = (r.get("connection") or "none").strip().lower()
        if conn == "pending":
            skip(r, "invite already pending"); continue
        scored.append((score(r, today), r))
    scored.sort(key=lambda x: (-x[0], x[1].get("person_id", "")))
    for s, r in scored:
        if len(picked) >= room:
            skip(r, "over today's cap"); continue
        acct = (r.get("company_domain") or r.get("company") or "").strip().lower()
        if per_account.get(acct, 0) >= a.per_account:
            skip(r, f"already {a.per_account} people from this account today"); continue
        per_account[acct] = per_account.get(acct, 0) + 1
        conn = (r.get("connection") or "none").strip().lower()
        action = "message (already connected)" if conn == "connected" else "invite with a note"
        picked.append({"rank": len(picked) + 1, "person_id": r.get("person_id", ""), "name": r.get("name", ""),
                       "title": r.get("title", ""), "company": r.get("company", ""), "score": s,
                       "action": action, "why_now": r.get("signal", ""), "source": r.get("signal_source", ""),
                       "profile_url": r.get("profile_url", ""), "owner": r.get("owner", "")})
    fields = ["rank", "person_id", "name", "title", "company", "score", "action", "why_now", "source", "profile_url", "owner"]
    out = open(a.out, "w", newline="", encoding="utf-8") if a.out else sys.stdout
    w = csv.DictWriter(out, fieldnames=fields)
    w.writeheader()
    w.writerows(picked)
    if a.out:
        out.close()
    print(f"{len(picked)} people to reach today (room {room}: daily cap {a.daily}, "
          f"weekly cap {a.weekly}, {sent_this_week} invites already this week). "
          "A person sends each one from their own account.", file=sys.stderr)
    for why, n in sorted(skipped.items(), key=lambda x: -x[1]):
        print(f"  skipped {n}: {why}", file=sys.stderr)


def lint_one(d, note_max, message_max):
    text = (d.get("text") or "").strip()
    kind = (d.get("kind") or "message").strip().lower()
    problems = []
    if not text:
        return ["empty"]
    limit = note_max if kind == "note" else message_max
    if len(text) > limit:
        problems.append(f"{len(text)} characters, over the {limit} limit for a {kind}")
    for pat, why in BANNED:
        if re.search(pat, text, re.I):
            problems.append(why)
    if kind == "note":
        if PITCH.search(text):
            problems.append("pitches in the connection note; save the offer for after they accept")
        if LINK.search(text):
            problems.append("link in a connection note")
        if "?" in text and text.count("?") > 1:
            problems.append("more than one question in a note")
    if not (d.get("source_used") or "").strip():
        problems.append("no source for the personal line (source_used is empty)")
    if re.search(r"\{\{|\[(first ?name|company|name)\]", text, re.I):
        problems.append("unfilled placeholder")
    return problems


def cmd_lint(a):
    bad = 0
    for d in read(a.csv):
        p = lint_one(d, a.note_max, a.message_max)
        if p:
            bad += 1
            print(f"FAIL {d.get('person_id','?')} ({d.get('kind','?')}): " + "; ".join(p))
        else:
            print(f"ok   {d.get('person_id','?')} ({d.get('kind','?')})")
    print(f"{bad} draft(s) need changes" if bad else "all drafts pass")
    return 2 if bad else 0


def cmd_stats(a):
    rows = read(a.csv)
    inv = [r for r in rows if (r.get("action") or "").strip() == "invite"]
    later = {r.get("person_id") for r in rows if (r.get("action") or "").strip() == "accepted"}
    acc = [r for r in inv if (r.get("accepted") or "").strip().lower() == "y" or r.get("person_id") in later]
    msgs = [r for r in rows if (r.get("action") or "").strip() in ("message", "follow_up")]
    rep = {r.get("person_id") for r in rows if (r.get("replied") or "").strip().lower() == "y"
           or (r.get("action") or "").strip() == "replied"}
    reached = {r.get("person_id") for r in msgs} | {r.get("person_id") for r in acc}
    pos = {r.get("person_id") for r in rows if (r.get("outcome") or "").strip().lower() in ("meeting", "interested")}
    pct = lambda n, d: f"{(100 * n / d):.0f}%" if d else "n/a"
    print(f"invites sent: {len(inv)}; accepted: {len(acc)} ({pct(len(acc), len(inv))})")
    print(f"people messaged after connecting: {len(reached)}; replied: {len(rep)} ({pct(len(rep), len(reached))})")
    print(f"interested or meeting: {len(pos)} ({pct(len(pos), len(reached))} of people reached)")
    if inv and len(acc) / len(inv) < 0.25:
        print("acceptance under 25%: tighten targeting or the note before sending more")


def cmd_stale(a):
    today = date(a.today) or dt.date.today()
    rows = read(a.csv)
    answered = {r.get("person_id") for r in rows if (r.get("accepted") or "").strip()
                or (r.get("action") or "").strip() in ("accepted", "withdrawn", "replied")}
    stale = []
    for r in rows:
        d = date(r.get("date"))
        if (r.get("action") or "").strip() == "invite" and d and r.get("person_id") not in answered \
                and (today - d).days >= a.days:
            stale.append((r.get("person_id"), d))
    if not stale:
        print(f"no invites pending for {a.days}+ days")
        return 0
    print(f"{len(stale)} invite(s) pending for {a.days}+ days; withdraw them by hand in LinkedIn "
          "(your sent invitations page), then log action 'withdrawn':")
    for pid, d in sorted(stale, key=lambda x: x[1]):
        print(f"  {pid} (sent {d.isoformat()}, {(today - d).days} days)")
    return 0


def cmd_log(a):
    fields = ["date", "person_id", "action", "accepted", "replied", "outcome"]
    allowed = {"invite", "message", "follow_up", "withdrawn", "accepted", "replied"}
    if a.action not in allowed:
        raise SystemExit(f"action must be one of: {', '.join(sorted(allowed))}")
    import os
    new = not os.path.exists(a.csv) or os.path.getsize(a.csv) == 0
    with open(a.csv, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerow({"date": a.date or dt.date.today().isoformat(), "person_id": a.person_id, "action": a.action,
                    "accepted": a.accepted or "", "replied": a.replied or "", "outcome": a.outcome or ""})
    print(f"logged {a.action} for {a.person_id}")
    return 0


def cmd_handoff(a):
    queue = read(a.queue)
    drafts = {}
    for d in read(a.drafts) if a.drafts else []:
        drafts.setdefault(d.get("person_id"), []).append(d)
    lines = [f"# LinkedIn hand-off: {len(queue)} people", "",
             "Review, edit and send each one yourself from your own account, then log it "
             "(`li_queue.py log tracker.csv <id> invite`). Skip anyone who doesn't feel right.", ""]
    not_ready = 0
    for q in queue:
        pid = q.get("person_id")
        lines.append(f"## {q.get('rank')}. {q.get('name')}, {q.get('title')} at {q.get('company')} ({pid})")
        lines.append(f"- Action: {q.get('action')}")
        if q.get("why_now"):
            lines.append(f"- Why now: {q.get('why_now')} (source: {q.get('source') or 'none'})")
        if q.get("profile_url"):
            lines.append(f"- Profile: {q.get('profile_url')}")
        ds = drafts.get(pid, [])
        if not ds:
            not_ready += 1
            lines.append("- Draft: none yet")
        for d in ds:
            problems = lint_one(d, a.note_max, a.message_max)
            mark = "passes the checks" if not problems else "NEEDS CHANGES: " + "; ".join(problems)
            lines.append(f"- {d.get('kind', 'message').capitalize()} ({mark}):")
            lines.append(f"  > {(d.get('text') or '').strip()}")
        lines.append("")
    text = "\n".join(lines)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {a.out}: {len(queue)} people, {not_ready} without a draft")
    else:
        print(text)
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("queue"); q.add_argument("csv"); q.add_argument("--today")
    q.add_argument("--daily", type=int, default=15); q.add_argument("--weekly", type=int, default=80)
    q.add_argument("--per-account", type=int, default=2); q.add_argument("--cooldown-days", type=int, default=90)
    q.add_argument("--tracker"); q.add_argument("--out"); q.set_defaults(fn=cmd_queue)
    l = sub.add_parser("lint"); l.add_argument("csv"); l.add_argument("--note-max", type=int, default=200)
    l.add_argument("--message-max", type=int, default=600); l.set_defaults(fn=cmd_lint)
    s = sub.add_parser("stats"); s.add_argument("csv"); s.set_defaults(fn=cmd_stats)
    st = sub.add_parser("stale"); st.add_argument("csv"); st.add_argument("--today")
    st.add_argument("--days", type=int, default=21); st.set_defaults(fn=cmd_stale)
    lg = sub.add_parser("log"); lg.add_argument("csv"); lg.add_argument("person_id"); lg.add_argument("action")
    lg.add_argument("--accepted"); lg.add_argument("--replied"); lg.add_argument("--outcome"); lg.add_argument("--date")
    lg.set_defaults(fn=cmd_log)
    h = sub.add_parser("handoff"); h.add_argument("queue"); h.add_argument("drafts", nargs="?")
    h.add_argument("--note-max", type=int, default=200); h.add_argument("--message-max", type=int, default=600)
    h.add_argument("--out"); h.set_defaults(fn=cmd_handoff)
    a = p.parse_args()
    sys.exit(a.fn(a) or 0)


if __name__ == "__main__":
    main()
