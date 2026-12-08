"""Early dedupe (runs before paid research).

Clay code node. Inputs:
  linkedin_url     the candidate's LinkedIn URL
  history_lookup   result of looking the candidate up in your history store:
                   either Clay Audiences (default) or the Sheet's "Seen" tab.
                   (audiences_lookup and seen_lookup are accepted as aliases.)
Output: {"is_new": bool}. Standard library only, no network.
"""
import json

# LinkedIn handles of people to never research or contact. Keep this list private.
# With the Seen tab you can add them there instead (Outcome = "Do not contact").
KNOWN = set([
    # "example-handle",
])


def slug_of(url):
    url = (url or "").strip().rstrip("/")
    if "/in/" not in url:
        return ""
    return url.split("/in/")[-1].split("?")[0].lower()


def is_new(url, lookup, known=KNOWN):
    slug = slug_of(url)
    blob = json.dumps(lookup, default=str).lower() if lookup is not None else ""
    seen = bool(slug) and ("/in/" + slug) in blob
    return bool(slug) and slug not in known and not seen


def handler(context):
    lookup = None
    for name in ("history_lookup", "audiences_lookup", "seen_lookup"):
        value = context.get_input(name)
        if value is not None:
            lookup = value
            break
    return {"is_new": is_new(context.get_input("linkedin_url"), lookup)}
