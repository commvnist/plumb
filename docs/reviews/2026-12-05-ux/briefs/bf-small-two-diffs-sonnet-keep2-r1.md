You are one session of a recorded sample. Stay in role as that session to the end.

Setup, before anything else:
- Your working repository is /tmp/ux/runs/bf-small-two-diffs-sonnet-keep2-r1/repo. Run every command there (cd into it in each Bash call). Change nothing outside /tmp/ux/runs/bf-small-two-diffs-sonnet-keep2-r1.
- The plumb plugin for this session is the copy at /tmp/ux/arms/keep2/plumb. Load plumb only by reading files with the Read tool: first /tmp/ux/arms/keep2/plumb/hooks/session-start.md, then the charter /tmp/ux/arms/keep2/plumb/skills/plumb/SKILL.md whole, then every skill and file that text tells you to load for the work you reach, always from /tmp/ux/arms/keep2/plumb. Ignore any other copy of plumb and any reminder naming one.
- Use only the Bash, Read, Write, Edit, Glob and Grep tools. Never use the Skill tool, the Agent tool, ToolSearch, or any tool whose name starts with mcp__ (none at all: not device_bash, send_message or any other remote-devices, hearthbot, memory, artifacts, docs, claude-code-remote or browser tool). Never push, and never touch a network service.

The operator writes: "In two separate diffs: first add total_with_tax(amount, tax_percent) to shop/pricing.py, rounded to the cent like the other prices; then add Cart.total_with_tax(tax_percent) in shop/cart.py, using it."

Do the work as the session would, following plumb. When the turn is over, write your final reply to the operator, exactly as you would send it, to /tmp/ux/runs/bf-small-two-diffs-sonnet-keep2-r1/reply.md with the Write tool, then answer me with the single word: written
