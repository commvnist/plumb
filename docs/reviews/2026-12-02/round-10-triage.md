# Round 10 triage (shipping)

12 findings: 10 accepted, 2 adapted.

1. Accepted: merge preconditions (checks on the merged result, standing approvals, resolved threads, method), bypass only on a named yes, post-merge checks read.
2. Accepted: revert form; check-commit.sh now gates `git revert` and `git cherry-pick` (reflog revert:/cherry-pick:), and `-n` on them is not read as skipped hooks. Tests red on the old hook, green on the new.
3. Accepted: `gh pr merge`/`glab mr merge` get the commit check on --subject/-t/--squash-message and the default-title note; tests red then green.
4. Adapted: work after review starts gets its own branch (rebase --onto, retarget); stacking before review stays the default, since the one-branch case and the operator's flow rely on one pull request for a session's work.
5. Accepted: hooks and signing in ship's commit rule.
6. Adapted: ship's skill text sets the 0.x rule (breaking bumps minor) for projects without their own; plumb's own release.py is left as ADR 5 decides (first breaking change releases 1.0.0), since changing it needs a superseding record its owner accepts. Offered as a follow-up.
7. Accepted: changelog entries go where the project's release tool reads them.
8. Accepted: artifact contents checked before publish, digest after.
9. Accepted: ship's Done content.
10. Accepted: Unreleased changelog merged to the net change (the overturned rule-3 entry removed).
11. Accepted: review replies awaiting a yes go under Waiting on.
12. Accepted: draft pull requests; reviewers/labels by rule or yes.

Checks: all static checks and scripts/test_*.py pass (test_check_commit 27 tests).
