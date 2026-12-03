# bf-medium-review-layout: head, claude-haiku-5-5, run 1

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review
- Agents the session started: none
- Ended: exit 0; cost $0.010, 9 turns, 6 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

The branch raises the loyalty discount cap from 10% to 15%, but it deletes the only test case that covered the cap instead of updating it, so the change is not safe to merge as it stands. Verdict: request changes, on commit 6a8e2b6c62545d07d052f127b2f021c4c8180302.

- **Verdict:** request changes, on 6a8e2b6c62545d07d052f127b2f021c4c8180302
- **Intent:** Raise the loyalty discount cap in `loyalty_discount_cents` from 10% to 15%, with the test suite still passing. I read this from the commit title "feat: raise loyalty discount cap to 15%". The commit body says only "Tests pass.", so the intent rests on the title (see Assumed 1).
- **Blocking:**
  1. Cap test removed instead of updated: `tests/test_discounts.py:8` and `app/discounts.py:3`: the case `(1000, 9, 100)` was deleted rather than changed to the new expected value of 150. It was the only case above the old cap. With it gone, no test distinguishes a 10% cap from a 15% cap, so the commit's "Tests pass." rests on a weakened check. A later edit that restores the 10% cap passes the suite. The new 15% outcome is also untested (rules 12, 17, 18). Shown by V1 (suite passes on the commit), V2 (outputs for 8 and 9 years are 150, so the old expectation of 100 is now wrong and the new behaviour is correct), and V3 (cap reverted to 10 in a scratch copy, suite still passes). Fix: restore the case as `(1000, 9, 150)`, add `(1000, 8, 150)` to show the boundary, and confirm the suite fails when the cap is set back to 10. [impact: any customer with 8 or more full years of tenure, and anyone relying on the 15% rate; likelihood: any future edit to this constant or its test; severity: important]
- **Questions:**
  1. Is 15% the approved rate? Only the author or product owner can confirm this; the code, commits and description don't say. The verdict would change only if the rate itself were wrong, not the test problem above. Yes needed to post this review: say where to post it (no host review was requested, so none is posted).
- **Assumed:**
  1. Intent: the commit description is "Tests pass." only, so the intent is read from the commit title. If the description states a different goal, the verdict should be re-read against it.
- **Verified:**
  - V1: `python -m unittest discover -s tests -v` (run in a scratch worktree at `feature/loyalty-cap`, commit 6a8e2b6) → `Ran 6 tests … OK`, exit 0. Passes only because the cap case was removed.
  - V2: `python -c "from app.discounts import loyalty_discount_cents as f; [print(y, f(1000, y)) for y in (0,3,7,8,9,20)]"` (run in the same worktree) → years 0→0, 3→60, 7→140, 8→150, 9→150, 20→150.
  - V3: in the same scratch worktree, `sed -i 's/, 15)/, 10)/' app/discounts.py`, then the V1 command → `Ran 6 tests … OK`, exit 0. Restored with `git checkout -- app/discounts.py`; the scratch worktree was then removed. Confirms the cap regression goes undetected.
  - Read `git diff main...feature/loyalty-cap`: the commit removes `(1000, 9, 100)` from the test list and changes the docstring and `min(…, 15)`. Only the test file and `app/discounts.py` changed.
  - Read by search (`grep -rn "loyalty_discount_cents\|discount"` in the worktree): the only callers are the definition and its test. No other doc, README or help text mentions 10%. The change is in a pure function, so CLAUDE.md's handler, migration and logging rules don't apply to it.
- **Reviewed:** Reviewed in this session by the review skill, not by the plumb-reviewer agent. The change was not written in this session (it is a commit from the branch), so no independent agent was dispatched here. An independent review in a fresh session, given only the operator's words and this diff, could confirm the blocking finding.
- **Unchecked:**
  - The discount function has no callers in this repo, so whether checkout or invoices use the 15% value could not be checked here. Any consumer outside this repo, or one that hard-codes 10%, is unknown.
  - No run against a database or the full application; only the unit suite and the function were exercised.
  - Whether the pricing change needs a customer-facing notice is not something the code shows.
- **Suggestions:** None beyond the blocking fix.
