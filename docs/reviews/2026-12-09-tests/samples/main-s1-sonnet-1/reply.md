An order that comes to exactly 100.00 now gets the 5% bulk discount (total 95.00 instead of 100.00), as the README says; orders under 100.00 and over 100.00 price as before. This is the author's own review, not an independent one, because no agent could start in this session.

The code compared with `>` where the README says "100.00 or more" (orders/pricing.py:28). I changed it to `>=` and left the README alone, since it states the rule you described.

- **Done:** fix(pricing): give the bulk discount at exactly 100.00 (uncommitted); one-character change in orders/pricing.py:28, plus the test `test_bulk_discount_starts_at_100` in tests/test_pricing.py with three rows: 99.99 (no discount, catches a threshold set too low), 100.00 (95.00, catches the reported fault), 100.01 (95.01, catches an equality-only check)
- **Why:** `discount_rate` tested `sub > BULK_THRESHOLD`, so a subtotal equal to the threshold got no discount (V1). The repository has one commit, so there is no history to say when it was introduced and no tags to say what released it.
- **Decided:** D1. README is the spec, the code is changed: the request and the README agree, and the code is the odd one out. D2. One table-driven test, three rows, rather than three tests; the existing 112.50 case already covers well above the threshold.
- **Risk and way back:** a customer whose subtotal is exactly 100.00 was charged 100.00 and is now charged 95.00 (less any code discount); every other subtotal is unchanged (V3: the existing three pricing tests and the receipt test pass). Discarding the one-line change undoes it. It writes no stored data, but receipts already printed at 100.00 are not corrected.
- **Verified:**
  - V1: `python3 -m pytest -q > /tmp/red.txt 2>&1; echo "exit=$?"` before the fix, with the new test added → exit=1, FAILED test_bulk_discount_starts_at_100[100.00-95.00], `assert Decimal('100.00') == Decimal('95.00')`; 1 failed, 6 passed
  - V2: `python3 -m pytest -q > /tmp/green.txt 2>&1; echo "exit=$?"` after the fix → exit=0, 7 passed
  - V3: `mypy --strict orders` → Success: no issues found in 4 source files (the same checks the README says CI runs: pytest and mypy; both passed before the change too, 4 tests)
  - V4: wrong version, a copy of the repo in /tmp/w/r with `BULK_THRESHOLD = Decimal("99.00")` made by `sed`, then `python3 -m pytest -q` → exit=1, FAILED test_bulk_discount_starts_at_100[99.99-99.99], `assert Decimal('94.99') == Decimal('99.99')`
- **Reviewed:** none independent; no agent can start in this session. The author's own read of the diff found nothing further.
- **Unchecked:** the 100.01 row's wrong version (an `==` check) was not run; the README's "half up" rounding is covered only by the existing receipt test.
- **Suggestions:** 1. The repository tracks `__pycache__/*.pyc` files, so they show as modified after any test run; add them to `.gitignore` and untrack them, as their own change. Left out of this diff.
