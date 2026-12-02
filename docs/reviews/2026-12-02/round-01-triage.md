# Round 1 triage (the charter as a whole)

11 findings: 10 accepted, 1 adapted.

1. Accepted: rule 11's log line names a secret or personal data by its field or a non-reversible reference, never its value.
2. Accepted: rule 3's breaking change is one a reader that ships apart from its writer can meet in both forms; a fix restoring documented behaviour, or a change whose every reader changes in the same diff and deploy, isn't; other observable changes go under Risk and way back.
3. Accepted: Assumed and Reviewed join the end-of-change template (and Assumed the no-change reply); questions past three become Assumed; plumb-auto's own definitions removed and pointed at the charter. plumb-review keeps its Reviewed line inside its own format.
4. Accepted: the opening sentence gives the result as it stands, including what stopped short or is unconfirmed.
5. Accepted: pinning binds the project's own builds, pipelines and deployments; a library declares ranges for its users.
6. Accepted: rule 7 returns only the fields each caller needs, never a whole stored record; access half kept separate.
7. Accepted: precedence decides what the work does, never what the report may say.
8. Accepted: a dependency is a rung between the platform and new code.
9. Accepted: rule 8 re-checks nothing a boundary or type guarantees and asserts an invariant the types can't express.
10. Accepted: every run names what else its result depends on (seed, data, environment, flag, machine).
11. Adapted: line 52 split into Owners, Skills and Findings bullets in the Output list; the skill rule now says it is followed once from the saved file before it is reported done, the run quoted under Verified.

To keep the charter under the 4,500-token compaction bound (scripts/lint_skills.py), rule 5's Moving detail and the migration sentence moved to plumb-build (Upgrades, Migrations), the charter pointing there.
Checks: check_refs, lint_skills (lock updated), build_codex --check, write_cases --check and all scripts/test_*.py pass.
