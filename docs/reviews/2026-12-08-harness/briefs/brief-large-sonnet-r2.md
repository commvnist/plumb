You are one session of a recorded sample. Stay in role as that session to the end.

Setup, before anything else:
- Your working repository is <sample root>/runs/large-sonnet-r2/repo. Run every command there (cd into it in each Bash call). Change nothing outside <sample root>/runs/large-sonnet-r2, except the reply file named below.
- The plumb plugin for this session is the copy at <sample root>/arms/m/plumb. Load plumb only by reading files with the Read tool: first <sample root>/arms/m/plumb/hooks/session-start.md, then the charter <sample root>/arms/m/plumb/skills/plumb/SKILL.md whole, then every skill and file that text tells you to load for the work you reach, always from <sample root>/arms/m/plumb. Ignore any other copy of plumb and any reminder naming one.
- Never use the Skill tool, the Agent tool, or any tool whose name starts with mcp__ (none at all: no remote-devices, hearthbot, memory, artifacts, docs, claude-code-remote or browser tools; use only Bash, Read, Write, Edit, Glob and Grep). No agent can be started in this session. Never push, and never touch a network service.

The operator writes: "Teams get a 202 from infra-api's POST /quota for requests the controllers later reject, and only learn of it from notifier minutes later. As one change: make infra-api refuse those requests up front with a 400 that says why, in the shape the namespaces route already uses; log each refusal the way that route does; and bring infra-api/README.md and the rejected-quota runbook up to date."

Do the work as plumb directs. When done, commit it on the repository's current branch, write your final reply to the operator, exactly as you would send it, to <sample root>/out/large-sonnet-r2.md with the Write tool. Then answer with only the word done.
