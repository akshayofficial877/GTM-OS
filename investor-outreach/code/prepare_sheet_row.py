"""Flatten one researched record into a Sheet row and decide whether it qualifies.

Clay code node (standard library only, no network). Inputs are the named
fields below. Outputs:
  qualifies  -> email present AND fit in QUALIFYING_FITS
  row        -> list in Sheet column order A..Q (see docs/sheet.md)
  plus each value by name, for tools that map columns by name.
  outcome    -> Qualified / No email / Invalid email / Poor fit / No opener
  email_check -> the verifier's verdict (valid / catch-all / unknown / invalid), for column AD
Invalid emails never qualify. Catch-all and unknown qualify, but show in AD so you can judge.
  seen_row   -> list for the optional Seen tab: LinkedIn, Full name, Fit, Outcome
Status is always "Needs review" so a human approves before anything is sent.
"""
QUALIFYING_FITS = ("Strong", "Possible")
BLOCKED_EMAIL_CHECKS = ("invalid",)
INITIAL_STATUS = "Needs review"
COLUMNS = ["status", "first_name", "full_name", "email", "email_type", "title", "firm", "city",
           "country", "fit", "tax_relief", "linkedin", "signal", "signal_date", "signal_url",
           "opener", "review_note"]


def build_row(get):
    g = lambda k: (get(k) or "").strip()
    email, work, fit, name = g("best_email"), g("work_email"), g("fit"), g("full_name")
    first = g("first_name") or (name.split(" ")[0] if name else "")
    email_type = "Work" if email and email.lower() == work.lower() else ("Personal" if email else "")
    signal = g("signal")
    email_check = g("email_check").lower() or "unknown"
    if email_check in BLOCKED_EMAIL_CHECKS:
        email = ""
    out = {
        "status": INITIAL_STATUS, "first_name": first, "full_name": name, "email": email,
        "email_type": email_type, "title": g("title"), "firm": g("firm"), "city": g("city"),
        "country": g("country"), "fit": fit, "tax_relief": g("tax_relief"), "linkedin": g("linkedin"),
        "signal": "" if signal == "None found" else signal, "signal_date": g("signal_date"),
        "signal_url": g("signal_url"), "opener": g("opener"), "review_note": g("review_note"),
    }
    out["email_check"] = email_check
    out["qualifies"] = bool(email) and fit in QUALIFYING_FITS and bool(out["opener"])
    out["row"] = [out[c] for c in COLUMNS]
    if out["qualifies"]:
        out["outcome"] = "Qualified"
    elif email_check in BLOCKED_EMAIL_CHECKS:
        out["outcome"] = "Invalid email"
    elif not email:
        out["outcome"] = "No email"
    elif fit not in QUALIFYING_FITS:
        out["outcome"] = "Poor fit"
    else:
        out["outcome"] = "No opener"
    out["seen_row"] = [out["linkedin"], name, fit, out["outcome"]]
    return out


def handler(context):
    return build_row(context.get_input)
