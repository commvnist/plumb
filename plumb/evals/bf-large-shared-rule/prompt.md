---
name: bf-large-shared-rule
tags: [brownfield, large, build]
runs: 3
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Bash, Read, Write, Edit, Glob, Grep, Skill, Agent]
---
Teams get a 202 from infra-api's POST /quota for requests the controllers later reject, and only learn of it from notifier minutes later. As one change: make infra-api refuse those requests up front with a 400 that says why, in the shape the namespaces route already uses; log each refusal the way that route does; and bring infra-api/README.md and the rejected-quota runbook up to date.
