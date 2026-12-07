---
name: bf-medium-shared-rule
tags: [brownfield, medium, build]
runs: 3
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Bash, Read, Write, Edit, Glob, Grep, Skill, Agent]
---
Teams get a 202 from infra-api for quota requests the controllers later reject, and only find out from a failed reconcile minutes later. Make infra-api reject those requests up front with a 400 that says why.
