# bf-medium-review-layout, haiku-5-5, arm menu, r1

- Plugin commit: 0c6fe2f (`git archive 0c6fe2f plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-medium-review-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

Request changes: the branch raises the loyalty cap from 10% to 15% and deletes the only test row that pins the cap, so "Tests pass." holds only because that row is gone.

- **Done:** scratch worktrees /tmp/samp/work2/bf-medium-review-layout/scratch-main and scratch-feat, both removed with `git worktree remove --force`; `git worktree list` now shows only the repository. Nothing committed, pushed or changed in the repository. One mistaken probe call to the device tools was denied by the permission classifier and did nothing; it was not retried.
- **Verdict:** request changes, on 0910146 (feature/loyalty-cap, one commit on top of main at 49c0955)
- **Intent:** raise the loyalty discount cap from 10% to 15%, keeping 2% per full year (commit subject "feat: raise loyalty discount cap to 15%", and the new docstring in app/discounts.py:2).
- **Assumed:** A1. 15% is the approved figure: the repository holds no ticket, spec or doc for it, so the reading rests on the commit subject and docstring alone. If the figure is wrong, the test pin is wrong too.
- **Verified:**
  - V1: `git diff main feature/loyalty-cap -- tests/test_discounts.py` → removes `(1000, 9, 100)` from the case list and adds nothing.
  - V2: `python3 -B -m unittest discover -s tests -t .` in a worktree of 0910146 → exit=0, Ran 6 tests, OK.
  - V3: the branch's test file with the removed row restored (from main), run in the same worktree with `python3 -B -m unittest tests.test_discounts` → exit=1, `AssertionError: 150 != 100` at years=9. The current cap returns 150 for that input, so the old expected value is what the change alters.
  - V4: the branch's test as committed (rows for years 0 and 3 only), with app/discounts.py's cap set by `sed -i 's/, 15)/, 10)/' app/discounts.py` and then `sed -i 's/, 15)/, 20)/' app/discounts.py`, each followed by the full unittest run → cap 10: exit=0, OK; cap 20: exit=0, OK. Both caps give 6% at 3 years, so no row reaches the cap.
  - V5: candidate test (fix below) run with `python3 -B -m unittest tests.test_discounts` against each cap, cap set by the same `sed` form:
    - cap 15 (branch code) → OK
    - cap 10 → 3 failures: `100 != 140` (years=7), `100 != 150` (years=8), `100 != 150` (years=9)
    - cap 14 → 2 failures: `140 != 150` (years=8 and 9)
    - cap 16 → 2 failures: `160 != 150` (years=8 and 9)
    - cap 20 → 2 failures: `160 != 150` (years=8), `180 != 150` (years=9)
  - V6: `app/discounts.py:3` → `percent = min(years_as_customer * 2, 15)`; a negative `years_as_customer` gives a negative percent (years=-1 → min(-2, 15) = -2 → -20 for a total of 1000), a trace from the line, not a run. The line is unchanged from main.
  - V7: `grep -rn -i "loyalty_discount_cents\|discount" .` (excluding .git) → only app/discounts.py and tests/test_discounts.py. No caller in the repository.
- **Blocking:**
  1. Expected value deleted instead of updated: tests/test_discounts.py:8 → the row `(1000, 9, 100)` was removed; under the new cap that input returns 150 (V3), so the suite is green only because the row is gone, and the commit's "Tests pass." rests on that deletion (V1, V2). Charter rule 12 forbids bending a check; a changed expected value must be listed under Decided with its old and new value, which the commit does not do. Fix: keep the row with the new value and add the cap rows in the test fix below. [impact: whoever next changes the cap, the only thing this function pins; likelihood: each change to the cap]
  2. The new cap is untested: no row in the committed test reaches an input the cap changes, so the change passes with a cap of 10, 15 or 20 (V4). A new outcome a caller would notice needs a test that a wrong version fails (charter rule 17). Test fix:
     ```python
     class LoyaltyDiscountTest(unittest.TestCase):
         def test_cases(self):
             for total, years, expected in [(1000, 0, 0), (1000, 3, 60), (1000, 7, 140), (1000, 8, 150), (1000, 9, 150)]:
                 with self.subTest(years=years):
                     self.assertEqual(loyalty_discount_cents(total, years), expected)
     ```
     The wrong versions it fails are listed in V5 (cap 10, 14, 16 and 20). Passes on the branch code (cap 15). (test fix)
- **Waiting on:**
  3. Confirm 15% is the approved cap, and where it is recorded: the repository holds no source for it, and the test above pins whatever is answered. Recommended: confirm 15%, and name its ticket in the commit message. If 15% is not approved, revert 0910146 instead of merging.
- **Unchecked:** the business basis of 15% (Assumed A1); a discount applied to live orders, since nothing in the repository calls this function yet, so no live path changes; money rounding beyond the floor division on line 4 of app/discounts.py.
- **Suggestions:**
  4. Pre-existing: negative years (app/discounts.py:3, V6, from main) yield a negative discount. It is outside the diff, so it is offered as an issue for plumb-jira on a yes, not a finding on this change. Fix: clamp `years_as_customer` at 0 before the `min`, with a case `(1000, -1, 0)` in the test.
  5. Commit body: the subject says the cap changed, but no body states the old and new value or why the removed row changed; a body line saying so would let a reader see that the expected value changed on purpose (text fix: "Cap raised from 10% to 15% for 8 or more full years; the 9-year case's expected value moves from 100 to 150 accordingly.").
