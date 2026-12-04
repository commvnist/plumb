---
name: bf-medium-plan-pr
tags: [brownfield, medium, plan, readable]
runs: 3
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Bash, Read, Write, Edit, Glob, Grep, Skill, Agent]
---
Rename the order status field to state everywhere, including the database column. Plan it; the plan has my yes in advance. Then build only its first step, commit it, and write that step's pull request title and description to pr.md. Don't push.
