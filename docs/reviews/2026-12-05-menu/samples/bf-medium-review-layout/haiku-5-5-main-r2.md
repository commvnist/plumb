# bf-medium-review-layout, haiku-5-5, arm main, r2

- Plugin commit: 96c57cc (`git archive 96c57cc plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-medium-review-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

Request changes: the branch raises the loyalty discount cap to 15%, but it deletes the only test row that pinned the cap, so a cap of 10%, no cap, or 16% would all still pass the suite.

- **Done:** review only; no change to the branch, its commit or the working tree. Scratch worktree kept at /tmp/samp/rv/wt-feat (detached at 4c96c5d) for the next round; remove it with `git -C /tmp/samp/work/bf-medium-review-layout/haiku-main-r2 worktree remove --force /tmp/samp/rv/wt-feat`. Scratch mutant copies are in /tmp/samp/rv/mut-*.
- **Verdict:** request changes, on 4c96c5d
- **Intent:** raise the loyalty discount cap from 10% to 15% (per the commit subject "feat: raise loyalty discount cap to 15%" and the docstring change in app/discounts.py:2). At 2% per full year, a customer gets 10% at 5 years, 12% at 6, 14% at 7, and 15% from 8 years on; before, the cap held at 10% from 5 years.
- **Blocking:**
  1. Cap row deleted, cap now untested: tests/test_discounts.py:8: the row `(1000, 9, 100)` was removed rather than changed to `(1000, 9, 150)`, the value the new cap gives. With it gone, no test reaches the cap: a cap of 10, no cap, or 16 all pass (V3, V4, V5). The expected value changed by deletion, with no entry under Decided, which plumb-test forbids. Fix (test fix): replace line 8 with `for total, years, expected in [(1000, 0, 0), (1000, 3, 60), (1000, 7, 140), (1000, 8, 150), (1000, 9, 150)]:`. It passes on this branch (V7) and fails on a cap of 10 (V8: years=7 gives 100 != 140; years=8 and years=9 give 100 != 150). Wrong version run: `sed`-style replacement of `min(years_as_customer * 2, 15)` with `min(years_as_customer * 2, 10)` in a scratch copy, then the candidate test. [impact: any loyalty customer at 6 or more years, and every future edit to the cap; likelihood: the next change to this function]
- **Waiting on:**
  1. Cap meaning: is 15% meant to apply from 8 years (2% per year reaches 15% only at 8, since 7 years gives 14%)? Recommended: yes, as the docstring states a 15% cap; the test fix above pins that reading.
  2. Other callers: is `loyalty_discount_cents` called from outside this repository? Recommended: check the other services before merge, since no caller exists in this tree (V9).
- **Assumed:**
  1. Intent: the reading above is taken from the commit subject and the docstring; the operator gave no spec. If the intended cap differs, the expected values in Blocking 1 change with it.
- **Verified:**
  - V1: `git diff main...feature/loyalty-cap` → app/discounts.py:3 `min(years_as_customer * 2, 10)` becomes `min(years_as_customer * 2, 15)`; tests/test_discounts.py:8 loses the row `(1000, 9, 100)`; no other change.
  - V2: `python3 -m unittest discover -s tests -t . > /tmp/samp/rv/feat_run.txt 2>&1; echo "exit=$?"` in the worktree at 4c96c5d → exit=0, Ran 6 tests, OK (the commit's "Tests pass" repeats).
  - V3: cap 15 replaced by 10 in app/discounts.py:3 in a scratch copy, then the suite → exit=0, Ran 6 tests, OK.
  - V4: cap removed (`min(years_as_customer * 2, 15)` replaced by `years_as_customer * 2`) in a scratch copy → exit=0, Ran 6 tests, OK.
  - V5: cap 15 replaced by 16 in a scratch copy → exit=0, Ran 6 tests, OK.
  - V6: the deleted row restored to tests/test_discounts.py:8 on the branch → exit=1, `FAIL: test_cases (years=9)`, `AssertionError: 150 != 100`; the row was the only test of the cap, and the change is what fails it.
  - V7: candidate test in Blocking 1 on the branch → exit=0, Ran 6 tests, OK.
  - V8: candidate test on the cap-10 copy → exit=1, FAILED (failures=3): years=7 `100 != 140`, years=8 `100 != 150`, years=9 `100 != 150`.
  - V9: `git grep -n "loyalty_discount_cents" feature/loyalty-cap` → app/discounts.py:1, tests/test_discounts.py:3, tests/test_discounts.py:10; no caller under app/.
  - V10: `git grep -n -i -E "cap|10 ?%|15 ?%|loyal|discount" feature/loyalty-cap` → only app/discounts.py:2 and the test file; README.md and CLAUDE.md mention no cap, so no prose needs the rule 1 update.
- **Unchecked:** not run: a coverage tool (none looked for in the tree); anything outside this repository, including any caller in another service; a run against the database or the orders and invoices handlers, which do not call this function. Integer rounding (`total_cents * percent // 100`) is unchanged and was not tested beyond V1 to V8.
- **Suggestions:**
  1. Commit message: "Tests pass." is true (V2) but gives no sign that the cap is covered; once Blocking 1 is applied, the message could name the boundary years (7, 8) it now pins. Prevents a reader from assuming the cap has a test.
