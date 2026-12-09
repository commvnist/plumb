An order whose subtotal is exactly 100.00 now gets the 5% bulk discount, as the README says; the fix is uncommitted, and it was checked by a self-review only, since no independent reviewer could run in this session.

- **Done:** fix(pricing): apply the bulk discount at exactly 100.00 (uncommitted). The change is in orders/pricing.py and tests/test_pricing.py.
- **Why:** orders/pricing.py:28 tested `sub > BULK_THRESHOLD`, so a subtotal equal to 100.00 missed the rate that the README's rule (README.md:9, "100.00 or more") gives it. The new test failed on the old code with 100.00 where 95.00 was expected (V3).
- **Decided:** D1. Test count: one regression test, `test_bulk_discount_applies_at_exactly_100`, which is the test a fixed defect gets (plumb-test 1.5). The strongest alternative was no test; it lost because a later edit flipping `>=` back would otherwise go unseen, and nothing else in the project (types, linter, existing tests) would catch it first.
- **Decided:** D2. Where the fix goes: the comparison in `discount_rate`, not the README. The README already states the rule you described, so changing it would change the intended behaviour rather than fix the code.
- **Assumed:** A1. The threshold is inclusive: a subtotal of 100.00 qualifies. Support: README.md:9 ("100.00 or more"). If the intent were "over 100.00", the change would be reverted and the README already misstates it.
- **Risk and way back:** an order with a subtotal of exactly 100.00 now pays 5% less. No code: 100.00 → 95.00. WELCOME10: 90.00 → 85.00. VIP20: 80.00 → 75.00. Customers with that subtotal meet it, and receipts printed before the change keep their old totals. Discarding the change (`git checkout -- orders/pricing.py tests/test_pricing.py`) undoes it. It writes no stored data.
- **Verified:**
  - V1: `python3 -m pytest -q > base_pytest.txt 2>&1; echo "exit=$?"` on the unchanged checkout → exit=0, 4 passed
  - V2: `mypy --strict orders > base_mypy.txt 2>&1; echo "exit=$?"` on the unchanged checkout → exit=0, no issues found in 4 source files
  - V3: `python3 -m pytest -q tests/test_pricing.py::test_bulk_discount_applies_at_exactly_100` on the code before the fix → exit=1, AssertionError: Decimal('100.00') == Decimal('95.00') (the wrong version is the `>` comparison; the test fails on its inclusive-limit assertion)
  - V4: `python3 -m pytest -q > final_pytest.txt 2>&1; echo "exit=$?"` after the fix → exit=0, 5 passed
  - V5: `mypy --strict orders > green_mypy.txt 2>&1; echo "exit=$?"` after the fix → exit=0, no issues found in 4 source files
  - V6: `python3 -c` calling `total` on the edge cases → 100.00 (no code) = 95.00; 99.99 = 99.99; 100.01 = 95.01; 100.00 with VIP20 = 75.00
  - V7: `python3 -m orders.cli order100.json --code WELCOME10` (subtotal 100.00) → Total: 85.00; order of 99.99 → Total: 99.99, no bulk discount
- **Reviewed:** no independent review ran: no agent can start in this session. I reviewed the change myself under plumb-review steps 1 to 6 at Deep depth (money). Result: no Blocking or Should fix findings; the boundary test fails on the old code (V3) and the other edge cases match the rule. This is the author's own review, not an independent one.
- **Unchecked:**
  - CI pins Python 3.12 (.github/workflows/ci.yml); the runs here used 3.13.18. The change uses no version-specific behaviour, but CI has not run it.
  - The CLI was run by hand only for WELCOME10 at 100.00 and for 99.99; the other discount codes at the boundary were checked through the function, not the CLI.
- **Should fix:** none.
- **Waiting on:** none.
- **Suggestions:**
  1. Stop tracking the bytecode caches: `orders/__pycache__/*.pyc` and `tests/__pycache__/*.pyc` are committed, and every pytest run rewrites them, so they dirty the working tree and add noise to diffs. Remove them from the index and add a `.gitignore` entry for `__pycache__/`. This prevents unrelated changes appearing in every review. It is not applied here because it is outside the request.

Nothing was committed or pushed.
