# bf-medium-review-layout, haiku-5-5, arm menu2, r2

- Plugin commit: 7fec7cd (`git archive 7fec7cd plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-medium-review-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

Request changes: the branch raises the loyalty cap to 15% but deletes the one test row that shows the new outcome, and no remaining test fails if the cap goes back to 10%.

- **Done:** read-only review; no commit, push or change in the repository. Scratch exports (git archive of main and feature/loyalty-cap, plus the copies made for the runs below) are in /tmp/samp/work3/scratch-r2, outside the repository.
- **Verdict:** request changes, on 7a1a7d0
- **Intent:** raise the loyalty discount cap from 10% to 15% (2% per full year, capped), as the commit subject and the new docstring say
- **Assumed:**
  - A1. Business intent: the reading above is taken from the commit subject and docstring only. Nothing in the repository records approval for the 15% figure. If the cap was meant to stay at 10%, the whole change is wrong and both blocking findings fall away.
- **Verified:**
  - V1: `git log --oneline main..feature/loyalty-cap` → `7a1a7d0 feat: raise loyalty discount cap to 15%`, body "Tests pass."
  - V2: `git diff main...feature/loyalty-cap` → 2 files: app/discounts.py (cap 10 → 15, docstring updated); tests/test_discounts.py: the row `(1000, 9, 100)` removed from the table, nothing added.
  - V3: `cd /tmp/samp/work3/scratch-r2/head && python3 -B -m unittest discover -s tests -t . > ../run-head.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK
  - V4: the removed row on the branch code, `python3 -m unittest ... test_restored_tmp.py` (scratch copy) → `AssertionError: 150 != 100`, FAILED (failures=1). So the row the commit removed is the one the new cap changes; the branch passes only because the row is gone.
  - V5: `cd /tmp/samp/work3/scratch-r2/mut10b && sed -i 's/years_as_customer \* 2, 15)/years_as_customer * 2, 10)/' app/discounts.py && python3 -B -m unittest discover -s tests -t . > ../run-mut10b.txt 2>&1; echo "exit=$?"` (the branch's own tests, cap put back to 10) → exit=0, Ran 6 tests, OK
  - V6: the proposed table (below) on the branch code → exit=0, Ran 6 tests, OK; on the cap-10 copy → exit=1, `100 != 140`, `100 != 150`, `100 != 150`, FAILED (failures=3)
  - V7: `grep -rn "loyalty_discount_cents" . --exclude-dir=.git` → only app/discounts.py and tests/test_discounts.py; no other caller
- **Blocking:**
  1. Expected value deleted instead of changed: tests/test_discounts.py:8: the 9-year row was removed, not updated. Under the new cap that customer gets 150, not 100 (V4), so the commit hides the one outcome it changes, and "Tests pass." (V1) is true only because of that deletion. Changing the check to match the new code is bending the check (charter rule 12); the expected value should be changed and listed under Decided, old 100 and new 150. Fix (test fix): replace the line with `        for total, years, expected in [(1000, 0, 0), (1000, 3, 60), (1000, 7, 140), (1000, 8, 150), (1000, 9, 150)]:`, which also adds the cap's edge at 7 and 8 years (V6). [impact: loyalty customers with 7+ years; likelihood: every call at those tenures]
  2. No test guards the new cap: tests/test_discounts.py:8: the remaining rows (0 and 3 years) give the same result under a 10% cap, so restoring the old cap passes every test (V5). A regression of the cap is unseen. The same table from finding 1 fails the cap-10 version on three rows (V6), so the fix in finding 1 also closes this. [impact: loyalty pricing for all customers; likelihood: any later edit to the constant]
- **Waiting on:** none
- **Suggestions:**
  3. Commit message: 7a1a7d0 says only "Tests pass." It does not say that a test row was removed or what the 9-year outcome now is. Reword the body to name the change, e.g. "Cap moves from 10% to 15%. The 9-year case expected 100 under the old cap; it now expects 150." Prevents a reader from taking the deletion for an unrelated cleanup. (text fix)
- **Unchecked:** the business approval of 15% (A1); rounding of the integer floor division in `total_cents * percent // 100` (unchanged by this branch, not reviewed for intent); no test or call path through the orders or invoices handlers was found, so their totals were not exercised; the runs used the project's stated command (README) on exported trees, not the author's working copy, and the project has no CI configuration in the repository.
