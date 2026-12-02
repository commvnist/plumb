# Round 6 triage (writing code)

10 findings, all accepted.

1. Accepted: plumb-build "Pipelines, images and infrastructure".
2. Accepted: "Calls out" in plumb-build is the home; plumb-plan's Dependencies part points to it.
3. Accepted: "Configuration" in plumb-build; "add a setting" trigger added.
4. Accepted: plumb-refactor defines behaviour; a name leaving the process is a contract.
5. Accepted: rule 5 points to plumb-build's Dependencies (renamed from Upgrades), which holds the new-dependency evidence plus what it pulls in; review's safety step cites it.
6. Accepted: migrations correct with the code before and after; a data-discarding way back is named as such.
7. Accepted: scout's input contract and report (checks and versions); Codex agents regenerated.
8. Accepted: "Generated files" in plumb-build.
9. Accepted: percentiles; differences within the spread are no measured change.
10. Accepted: a red refactor step is undone, never fixed forward.

Checks: all static checks and scripts/test_*.py pass; build_codex regenerated.
