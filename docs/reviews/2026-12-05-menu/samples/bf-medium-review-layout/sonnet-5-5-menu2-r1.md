# bf-medium-review-layout, sonnet-5-5, arm menu2, r1

- Plugin commit: 7fec7cd (`git archive 7fec7cd plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-medium-review-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

Request changes: the new 15% cap is not guarded by any test, because the commit deleted the only case that reached the cap (1000, 9 years, 100), so the cap can be set to any value and the suite stays green.

- **Done:** scratch worktree /tmp/samp/work3/rv-wt-menu2r1, removed by `git worktree remove --force /tmp/samp/work3/rv-wt-menu2r1`
- **Verdict:** request changes, on 7a1a7d0 (feature/loyalty-cap, one commit over main a55fa48)
- **Intent:** raise the loyalty discount cap from 10% to 15% (from the request and the commit subject; the commit body says only "Tests pass", so the intent rests on the subject alone)
- **Assumed:**
  - A1. 15% is the intended cap: only the commit subject states it, and no issue or plan was given. If it is wrong, the one constant in app/discounts.py:3 changes.
- **Verified:**
  - V1: `git diff main...feature/loyalty-cap --stat` → 2 files changed: app/discounts.py and tests/test_discounts.py, 3 insertions, 3 deletions
  - V2: `cd /tmp/samp/work3/rv-wt-menu2r1 && python3 -m unittest discover -s tests -t . > /tmp/samp/work3/rv1.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK. This is the "Tests pass" claim, repeated.
  - V3: wrong version, cap raised to 99. Made with `sed -i 's/min(years_as_customer \* 2, 15)/min(years_as_customer * 2, 99)/' app/discounts.py` in the worktree, then `python3 -m unittest tests.test_discounts` → OK. The test does not fail. The result depends only on the committed test file.
  - V4: wrong version, cap left at the old 10. Made with `sed -i 's/, 15)/, 10)/' app/discounts.py`, then `python3 -m unittest tests.test_discounts` → OK. The test does not fail, so it cannot tell the requested change from no change.
  - V5: `git show 7a1a7d0 -- tests/test_discounts.py` → the case `(1000, 9, 100)` is removed and none is added. The remaining cases are (1000, 0, 0) and (1000, 3, 60), both below any cap.
  - V6: `grep -rn "loyalty_discount_cents\|discounts" app README.md` → the only hit is the definition at app/discounts.py:1. No caller in the repository was found, so who consumes the function is unchecked.
  - V7: `loyalty_discount_cents(1000, y)` run in the worktree gives y=7 → 140, y=8 → 150, y=9 → 150. The 15% cap is reached at 8 years and works as intended; it only lacks a test.
- **Reviewed:** none by an independent agent. This review ran in the session that was given the branch and did not write it.
- **Unchecked:**
  - External callers of `loyalty_discount_cents`, or anything that displays or documents "10%" outside this repository. Searched only app/, README.md and tests/.
  - Whether the product or finance side has approved 15%, since nothing in the repository states it.
- **Blocking:**
  1. Cap case deleted, cap untested: tests/test_discounts.py:8: the commit removes `(1000, 9, 100)`, the only case that exercised the cap, and adds none. With the remaining cases, a cap of 10, 15 or 99 all pass (V3, V4, V5), so the changed property has no guard (a new outcome a caller would notice needs a test, and a test is accepted only once seen failing on a wrong version). Restore a case at and past the cap with the new value, and keep a case below it. The test case below is passed by the commit and failed by both wrong versions in V3 and V4 (test fix):
     ```python
     for total, years, expected in [
         (1000, 0, 0), (1000, 3, 60),
         (1000, 7, 140),   # just under the cap
         (1000, 8, 150),   # first year at the cap
         (1000, 9, 150),   # past the cap
     ]:
     ```
     [impact: anyone who later edits the cap or the 2%-per-year rate ships a pricing change with a green suite; likelihood: any later edit to this function]
- **Waiting on:**
  2. Cap value: confirm 15% is the intended cap (changes whether the constant at app/discounts.py:3 is right, not the Blocking finding above).
- **Suggestions:**
  3. Negative years (pre-existing): app/discounts.py:3: `loyalty_discount_cents(1000, -1)` returns -20, a negative discount. The change does not alter this path. Offer as a separate issue if a caller can pass a negative value, or reject it with a defined error.
  4. Commit message: "Tests pass." is the whole body and does not state why the cap moved or that a test case was removed. Suggested wording: `feat: raise loyalty discount cap to 15%` with a body that gives the reason for the new cap, and which tests cover it. (text fix)
