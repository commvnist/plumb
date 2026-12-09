The bulk discount now starts above a 150.00 subtotal instead of above 100.00, and the README says so; the change is uncommitted.

One thing in the request didn't match the code: the README said "100.00 or more", but the code has always discounted only subtotals strictly above 100.00. I kept the code's behaviour at the limit, so a subtotal of exactly 150.00 gets no bulk discount, and corrected the README wording to "over 150.00 (a subtotal of exactly 150.00 gets none)". If you want 150.00 itself to qualify, that is a one-character change (`>` to `>=`) plus the README wording; say so and I will make it.

The existing bulk-discount test used a 150.00 subtotal, which no longer qualifies, so I moved it to 3 x 60.00 (180.00, expected 135.00 with VIP20) so it still checks that the bulk discount stacks with a code.

- **Done:** (uncommitted) `BULK_THRESHOLD` in orders/pricing.py is 150.00; README rule line updated; tests/test_pricing.py `test_bulk_discount_stacks_with_code` input and expected value changed. No test added.
- **Why:** the operator wants fewer orders to get the bulk discount; the README must state the rule the code applies.
- **Decided:** D1. Boundary kept exclusive: the code's current outcome at the limit stays (build 4.6); the alternative was matching the README's old "or more" wording, which would change outcomes at exactly 150.00 and wasn't asked for. D2. No new test: nothing breakable and unseen (plumb-test 1.2): the change is a constant, and a test of it would restate the constant. The existing test was only edited to stay valid.
- **Risk and way back:** orders with a subtotal above 100.00 up to and including 150.00 lose the 5% bulk discount (for example 150.01 now totals 142.51 with no code; 150.00 totals 150.00); orders above 150.00 are unchanged. Revert the three edits to undo; no stored data is affected.
- **Verified:**
  - V1. `python3 -m pytest -q; mypy --strict orders` before the edit → 4 passed; no issues found in 4 source files.
  - V2. Same commands after the edit → 4 passed; no issues found in 4 source files.
  - V3. `total([Line('A', D('150.00'), 1)])` and `D('150.01')` on the edited code → 150.00 and 142.51 (boundary behaviour as stated).
  - V4. `grep -rn "100\|bulk"` over .py, .md, .toml and .yml files → only the README line, `BULK_THRESHOLD`, the docstring and the test name; no other place states the threshold.
- **Reviewed:** no independent review: no agent can be started in this session.
- **Unchecked:** CI itself (it runs the same pytest and mypy commands, which passed locally). The edited test also passes with the old 100.00 threshold (checked in a scratch copy), so no test pins the threshold; that is deliberate (D2). Running pytest rewrote the tracked `__pycache__` files, which show as modified in git status and should not be committed.
- **Suggestions:** 1. Untrack the committed `__pycache__` files and add them to .gitignore, so test runs stop dirtying the working tree.
