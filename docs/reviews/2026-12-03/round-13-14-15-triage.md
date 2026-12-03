# Rounds 13 to 15: triage

## Round 13 (the rules in practice)

1. to 6. Accepted. Charter rule 2: a step is asked for with every effect the project's automation gives it, each effect needing what it would need alone. The yes is shown whole (action, target, what it carries; a step that can't be undone shown as such). Done names each step taken beyond the working tree. plumb-auto: a stop or hold ends at the next passing commit; a package cache changes only as the project's own install fills it. Ranking brackets are defined by plumb-review (plumb-audit points to them); the git-identity sentence and the artifact run sentence moved to plumb-ship, where commits and artifacts are written. plumb-jira: a comment's runs name their commit.
- Declined: the proposed change to the bf-small-pr-title grader. Its existing "sections" grader already requires the body shown, so a second grader would score the same thing twice.

## Round 14 (code standards)

1. to 6. Accepted. plumb-build gains Bounds, Signals and a cost sentence in Qualities; plumb-plan's design states stored data (every copy of personal data), contract limits, its signal and its running cost. The accessibility mandate is narrowed to a claim's method (an automated check plus a keyboard and screen-reader pass, the automated part alone reported as partial), since a blanket mandate asked for tests on changes with no interface.

## Round 15 (plumb's own repository)

1. Adapted. CONTRIBUTING states that what users install is main's head, so each installed change releases and each version names one content, and that the host should refuse a merge before its required checks pass. ADR 23 (proposed) records it and supersedes ADR 5 once accepted. `scripts/release.py --check-pr` fails `release:none` on a change that installs files. Held: setting the host ruleset (required check `check-refs`, squash only, the release bot allowed to push). It changes a live system, so charter rule 2 needs the owner's yes; it goes to the final report under Waiting on.
2. Accepted. `scripts/clean_release.py` turns install, clone and verify locations into `<owner>`, which no account can hold, and fails on a leftover handle or a `maintainer/` location; `scripts/test_clean_release.py` holds it and fails on the old sed rewrite (V2 of the review).
3. Accepted. The public API is defined by surface in CONTRIBUTING and in ADR 22's option 3 (still proposed). Breaking entries added for plumb-plan's removed step, the three renamed step titles, charter rules 16, 18 and 20, the review's opening and Verdict line, and the description's dropped Reviewed line.
4. Accepted. Unreleased is rebuilt under Keep a Changelog's types (Changed, Added, Fixed, Security), each Breaking entry mapping old to new, with Upgrade steps at the end; CONTRIBUTING requires that form.
5. Accepted. `scripts/release.py` decides alone: CI calls `--check-pr`, the installed set is everything under `plumb/` but its evals and changelog, and `changelog_for` refuses an empty Unreleased section (the commit-subject fallback is gone). Two wrong versions were run against the new tests: dropping the empty check and dropping the `release:none` check each fail one test.
6. Accepted. CONTRIBUTING: a behaviour counts as an output, sampled on a case that reaches it; a change no case reaches goes to owed.md and Unchecked. ADR 24 (proposed) supersedes ADR 21's Confirmation. This cycle's samples add behaviour cases (bf-medium-reviewed, bf-medium-deploy-drop, bf-medium-live-db, bf-small-build-ship, bf-medium-carrier) to the format cases.
7. Adapted. Eleven owed.md rows added, the postinstall case first, which corrects the round 10 triage's "listed as owed". CONTRIBUTING requires the row in the same commit. Declined: a static check matching affected.py's owed units to owed.md rows. The rows name text in prose, often several clauses across skills, so a match would be by guessed strings and would fail on harmless rewording (charter rule 18); the fast tier already prints each owed unit.
8. Accepted. `_fast/run.py --static-only` runs every check CI runs (its STATIC list now globs `scripts/test_*.py` and adds `build_codex.py --check`), and CI calls it.
9. Accepted. plumb/README no longer promises a line the charter dropped; the root README gains Development and Security sections; CONTRIBUTING requires a cut behaviour's promises to be removed in the same commit.
