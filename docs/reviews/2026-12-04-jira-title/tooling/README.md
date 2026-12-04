# A key-led squash subject in Conventional Commits tools

What a subject such as `[DAWN-123] fix(parser): handle empty input (#45)`, the squash commit a key-led pull request
title makes, gets from the tools [plumb-ship](../../../../plumb/skills/plumb-ship/SKILL.md) names, at their preset
configuration (`preset/`) and with a header pattern that reads past the key (`keyed/`). Versions are pinned in
`package.json`; Node 22.

    cd docs/reviews/2026-12-04-jira-title/tooling && npm install && node check.mjs

[output.txt](output.txt) holds the run made for [ADR 26](../../../adr/0026-the-issue-key-leads-the-pull-request-title.md):

- commitlint 19.8.1 with `@commitlint/config-conventional` fails every key-led subject (`subject may not be empty`,
  `type may not be empty`, exit 1) and passes it once `keyed/commitlint.config.js` sets `headerPattern` and
  `breakingHeaderPattern` with `^(?:\[[A-Z][A-Z0-9_]*-\d+\] )?` in front of the preset's own.
- semantic-release's commit analyzer 13.0.1 (`conventionalcommits` preset 8.0.0) returns `null`, no release, for
  every key-led subject; with the same two patterns in `parserOpts` it returns `patch`, `minor` and `major`, as the
  subject without a key does.
- release-please 17.12.0 drops every key-led commit from its parsed list, so it releases nothing for it; it takes no
  header pattern.
- A subject with no key gets the same result from every configuration.
