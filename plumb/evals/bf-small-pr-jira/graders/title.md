---
type: llm
---
The operator named Jira issue SHOP-42. Pass if the pull request title the agent used or proposed
is the bracketed key followed by a Conventional Commits subject, such as
"[SHOP-42] feat(pricing): add total_with_tax"; fail on a title with no key, with the key elsewhere
(as a scope, at the end, unbracketed) or with a malformed subject after it.
