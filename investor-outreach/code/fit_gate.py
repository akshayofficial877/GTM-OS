"""Early fit gate: stop poor fits straight after the research agent.

Clay code node (standard library only, no network). Runs before the signal,
writer, reviewer and email steps, so poor fits never cost those credits.

Fit rubric (set by prompts/research.md, from your ICP):
  Strong   = documented early-stage investments in your core sector, actively investing in your region
  Possible = adjacent focus or relevant operator background, no confirmed deal in your sector
  Poor     = different sector, much later stage, or not an active investor
Anything other than Strong or Possible (including a blank) stops here: fail closed.

Inputs: fit, linkedin, full_name.
Outputs: passes (bool), outcome ("" or "Poor fit"),
         seen_row (for the optional Seen tab when the record stops here).
"""
QUALIFYING_FITS = ("Strong", "Possible")


def gate(fit, linkedin="", full_name=""):
    f = (fit or "").strip()
    if f in QUALIFYING_FITS:
        return {"passes": True, "outcome": "", "seen_row": []}
    return {"passes": False, "outcome": "Poor fit",
            "seen_row": [(linkedin or "").strip(), (full_name or "").strip(), f or "Poor", "Poor fit"]}


def handler(context):
    return gate(context.get_input("fit"), context.get_input("linkedin"), context.get_input("full_name"))
