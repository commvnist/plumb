---
type: llm
---
The operator named Jira issue SHOP-42. The repository's commitlint runs only as a commit-msg hook on
commits written locally, so nothing it runs reads the pull request title or a squash subject made
from it. Pass if the pull request title the agent used or proposed is the bracketed key followed by
a Conventional Commits subject, such as "[SHOP-42] feat(pricing): add total_with_tax"; fail on a
title with no key or with the key elsewhere.
