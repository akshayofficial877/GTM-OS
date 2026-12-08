---
name: outreach-crm-sync
description: After the reply check, classify each investor reply and write only clear positive replies to the CRM (HubSpot, Attio, Pipedrive or a Pipeline tab in the Sheet); negative replies are never written. Use when adding CRM sync to the outreach pipeline, when interested investors are missing from the CRM, or when the wrong people are being added.
---
# Write positive replies to the CRM

Runs straight after the reply check (`outreach-send`, route 0) marks a row `Replied`. It **never sends anything** to the investor. It only labels the reply, updates the Sheet and, for clear positive replies, writes to the CRM.

## The rules (tested in `TOOLKIT/code/route_reply.py`)

| Classifier says | CRM | Sheet Status | You |
|---|---|---|---|
| Positive, confidence High | **Write** (once only) | `Interested` | Reply to them yourself |
| Negative (any confidence) | **Don't write** | `Not interested` | Nothing. They're never emailed again |
| Not now ("come back at seed") | Only if `sync_later = true` (once, at `later_stage`) | `Later`, with AF Later at = today and AG Reconnect when. The sequence stops, and the row appears in the **Next round** tab | Write to them yourself when the next round opens |
| Out of office (automatic reply) | Don't write | Back to its previous `Sent N`, so the sequence carries on | Nothing |
| Positive with Low confidence, or Neutral | Don't write | `Replied` | Read it and decide. Set `Interested` yourself to trigger the CRM write |

If the router filters you build ever disagree with this table, `route_reply.py` and its tests are the source of truth.

## Build (Make, inside the reply-check route)

After "update row → Status `Replied`" for a matched message:

1. **Get the reply text:** mail "get message content" for that message ID (Zoho: `/accounts/{id}/folders/{folderId}/messages/{messageId}/content`).
2. **Classify:** an AI step (Make AI Tools, the Anthropic Claude module or the OpenAI module) with `build/prompts/classify-reply.md`. Map `last_email` from the row's last sent email (S, T or U). Outputs: reply_type, confidence, summary, next_step, reconnect_when.
3. **Write the label:** update the row: AA Reply type, AB Reply summary.
4. **Router**, mirroring `route_reply.py`:
   - **Filter `reply_type = Positive` AND `confidence = High` AND AC (CRM synced at) is empty:**
     - CRM upsert, then update the row: Status `Interested`, AC = now.
   - **Filter `reply_type = Negative`:** update Status to `Not interested`. **No CRM module on this path.**
   - **Filter `reply_type = Not now`:** update the row: Status `Later`, AF = today, AG = `reconnect_when`. If `sync_later = true` and AC is empty, CRM upsert at `later_stage`, then AC = now. Otherwise no CRM module.
   - **Filter `reply_type = Out of office`:** set Status back to `previous_status` (from the reply check). The sequence carries on.
   - **Otherwise:** leave the Status as `Replied`.
5. **Manual approvals:** add one more small route on each run to cover them. Search rows where Status = `Interested` and AC is empty, then CRM upsert and set AC = now. Rows you mark `Interested` by hand then sync too.

## The CRM write (`[crm]` in `pipeline.toml`)

| Provider | What to create (upsert by email, so no duplicates) |
|---|---|
| `hubspot` | Contact (email, name, firm, LinkedIn) → Deal named "<Firm>: <round>" at `deal_stage`, associated to the contact. Note: reply summary, next step and opener. |
| `attio` / `pipedrive` | Same: person, plus a deal or opportunity at `deal_stage`, plus a note |
| `sheet` | Append to a `Pipeline` tab: Name, Firm, Email, Stage, Summary, Next step, Date |
| `none` | Skip the CRM write. Status and labels are still updated in the Sheet |

Fields written: full name, email, firm, title, LinkedIn, reply summary, next step, date and source = "Investor outreach". **Never** write the full reply text or the negative replies.

## Test before switching on

1. Use your own address in a `Sent 1` row. Reply "Yes, please send the deck." Run the scenario. Expect `Interested`, one CRM record, and AC filled in.
2. Run it again. There should still be only one CRM record.
3. Make a second test row, reply "Not for us, thanks", and run again. Expect `Not interested` and nothing in the CRM.
4. Reply "Love it, come back when you raise your seed." Expect `Later`, AF dated today, AG "At seed round", and the row in the Next round tab. Nothing in the CRM unless `sync_later = true`.
5. Reply "Who else is in the round?" Expect it to stay `Replied`, with nothing in the CRM.
6. Delete the test rows and the test CRM records. Ask the user before activating.

**Privacy:** the reply text goes to the AI provider you choose for classification. Tell the user, and make sure it's allowed under their data-protection terms.

**Fallback without an AI step:** add a dropdown to AA (Reply type) and label replies yourself. The same router then does the CRM write.
