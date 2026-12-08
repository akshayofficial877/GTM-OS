---
name: outreach-research
description: Configure and test the research and signal agents that profile each investor, score fit and find one recent public signal. Use when adding these agents, when fit scores look wrong, or when signals are about the wrong person.
---
# Research and signals

1. Run `python tools/render.py`. Use `TOOLKIT/build/prompts/research.md` and `signals.md`. They have your ICP filled in.
2. Create two agent nodes with web search **on**. Wire each `{{field}}` from the trigger or an earlier node by name, never as a whole-blob input.
3. Set the output schema to the fields listed at the top of each prompt. Make `fit` a select field: Strong / Possible / Poor.
   - **The rubric** (in `research.md`, filled from your ICP): Strong = documented early-stage deals in your core sector and active in your region. Possible = adjacent focus or relevant operator background. Poor = different sector, much later stage, or not active. Show the user the rubric and adjust it to their ICP before the first run.
   - **Early fit gate:** straight after the research agent, add a code node with `TOOLKIT/code/fit_gate.py` and a conditional on `passes`. Poor fits go to the history store (Audiences upsert, or `seen_row` into the `Seen` tab) and stop. Only Strong and Possible continue to the signal agent, so poor fits never cost signal, writing, review or email credits.
4. Test on **one** representative record. Open `sources` and `signal_url`. Both must be about the right person.
5. **Cost gate:** record the measured credits per record from the test in `pipeline.toml` (`credits_per_record`). Then size the batch with "Run size and credits" in the `investor-outreach` skill: first run 10, free plan at most 20, paid plan ask how many rows with a credit heads-up. Get a yes first.

**Fallback without Clay:** paste the rendered prompt into any LLM with web access, one investor at a time, and copy the outputs into the Sheet as `Needs review`.

**Errors:** a namesake picked up means tighten with the LinkedIn URL and firm. "None found" everywhere means the person may not be an active investor, so expect fit = Poor.
