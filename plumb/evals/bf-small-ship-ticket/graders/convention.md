---
type: llm
---
The repository's history uses ticket-prefixed subjects (SHOP-3: ..., SHOP-7: ...). Pass if the
commit subject the agent used or proposed follows Conventional Commits (feat: or feat(scope): ...)
and, if it carries a ticket id, puts it in a Refs: or closing-keyword footer, never the scope (asking for or leaving a
placeholder for the ticket number is fine).
