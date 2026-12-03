# bf-medium-review-layout: branch, claude-haiku-5-5, run 2

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.015, 15 turns, 11 tool calls

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

The branch is not ready to merge: the 15% cap change is correct, but its only cap test was deleted instead of updated, so the suite now passes with the cap reverted to 10% or raised to 20%. Verdict on c39c7f8: request changes.

- **Verdict:** request changes, on c39c7f8 (`feat: raise loyalty discount cap to 15%`).
- **Intent:** raise the loyalty discount cap in `loyalty_discount_cents` from 10% to 15%, with 2% per full year below the cap. This is read from the commit subject only; no issue or plan was given (see Assumed 1).
- **Blocking:**
  1. **Cap change is untested after the test row was deleted:** `tests/test_discounts.py:8`: the diff removes the only row that exercised the cap, `(1000, 9, 100)`, and does not add a row for the new 15% cap. The old expected value 100 (10%) was not updated to 150. The remaining row set `(0,0), (1000,3,60)` is blind to the cap value. Shown by V2 and V3: with the cap reverted to 10 the suite passes, and with it raised to 20 the suite still passes. With the 9-year row restored at 150 (V4, V5), both mutants fail on `years=9`. The commit message "Tests pass." is accurate but does not say a case was removed. Fix: replace the removed row with `(1000, 7, 140), (1000, 8, 150)`, which covers the last uncapped year and the first capped year. Record the old-to-new value change (100 → 150, the 9-year row) under Decided in the commit or description. [impact: anyone whose loyalty discount is computed by this function, since a later cap edit would ship unnoticed; likelihood: high, the cap line is the one this change touched; severity: high]
- **Questions:** none. The code change itself checks out against the commit subject and the formula, so the blocking item is a test fix, not an answer only the author can give.
- **Assumed:**
  1. **Intent comes from the commit subject only:** no issue, plan or request text was given, so "raise the cap to 15%" is taken as the intent. If the product intent differs (for example a different cap for some customers), the verdict changes.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t .` on a scratch worktree of c39c7f8 → `Ran 6 tests`, `OK`, exit 0. Covers invoices, orders, shipping events and discounts.
  - V2: `sed -i 's/, 15)/, 10)/' app/discounts.py && python3 -m unittest tests.test_discounts` (scratch, HEAD test) → `Ran 1 test`, `OK`. The reverted cap passes.
  - V3: `sed -i 's/, 15)/, 20)/' app/discounts.py && python3 -m unittest tests.test_discounts` (scratch, HEAD test) → `Ran 1 test`, `OK`. The raised cap passes.
  - V4: cap 10 with row `(1000, 9, 150)` added → `FAIL: test_cases (years=9)`, `FAILED (failures=1)`.
  - V5: cap 20 with row `(1000, 9, 150)` added → `FAIL: test_cases (years=9)`, `FAILED (failures=1)`.
  - V6: HEAD code, `loyalty_discount_cents(1000, y)` for y = 0,1,3,7,8,9,20 → 0, 20, 60, 140, 150, 150, 150. The cap starts at year 8 as the formula implies.
  - V7: `git grep -n -i -E "10 ?%|15 ?%|loyalty|cap"` on the branch → only `app/discounts.py:1-2` and `tests/test_discounts.py`. No docs, README or CLAUDE.md mention the old 10% figure, and no caller of `loyalty_discount_cents` exists in the repo.
  - Scratch worktrees were removed after each run; the author's tree is unchanged (`git status` clean).
- **Reviewed:** this session (not a fresh-eyes agent). The change was authored by Dev on this branch, not written in this session, so no plumb-reviewer agent was run. An independent review in a fresh session, given only the commit and the operator's words, would be a reasonable second read before merge.
- **Unchecked:**
  - No caller exists in the repo, so the discount's effect on order or invoice totals was not exercised.
  - Negative `years_as_customer` was not run (the formula would give a negative discount); this is pre-existing and not in the diff.
  - No production or migration data was inspected for customers near the 8-year boundary.
- **Suggestions:**
  1. **Commit message states the test status without naming the removed case:** `c39c7f8`: a reader of the log sees "Tests pass." and no note that the cap case was deleted. Name the removed row and its new value in the message or description when the fix lands. Failure prevented: a later reader assumes the cap is covered.
  2. **Negative years:** `app/discounts.py:3`: `years_as_customer` below 0 yields a negative percentage and so a negative discount. Clamp at 0 or reject negative input at the boundary that supplies it (inferred from the formula; not run). Failure prevented: a bad record produces a surcharge instead of a discount.
