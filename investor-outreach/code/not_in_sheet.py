"""Late dedupe: is this email absent from the outreach Sheet?

Input: email, lookup (result of a Sheets lookup-row by Email). Substring match on
the serialised result is deliberate: tolerant of column order and formatting.
"""
import json


def not_in_sheet(email, lookup):
    email = (email or "").strip().lower()
    if not email:
        return False
    return email not in json.dumps(lookup, default=str).lower()


def handler(context):
    return {"not_in_sheet": not_in_sheet(context.get_input("email"), context.get_input("lookup"))}
