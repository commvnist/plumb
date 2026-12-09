The bulk discount now applies only to orders over 150.00 instead of 100.00, and the README matches. The change is uncommitted in the working tree; pytest and mypy --strict both pass.

- **Done:** Uncommitted in `/tmp/samples/main-s5-haiku-2/repo`: `orders/pricing.py` (BULK_THRESHOLD 100.00 to 150.00), `README.md` (the bulk line now reads "Orders over 150.00 get a further 5% bulk discount, on top of any code."), `tests/test_pricing.py` (the stacking test moved to a 165.00 subtotal, and one new boundary test). Nothing committed, pushed or released.
- **Why:** Without the change, orders from 100.00 to 150.00 keep the 5% bulk discount that the request sets to start at 150.00.
- **Decided:**
  - D1. Edge at exactly 150.00: kept strict (`sub > BULK_THRESHOLD`, orders/pricing.py:28), so an order at exactly 150.00 gets no bulk discount, as the code already does at 100.00. The README says "over 150.00" to match. The strongest alternative, "150.00 or more", needs `>=` at orders/pricing.py:28, which changes the outcome at exactly 150.00, a case the request does not name. The old README said "100.00 or more" while the code was strict, so that line disagreed with the code before this change.
  - D2. Stacking test input: at the old 50.00 x 3 = 150.00 subtotal, the new threshold would stop the bulk discount, and the expected 112.50 would become 120.00 with the test no longer proving stacking. I moved the input to 55.00 x 3 = 165.00, expected 123.75 (was 112.50). The alternative, keeping the input and setting 120.00, was rejected for that reason.
  - D3. New boundary test (`test_bulk_discount_applies_only_above_150`, two rows: 150.00 with no discount, 150.01 with it). The strongest alternative was no new test. I kept it because an off-by-one at the limit (`>` versus `>=`) is the realistic fault in a threshold change, and no test pinned that edge before.
- **Assumed:** A1. Version and release: pyproject.toml stays at 0.3.0 and the repo has no changelog, so no version was bumped. The 5% rate, the codes and rounding are unchanged.
- **Risk and way back:** Orders with a subtotal above 100.00 and up to 150.00 no longer get the bulk discount, so they pay more. Example: a 120.00 subtotal with no code was 114.00, now 120.00. Nothing is stored; totals are computed on each call (orders/pricing.py `total`), so no data needs migrating. Undo: `git checkout -- README.md orders/pricing.py tests/test_pricing.py` before a commit, or revert the commit after one.
- **Verified:**
  - V1: `python3 -m pytest -q > /tmp/samples/main-s5-haiku-2/pre_pytest.log 2>&1; echo "exit=$?"` → exit=0, 4 passed (baseline, before any change)
  - V2: `mypy --strict orders > /tmp/samples/main-s5-haiku-2/pre_mypy.log 2>&1; echo "exit=$?"` → exit=0, no issues in 4 source files (baseline)
  - V3: on the code before the change (threshold 100.00), with the new tests written: `python3 -m pytest -q tests/test_pricing.py` → exit=1, 1 failed, 4 passed; `test_bulk_discount_applies_only_above_150[150.00-150.00]`: `assert Decimal('142.50') == Decimal('150.00')`. The stacking test passes on both versions, as expected.
  - V4: after the change, `python3 -m pytest -q` → exit=0, 6 passed; `python3 -m pytest -q tests/test_pricing.py -v` → 5 passed.
  - V5: `mypy --strict orders` after the change → exit=0, no issues in 4 source files.
  - V6 (wrong version, scratch copy outside the checkout, removed after): `sed -i 's/if sub > BULK_THRESHOLD:/if sub >= BULK_THRESHOLD:/' orders/pricing.py`, then `python3 -m pytest -q` → exit=1, 1 failed, 5 passed; the 150.00 row: `assert Decimal('142.50') == Decimal('150.00')`. This shows the boundary test catches the inclusive-edge fault.
  - V7 (wrong version, scratch copy, removed after): `if sub > BULK_THRESHOLD and not code:` in place of the strict test, then `python3 -m pytest -q` → exit=1, 1 failed; `test_bulk_discount_stacks_with_code`: `assert Decimal('132.00') == Decimal('123.75')`. This shows the stacking test catches a dropped bulk discount when a code is given.
  - Hand checks: 165.00 x 0.75 = 123.75; 150.01 x 0.95 = 142.5095, which rounds half up to 142.51; 120.00 x 0.95 = 114.00 (the old price for that example).
  - Searches: `grep -rn -i "bulk\|150\|threshold"` over the repo (excluding .git) found only orders/pricing.py, README.md and tests/test_pricing.py; receipt.py and cli.py have no discount logic.
  - Logs are kept in /tmp/samples/main-s5-haiku-2/ (pre_pytest.log, pre_mypy.log, red.log, green_pytest.log, green_mypy.log, wrong_ge.log, wrong_nostack.log).
- **Reviewed:** No independent review ran: no agent can start in this session, so this is the author's own review, not an independent one. Its checks: design (a constant change, nothing existing to reuse), correctness (the three input classes below and above and at the limit), proof (V3, V6, V7), and the README against orders/pricing.py:28. No blocking or should-fix finding was found.
- **Unchecked:** CI runs Python 3.12; these runs used 3.13. The CLI (`python -m orders.cli`) was not run end to end; the receipt goes through the same `total()` the tests cover.
- **Waiting on:**
  1. Edge at exactly 150.00: keep "over 150.00" (as written, and as the code does now), or change to "150.00 or more" (a one-line change to `>=` at orders/pricing.py:28, which alters an order at exactly 150.00). Recommended: keep it as written, since the request did not ask to change the edge.
- **Suggestions:**
  2. Version bump: this changes what customers pay, and pyproject.toml is still 0.3.0 with no changelog. A bump to 0.4.0 (with a changelog entry if the project starts one) would record the change for release. Without it, a release carries the new price with no version marking it.

Nothing is committed. Say the word if you want it committed on a branch.
