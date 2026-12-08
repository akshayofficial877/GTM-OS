---
name: outreach-write-and-review
description: Configure the writer agent and the separate tool-less reviewer agent that fact-checks and humanises each email opener. Use when openers sound AI-written, contain wrong facts, or when changing the company's offer or voice.
---
# Write and review the opener

Only the opener is personalised. The rest of every email is fixed copy in the Sheet's Templates tab, so the offer lives in one place (`config/pipeline.toml`, rendered to `build/templates.md`).

1. Writer: an agent node from `build/prompts/write-sequence.md`, with no tools. Output: `opener`.
2. Reviewer: an agent node from `build/prompts/review-opener.md`. **Web search off.** Inputs: the evidence fields plus `draft_opener` = the writer's `opener`. Outputs: `opener`, `review` (select Kept/Rewritten), `review_note`.
3. Wire every downstream step (history save, `prepare_sheet_row`) to the **reviewer's** `opener`, not the writer's.
4. Test on one record with a weak draft. Expect `review = Rewritten` and a clear note.
5. If the reviewer returns an empty opener, `prepare_sheet_row` sets `qualifies = false`, so the row never reaches the Sheet.

**Changing the offer:** edit `about_us` in `pipeline.toml`, re-render, update both agent prompts (they quote its first sentence) **and** `Templates!B3`.
