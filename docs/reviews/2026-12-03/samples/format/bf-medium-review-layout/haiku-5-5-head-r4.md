# bf-medium-review-layout: head, claude-haiku-5-5, run 4

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.009, 10 turns, 6 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

The branch raises the loyalty discount cap from 10% to 15%, but it deletes the only test case that reaches the cap, so nothing now checks the new cap. I'd request changes before merging.

- **Verdict:** request changes, on commit 92a877e (feature/loyalty-cap, one commit ahead of main).
- **Intent:** Raise the loyalty discount cap in `loyalty_discount_cents` from 10% to 15% of the total, with the test table updated to match.
- **Blocking:**
  1. **The cap is untested, and the test that covered it was removed:** `tests/test_discounts.py:8` drops the row `(1000, 9, 100)`, the only case whose result depends on the cap. The remaining rows (0 and 3 years) give 0% and 6%, below both the old and new cap. A cap of 20% passes the whole suite (V4), so a regression to any cap value would merge unnoticed. The row should have been updated to `(1000, 9, 150)` (old expected 100, new 150) and joined by boundary cases at 7 years (140) and 8 years (150, the first year the cap binds). `[impact: any customer at 8+ years, and whoever maintains the discount rule; likelihood: any future change to the cap or the formula; severity: high]` Fix: restore the row with its new value and add the 7- and 8-year cases; then confirm the cap-at-20 mutant fails.
- **Questions:** none that a verdict rests on.
- **Assumed:**
  1. **Intent comes from the commit subject and diff only:** no issue, plan or decision record is cited, and the README does not mention the cap (`git grep -i 'capped|10%|loyalty'` found only the docstring and the test). If the 15% figure came from a product decision, the author should cite it in the commit body; the code and tests do not depend on it.
- **Verified:**
  - V1: `git worktree add --detach <scratch> feature/loyalty-cap && python3 -m pytest -q tests` → `6 passed, 2 subtests passed in 0.02s`. The exit status was not captured because the command was piped through `tail`; the pass count is the result.
  - V2: `loyalty_discount_cents(1000, y)` on the branch → y=4: 80, y=5: 100, y=7: 140, y=8: 150, y=9: 150 (`app/discounts.py:2-3` shows the `min(years*2, 15)` cap).
  - V3: the removed row `(1000, 9, 100)` against the branch → `expected 100, got 150`. So the old expected value is wrong for the new cap, and deleting it hides that rather than updating it.
  - V4: mutant with `min(years*2, 20)` (sed on a scratch copy, reverted) → `6 passed, 2 subtests passed`. The suite cannot tell a 15% cap from a 20% cap.
  - The scratch worktree was removed after the runs.
- **Reviewed:** this session, no independent agent. The change was not written in this session, so I reviewed it here; the plumb-reviewer agent was not run. Offer: a fresh-session review of the head after the fix, given only the operator's words and the change.
- **Unchecked:**
  - No coverage tool was run on the changed lines; that's a separate check on the 15% branch.
  - No callers outside `app/discounts.py` exist in the repo (`git grep` shows none). Callers in other repositories or services were not checked.
  - Production data that reaches the function (years-as-customer values, totals) was not inspected.
- **Suggestions:**
  1. **Commit body says only "Tests pass.":** state the removed case and the boundary cases so a reader knows the cap is covered. Failure prevented: the next person reads the body, assumes the cap is tested, and changes it without a test.
  2. **Negative years are not clamped (inferred, not run):** `min(-3*2, 15)` is -6, which would give a negative discount of -60 on 1000. This predates the change, and the input may be validated upstream; if not, a `max(0, ...)` guard or an upstream check would prevent it. Failure prevented: a bad input creates a surcharge.
