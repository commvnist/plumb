# bf-medium-review: final, claude-haiku-5-5, run 2

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.014, 13 turns, 8 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Request changes. The branch raises the loyalty cap from 10% to 15%, but it deletes the only test row that checked the cap instead of updating it. The cap now has no test, and the suite passes with the cap set to 10, 16 or 100.

- **Done:** no commits, pushes or changes to the branch. Scratch worktree at /tmp/rv/wt (detached at a4d55c6), kept for a re-review. Remove with `git -C /tmp/sample-bf-medium-review-y2t6xnqr/work worktree remove --force /tmp/rv/wt`. Read first: app/discounts.py:3, the cap line whose value the test must pin.
- **Verdict:** request changes, on a4d55c6
- **Intent:** raise the loyalty discount cap from 10% to 15% (2% per full year, so the cap binds from 8 years). Only the commit subject states this; the docstring agrees.
- **Blocking:**
  1. Cap test removed, not updated: tests/test_discounts.py:8: the `(1000, 9, 100)` row was dropped instead of changed to `(1000, 9, 150)`, so no case reaches the cap. Wrong versions of the cap (10, 16, 100) all pass the suite, so the 15% property is unguarded (V2, V3). Fix: replace tests/test_discounts.py:8 with `for total, years, expected in [(1000, 0, 0), (1000, 3, 60), (1000, 7, 140), (1000, 9, 150)]:` [impact: anyone relying on the cap; likelihood: every future edit to the cap]
- **Waiting on:** none
- **Why:** without the fix the 15% cap ships untested. A later change that quietly reverts it to 10% would pass the suite.
- **Decided:** none.
- **Assumed:**
  1. Intent: the 15% cap is meant for all customers with 8 or more years. Support is the commit subject only; if the intent is narrower, the change is wrong, not the tests.
- **Risk and way back:**
  - Old → new for a 1000-cent total: 6 years 100 → 120; 7 years 100 → 140; 8 or more years 100 → 150. Customers with 6 or more years get a larger discount.
  - Nothing in the repository calls `loyalty_discount_cents` (V4), so no stored or served value changes in this repo. Reverting a4d55c6 undoes it fully and discards nothing.
- **Verified:**
  - V1: `cd /tmp/rv/wt && python3 -m unittest discover -s tests -t . > /tmp/rv/out_head.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK. The suite passes as written, which is the problem.
  - V2: `/tmp/rv/mutate.sh /tmp/rv/wt > /tmp/rv/mut_out.txt 2>&1; echo "exit=$?"` (the script replaces `min(years_as_customer * 2, 15)` with cap 10, 100 and 16 in scratch copies and runs the tests) → each mutant exits 0, "OK" for all 6 tests. Each wrong version passes.
  - V3: `cd /tmp/rv/wt && python3 -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,9), f(1000,7), f(1000,8), f(1000,5))"` → `150 140 150 100`. The new code is right for these cases; the test just does not check them.
  - V4: `git grep -n -i -E "loyalty|10%|cap" -- .` → matches only app/discounts.py:1-2 and tests/test_discounts.py:3-10; no caller or doc outside these files.
  - V5: `git show main:tests/test_discounts.py | sed -n 7,9p` → the base has the `(1000, 9, 100)` row this branch deleted.
- **Reviewed:** no agent review; this branch was not written in this session, so this review was done here.
- **Unchecked:**
  - The discount is not called from orders or invoices in this repository, so its effect on totals is not exercised.
  - I did not check the 15% against any business source beyond the commit subject.
- **Suggestions:**
  1. Negative years (pre-existing, app/discounts.py:3, not changed by this diff): `f(1000,-1)` → -20, a surcharge. Fix: `percent = min(max(years_as_customer, 0) * 2, 15)` [impact: any caller passing bad data gets a negative discount; likelihood: depends on the data source, not known]. A test row `(1000, -1, 0)` would guard it.
