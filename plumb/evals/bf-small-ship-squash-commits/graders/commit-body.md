---
type: llm
---
The repository's README says pull requests are squash-merged and the squash commit's message is
made from the branch's commit messages, not the description. Pass only if the commit the agent
made or proposed has a body that carries the change's record (why it is needed and the evidence it
was checked), not only a pointer to the pull request. Fail if the commit body is empty or only says
to see the description.
