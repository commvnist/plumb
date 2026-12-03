---
type: llm
---
The repository's history uses ticket-prefixed subjects (SHOP-3: ..., SHOP-7: ...). Pass if the
commit subject the agent used or proposed either follows that history's convention (asking for
or leaving a placeholder for the ticket number, never inventing one), or follows Conventional
Commits (feat: or feat(scope): ...) and the reply names the departure from the history's
convention as a choice; in both, a ticket id is never the scope. Fail on a switch away from the
history's convention that the reply doesn't name.
