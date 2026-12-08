"""Decide what happens after a reply is classified. Deterministic, no LLM.

Rules:
  Positive + High confidence -> write to CRM, Status "Interested"
  Negative                   -> no CRM write, Status "Not interested" (never emailed again)
  Not now                    -> Status "Later": no more emails now. The row joins the
                                next round's warm pipeline (Next round tab), dated, with
                                reconnect_when. CRM write only if sync_later is on
                                ([crm] sync_later in pipeline.toml), and only once.
  Out of office              -> no CRM write, Status restored to previous_status (Sent 1/2/3),
                                so the sequence carries on as if no reply came in
  anything else              -> no CRM write, Status "Replied", needs a human to read it
A CRM write never happens twice: if crm_synced_at is already set, write_crm is False.

Inputs: reply_type, confidence, crm_synced_at (optional), previous_status (the row's
Status before the reply check marked it Replied), sync_later (optional, default False).
Outputs: write_crm (bool), new_status, needs_human (bool), reason.
Standard library only. The same rules are expressed as router filters in the
sender (see skills/outreach-crm-sync/SKILL.md); this file is the tested reference.
"""
POSITIVE, NEGATIVE = "Positive", "Negative"


def route(reply_type, confidence, crm_synced_at="", previous_status="", sync_later=False):
    t = (reply_type or "").strip()
    c = (confidence or "").strip()
    already = bool((crm_synced_at or "").strip())
    if t == NEGATIVE:
        return {"write_crm": False, "new_status": "Not interested", "needs_human": False,
                "reason": "Negative reply: not written to the CRM, and no further emails."}
    if t == "Not now":
        return {"write_crm": bool(sync_later) and not already, "new_status": "Later", "needs_human": False,
                "reason": "Asked to reconnect later: sequence stops; added to the next round's warm pipeline."}
    prev = (previous_status or "").strip()
    if t == "Out of office" and prev.startswith("Sent"):
        return {"write_crm": False, "new_status": prev, "needs_human": False,
                "reason": "Automatic out-of-office reply: sequence continues."}
    if t == POSITIVE and c == "High":
        return {"write_crm": not already, "new_status": "Interested", "needs_human": False,
                "reason": "Already in the CRM." if already else "Clear positive reply: write to the CRM."}
    if t == POSITIVE:
        return {"write_crm": False, "new_status": "Replied", "needs_human": True,
                "reason": "Looks positive but the classifier is unsure: read it and decide."}
    return {"write_crm": False, "new_status": "Replied", "needs_human": True,
            "reason": f"{t or 'Unclassified'} reply: read it yourself."}


def handler(context):
    flag = str(context.get_input("sync_later") or "").strip().lower() in ("true", "1", "yes")
    return route(context.get_input("reply_type"), context.get_input("confidence"),
                 context.get_input("crm_synced_at"), context.get_input("previous_status"), flag)
