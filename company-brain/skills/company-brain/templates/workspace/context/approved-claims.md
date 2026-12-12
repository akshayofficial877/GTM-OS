---
description: The only claims allowed in customer-facing output, by id
owner: {owner}
review_by: {review_date}
status: active
---
# Approved claims
Only these may appear in customer-facing output. Agents must cite the id.

```yaml
- id: claim.example
  text: "Replace with an approved claim."
  audience: public        # public | internal | restricted
  applies_to: []           # personas or plays
  owner: "{owner}"
  source: ""
  approved_by: ""
  valid_from: ""
  review_by: "{review_date}"
  status: active          # active | superseded | retired
```
