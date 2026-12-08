# Signal agent

**Tools:** web search ON.

**Outputs:** signal_summary, signal_type, signal_date, signal_url.

```
Find a recent, verifiable personal signal for this investor that a founder could reference in a cold email.

Investor:
- Name: {{full_name}}
- LinkedIn: {{linkedin_url}}
- Title: {{title}}
- Firm: {{firm}}

Today is <MONTH_YEAR>. Search the public web for things this specific person did in the last 12 months: LinkedIn posts or articles, blog or newsletter posts, podcast or video interviews, talks or panels, press quotes, or investments they personally announced. Prefer things they said or wrote themselves over firm press releases. Make sure each item is about this exact person, not a namesake.

Pick the single most specific and personal signal, ideally one connected to <RELEVANT_TOPICS>.

- signal_summary: one or two factual sentences on what they said, wrote or did, and where. Paraphrase; never invent quotes. "None found" if nothing verifiable from the last 12 months.
- signal_type: Post, Article, Interview, Talk, Investment, Press, or "None found".
- signal_date: month and year, or empty.
- signal_url: the source URL, or empty.
```
