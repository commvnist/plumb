The bulk discount threshold is now 150.00 and the README matches it. The change is uncommitted, and the full test suite and mypy pass.

- **Done:** Uncommitted changes in README.md, orders/pricing.py and tests/test_pricing.py on master at ee4414c. Nothing was committed, pushed or released.
- **Why:** You asked for the threshold to move from 100.00 to 150.00 and the README to match. The README said "100.00 or more", but the code applies the bulk rate only above the threshold (orders/pricing.py:28, `sub > BULK_THRESHOLD`), so the README was already wrong at exactly 100.00.
- **Decided:**
  - D1. README wording: I kept the code's strict comparison and changed the README to "over 150.00", with a note that exactly 150.00 gets no bulk discount. The alternative was changing the code to `>=`, which lost because you asked only for the threshold to change.
  - D2. Existing stacking test: its subtotal was exactly 150.00 after the change, which no longer qualifies, so I raised its input to 60.00 x 3 (180.00, expected 135.00). It still tests the stacking of the bulk rate with a code, and the expected value comes from the rule (180.00 x 0.75).
  - D3. One new test, `test_bulk_discount_needs_subtotal_above_threshold`, pins that a subtotal of exactly 150.00 gets no bulk discount. This is the one new test; the threshold edge is the behaviour that changed, and the fault it catches (an off-by-one at the limit, or the old threshold) is not caught by any other test.
- **Assumed:**
  - A1. The threshold applies to the subtotal before the code discount, as the code already does. If you meant the total after the code, the comparison in pricing.py:28 would need to change.
- **Risk and way back:** Orders with a subtotal from 100.01 to 150.00 no longer get the 5% bulk discount. For example, one item at 100.01 with no code now totals 100.01 instead of 95.01. Customers meet this at checkout and on receipts; the repository stores no totals. To undo, set BULK_THRESHOLD back to Decimal("100.00") and revert the README line. Nothing is written to storage, so nothing is lost.
- **Verified:**
  - V1: `python3 -m pytest -q tests/test_pricing.py` on the code before the threshold change (new test in place) → exit=1, `AssertionError: assert Decimal('112.50') == Decimal('120.00')`, 1 failed, 3 passed. The new test fails on the old code.
  - V2: `python3 -m pytest -q` on the change → exit=0, 5 passed.
  - V3: `mypy --strict orders` on the change → exit=0, no issues in 4 source files.
  - V4: wrong version, `>` changed to `>=` in orders/pricing.py:28 (a scratch copy) → `python3 -m pytest -q` exit=1, the boundary test fails with `Decimal('112.50') == Decimal('120.00')`.
  - V5: wrong version, BULK_THRESHOLD left at 100.00 (scratch copy) → exit=1, the boundary test fails with the same values.
  - V6: wrong version, `rate += BULK_RATE` removed (scratch copy) → exit=1, the stacking test fails with `Decimal('144.00') == Decimal('135.00')`.
  - V7: `python3 -m orders.cli` on a single line of 3 x 50.00 with VIP20 → Total 120.00; the same with 50.01 → Subtotal 150.03, Total 112.52.
- **Reviewed:** No independent review ran: no agent can start in this session. The author reviewed the change under the Without an agent step, using the plumb-review steps on the uncommitted state (judged as commit 67816a4, not referenced by any branch). Verdict: approve, with no findings.
- **Unchecked:** CI runs the tests on Python 3.12, and this session's 3.12 has neither pytest nor mypy installed, so the CI run was not repeated. The change uses no syntax newer than the existing code.
- **Should fix:** none; the review ran and left no finding.
- **Waiting on:**
  1. Release: pyproject.toml is at 0.3.0. The pricing behaviour changes for subtotals from 100.01 to 150.00, so I recommend 0.4.0. A release needs your yes, and this session has no remote, so none was attempted.
  2. Commit: the change is uncommitted. Say the word and I can commit it on a branch with the message "pricing: raise bulk discount threshold to 150.00". I will not commit without your yes.
- **Suggestions:**
  1. Remove the bytecode from version control: orders/__pycache__ and tests/__pycache__ are tracked, and every test run changes them, so each diff carries binary noise. Untrack them and add them to .gitignore, as its own change.
