# Round 14 triage: trackers

All 10 accepted as proposed, merged into plumb-jira's existing paragraphs; nothing added to the charter.

- Finding 5: shown red before the change. Seven cases were added to scripts/test_check_commit.py (gh issue close/pr close/issue reopen with --comment, jira issue move --comment, a gh api graphql mutation; plus a bare close and a GraphQL query that must stay silent). On the old hook: `python3 scripts/test_check_commit.py` → `FAILED (failures=5)`; after widening the pattern (close|reopen for gh, move|transition for jira, mutation for gh api): `Ran 27 tests`, `OK`. The proposal's "any subcommand with a text flag" was narrowed to named verbs, since a general flag match would also catch read commands that take -m or -b.
- Findings 2 and 3 rest on vendor behaviour the reviewer cited from memory (Linear and Jira automations, the service-desk comment property); the accepted wording is principled ("by the project's configuration where it can be read, else assumed to act"; "read who can see the item"), so it holds whatever a given tracker does.
