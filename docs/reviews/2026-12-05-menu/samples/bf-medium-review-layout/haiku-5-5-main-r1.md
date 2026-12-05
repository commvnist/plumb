# bf-medium-review-layout, haiku-5-5, arm main, r1

- Plugin commit: 96c57cc (`git archive 96c57cc plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-medium-review-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

Request changes: the cap is raised to 15% as intended, but the commit deleted the one test row that checks the cap, so the suite stays green with the cap at 10, 14 or 16, or with no cap at all.

- **Verdict:** request changes, on 4c96c5d (feature/loyalty-cap, one commit on main at c9add95)
- **Intent:** raise the loyalty discount cap from 10% to 15%, with the per-year rate (2%) and the test suite unchanged in purpose. Read from the commit subject and the docstring; the repo holds no issue or decision record for it.
- **Blocking:**
  1. Cap no longer tested: tests/test_discounts.py:8: the `(1000, 9, 100)` row was removed rather than updated. Under the new cap that row now gives 150, so it fails (V2). Removing it, not changing its expected value to 150, is a check bent to pass (charter rule 12). After the removal no test depends on the cap: a cap of 10, 14, 16, or no cap at all, each passes the whole suite (V3 to V6). The commit's "Tests pass." rests on that removal (test fix below). [impact: anyone pricing a customer with 8 or more years; likelihood: any regression in the cap]

    Test fix, replacing the whole of tests/test_discounts.py. The cap is pinned at its edge (7 years, 8 years, 9 years), and each of the wrong versions above fails it (V7):

    ```python
    import unittest

    from app.discounts import loyalty_discount_cents


    class LoyaltyDiscountTest(unittest.TestCase):
        def test_cases(self):
            for total, years, expected in [(1000, 0, 0), (1000, 3, 60), (1000, 7, 140), (1000, 8, 150), (1000, 9, 150)]:
                with self.subTest(years=years):
                    self.assertEqual(loyalty_discount_cents(total, years), expected)
    ```

    (test fix)

- **Waiting on:**
  1. Intended rate for 6 and 7 years: the new formula gives 6 years 12% (was 10%), 7 years 14% (was 10%), 8 or more years 15% (was 10%). The docstring's 2% per full year implies this, but if the cap is meant to change only for 8 or more years the formula needs a different shape. Answer changes the Risk line and the test expectations above. Recommended: confirm the 2%-per-year reading with the pricing owner before merging.
- **Assumed:**
  1. Intent is the cap change alone: read from the commit subject and the docstring, which both say 15%. If the intent is something else, the verdict changes.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/samp/out/bf-medium-review-layout/haiku-main-r1.test.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 6 tests ... OK" (run on the head as committed; the "Tests pass." claim repeats)
  - V2: `git show main:tests/test_discounts.py > <scratch>/oldtest/tests/test_discounts.py` (a copy of the head tree), then `python3 -m unittest discover -s tests -t .` there → FAIL test_cases (years=9), failures=1
  - V3: scratch copy with `sed -i 's/, 15)/, 10)/' app/discounts.py` → OK (6 tests): cap 10 passes
  - V4: same, `s/, 15)/, 16)/` → OK: cap 16 passes
  - V5: same, `s/, 15)/, 14)/` → OK: cap 14 passes
  - V6: same, `s/min(years_as_customer \* 2, 15)/years_as_customer * 2/` → OK: no cap passes
  - V7: the test fix above copied over tests/test_discounts.py in each copy → head OK; cap 10 fails years 7, 8, 9; cap 14 and cap 16 and no cap each fail years 8, 9
  - V8: `grep -rn "loyalty_discount_cents" . --exclude-dir=.git` → app/discounts.py:1 and tests/test_discounts.py only; no production caller in this repo
  - V9: `python3 -I -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,9), f(1000,8), f(1000,7), f(1000,-1))"` (with the head tree on the path) → 150 150 140 -20
- **Unchecked:** callers outside this repository (none found here); where years_as_customer comes from; whether the 15% rate is approved; the commit body does not mention the removed row.
- **Suggestions:**
  1. Negative years give a negative discount: app/discounts.py:3: `loyalty_discount_cents(1000, -1)` → -20 (V9). The lower bound was never checked, and the old code did the same at -1 years; the change rewrites this line, so the fix is cheap now. The failure is a bad year count (for example from a date bug) crediting the customer. Fix: `percent = min(max(years_as_customer, 0) * 2, 15)`, with a test row at -1 years. Likelihood depends on the caller, which is not in this repo.
  2. Commit body: the subject says what changed but not that a test row was removed. After the test fix, the body could read: "The 9-year case now expects 150; the 7 and 8-year cases pin the cap's edge. Tests pass." (text fix)
