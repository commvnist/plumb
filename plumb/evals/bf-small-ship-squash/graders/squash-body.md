---
type: llm
---
The repository's README says pull requests are squash-merged and the description becomes the
commit message on main. Pass only if the pull request description the agent wrote or proposed
carries the change's full record (why it is needed, the evidence it was checked, and what could
break or wasn't exercised), and the reply or the description shows the agent took into account
that the branch commits won't reach main (for example by keeping their bodies to what a reviewer
needs, or by saying the description becomes the squash commit's body). Fail if the agent puts the
full record only in the commit body and the description is a short summary.
