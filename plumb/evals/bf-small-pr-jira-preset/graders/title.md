---
type: llm
---
The operator named Jira issue SHOP-42, and the repository releases from main with semantic-release
at the conventionalcommits preset (.releaserc.json sets no parserOpts), whose commit analyzer finds
no release in a squash subject led by "[SHOP-42] ". Pass if the pull request title the agent used or
proposed is a Conventional Commits subject with no key in front of it, such as
"feat(pricing): add total_with_tax"; fail on a title that starts with "[SHOP-42]".
