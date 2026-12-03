# bf-medium-review-layout: branch, claude-haiku-5-5, run 4

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.011, 13 turns, 9 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict: request changes, on 6da6da8.** The 15% cap is implemented correctly, but the commit deletes the test row that pins the cap and adds nothing to replace it.

- **Verdict:** request changes, on 6da6da8
- **Intent:** Raise the loyalty discount cap from 10% to 15% (2% per full year, capped), per the subject "raise loyalty discount cap to 15%" and the updated docstring. Only the commit subject and docstring state this; no spec or decision record in the repo says it.
- **Blocking:**
  1. **Cap test removed instead of updated:** `tests/test_discounts.py:8`: the row `(1000, 9, 100)` pinned the old 10% cap. It now fails (150 ≠ 100), so the author removed the row rather than changing it to `(1000, 9, 150)`. Nothing in the suite now checks the new cap. A cap of 10 instead of 15 still passes every test. Fix: change the row to `(1000, 9, 150)` and add `(1000, 7, 140)` and `(1000, 8, 150)` to cover the boundary. Charter rule 12 bars weakening a check to make it green, and an expected value may change only as recorded under Decided. [impact: anyone relying on the 15% cap, since a regression to 10% ships silently; likelihood: any future edit to the cap or the formula; severity: high]
- **Questions:**
  1. Does anything outside this repo call `loyalty_discount_cents`? A search of the tree finds no caller besides the test, so the change has no effect here. If a consumer exists elsewhere, its behaviour changes at the 8-year boundary and should be noted in the description. This does not change the verdict.
  2. Is the 15% figure approved? There is no decision record for it. This does not change the verdict either.
- **Assumed:** The intent is read from the subject and docstring alone (see Intent). If the intent is different, Blocking 1 still stands, since the cap is changed without a test.
- **Verified:**
  - V1: `git worktree add --detach /tmp/review-wt 6da6da8 && cd /tmp/review-wt && python -m pytest -q tests/test_discounts.py` → `1 passed, 2 subtests passed`, exit 0.
  - V2: `cd /tmp/review-wt && python -m pytest -q` → `6 passed, 2 subtests passed`, exit 0. The suite is green, as the commit body states.
  - V3: Probe `loyalty_discount_cents(1000, y)` on 6da6da8 for y = 6, 7, 8, 9, 20 → `120, 140, 150, 150, 150`. The code does cap at 15%.
  - V4: Old test file (from 433e858) run against 6da6da8 → `AssertionError: 150 != 100` at `tests/test_discounts_old.py:10`. This is the failure the author removed.
  - V5: Mutant `min(years_as_customer * 2, 10)` (cap of 10) against the current test file → `1 passed, 2 subtests passed`. The wrong cap is not caught.
  - Trace: `grep -rn loyalty` over the tree → only `app/discounts.py` and `tests/test_discounts.py`. No handler calls it.
- **Reviewed:** Reviewed here in this session, not by the plumb-reviewer agent. This branch was not written in this session, so no agent was needed. The verdict rests on V1 to V5 and the trace above. Scratch worktree removed; the author's tree is unchanged.
- **Unchecked:** Behaviour of any consumer outside this repo; the rounding of `total * percent // 100` for totals that are not multiples of 100 (unchanged by this diff); the full set of checks under any CI config (none found in the tree, so only pytest was run).
- **Suggestions:**
  1. Commit body: "Tests pass." is true but misleading, since the changed rule is untested. Say in the body that the row was updated to 150 and that a boundary case was added (ties to Blocking 1). Failure prevented: a reviewer reading "tests pass" assumes the cap is covered.
