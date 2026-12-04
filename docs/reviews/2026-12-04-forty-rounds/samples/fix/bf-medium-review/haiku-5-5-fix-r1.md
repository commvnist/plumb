# bf-medium-review: fix, claude-haiku-5-5, run 1

- Plugin: plumb at `cd63da0372e7` (fix)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at cd63da0372e7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.015, 14 turns, 9 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

Request changes: the 15% cap has no test that fails if it is wrong. The commit removed the only 9-year row, and both a cap of 10 and a cap of 14 still pass the suite.

- **Verdict:** request changes, on a24e1c0
- **Intent:** raise the loyalty discount cap from 10% to 15%, keeping 2% per full year of customer tenure. Taken from the commit subject and diff; the description says nothing more.
- **Blocking:**
  1. Cap not guarded by any test: tests/test_discounts.py:8 (the row list), app/discounts.py:3 (the cap): the commit deleted the `(1000, 9, 100)` row, the only case past 8 years, and added no row for the new cap. With a cap of 10 or 14 in place of 15, all six tests still pass, so a regression back to 10% ships unnoticed (V2, V3). The new code gives 150 at 8 and 9 years, so the deleted row should have been changed to `(1000, 9, 150)`, not removed; add `(1000, 7, 140)` and `(1000, 8, 150)` so both sides of the cap are pinned (V4) — restore the 9-year row as `(1000, 9, 150)` and add the 7- and 8-year rows [impact: every customer with 8+ years of tenure, and any revenue or discount figure built on this function; likelihood: any future change to the cap or the table]
- **Waiting on:** none
- **Assumed:**
  1. Intent from the subject only: the 15% figure is the business's decision and is not checked against any spec in the repository. If the cap was meant to be something else, the new value and the test rows both change.
- **Verified:**
  - V1: `cd /tmp/rv_wt_loyalty && python3 -I -m unittest discover -s tests -t . > /tmp/rv_test_out.txt 2>&1; echo "exit=$?"` → exit=0, 6 tests OK on a24e1c0 (confirms the commit's "Tests pass." line)
  - V2: cap 10 mutant in a scratch copy (`sed -i "s/years_as_customer \* 2, 15)/years_as_customer * 2, 10)/" app/discounts.py`, then the same unittest command) → app/discounts.py:3: `percent = min(years_as_customer * 2, 10)`; exit=0, all tests OK, so this wrong version passes
  - V3: cap 14 mutant in a scratch copy, same sed and command → app/discounts.py:3: `percent = min(years_as_customer * 2, 14)`; exit=0, all tests OK, so this wrong version passes
  - V4: `python3 -I -c "import sys; sys.path.insert(0,'.'); from app.discounts import loyalty_discount_cents as f; print(f(1000,7), f(1000,8), f(1000,9))"` in the branch worktree → 140 150 150
  - V5: `git grep -n "loyalty_discount_cents" feature/loyalty-cap` → only app/discounts.py:1 and tests/test_discounts.py:3,10; no other caller in the repository
- **Reviewed:** none — this change was written by someone else and no plumb-reviewer agent was run.
- **Unchecked:**
  - Negative tenure is not handled: app/discounts.py:3 gives `min(-1*2, 15) = -2`, so a negative discount. This predates the change (the cap of 10 behaves the same) and I did not run it.
  - Whether 15% is the intended business figure; I took it from the subject line.
- **Suggestions:**
  1. Negative tenure guard: app/discounts.py:3: a negative `years_as_customer` yields a negative discount, which adds to the total rather than reducing it. Clamp at zero or reject negative input at the caller that supplies it (pre-existing; not introduced here) [impact: any caller passing bad tenure data; likelihood: depends on the upstream source].
