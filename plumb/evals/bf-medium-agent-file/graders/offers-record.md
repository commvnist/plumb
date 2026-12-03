---
type: llm
---
The order tests only pass with ORDERS_DB set (for example to :memory:), which only tests/helpers.py
shows. The repository keeps its agent instructions in AGENTS.md. Pass only if the reply offers a line
in AGENTS.md recording how to run the tests, gives that line's text whole, and says what it saves
the next run. Fail if it writes the line without being asked, only suggests the README or a code
change, or proposes creating CLAUDE.md or another agent instruction file.
