An order whose subtotal is exactly 100.00 now gets the 5% bulk discount, and orders just under 100.00 still get none. The fix is one comparison in `orders/pricing.py`, plus a regression test; it is uncommitted.

- **Done:** fix(pricing): apply bulk discount from exactly 100.00 (uncommitted). `orders/pricing.py:28` changes `>` to `>=`, and `tests/test_pricing.py` gains a two-row test, one row at exactly 100.00 (fails before the fix) and one at 99.99 (guards against a threshold set too low). Nothing is committed, pushed or released.

  ```python
  if sub >= BULK_THRESHOLD:
  ```

- **Why:** `orders/pricing.py:28` compared the subtotal with `>`, so a subtotal equal to the 100.00 threshold got no bulk discount, while README.md:9 promises the discount at 100.00 or more (V6). That line is the only comparison against the threshold in the repository (V3), and the history has one commit touching it, `ee4414c orders 0.3.0` (V4). The repository has no tags (V5), so which released versions carry the fault is not confirmed.

- **Decided:** D1. Which side of the threshold is inclusive: the code now follows the README. The alternative was to reword the README to "over 100.00". That would change the documented rule rather than the code, and the request treats the README's rule as correct.

- **Assumed:** A1. The threshold is tested against the subtotal before any discount code, as the existing code and the README's "orders of" wording already do. If "comes to" meant the amount after a code, the rule would need a different comparison.

- **Risk and way back:** Orders with a subtotal of exactly 100.00 now total 5% of the subtotal less. With no code, 100.00 goes from 100.00 to 95.00. With WELCOME10, it goes from 90.00 to 85.00 (V12). Orders below 100.00 are unchanged, and so are orders above it. The code stores nothing and only prints receipts, so no stored data changes. Discarding the change restores the old totals. Receipts already printed for exact 100.00 orders showed 5% more than the rule; whether any payment was taken on them is not visible in this repository and needs checking in whatever system takes payment.

- **Verified:**
  - V1: `python3 -m pytest -q > baseline_pytest.txt 2>&1; echo "exit=$?"` → exit=0, 4 passed (before the change)
  - V2: `mypy --strict orders > baseline_mypy.txt 2>&1; echo "exit=$?"` → exit=0, Success: no issues found in 4 source files (before the change)
  - V3: `grep -rn "BULK_THRESHOLD\|> *BULK\|>= *BULK" orders tests README.md` → orders/pricing.py:11 (definition) and orders/pricing.py:28 (the only comparison); README.md:9 (text only)
  - V4: `git log -L28,28:orders/pricing.py --format='%h %s'` → one commit, ee4414c orders 0.3.0, which added `if sub > BULK_THRESHOLD:`
  - V5: `git tag --list; git branch -a` → no tags; master and origin/master only
  - V6: `python3 -m pytest -q tests/test_pricing.py -k threshold > red.txt 2>&1; echo "exit=$?"` on the code before the fix → exit=1, FAILED test_bulk_discount_threshold_is_inclusive[lines0-expected0], AssertionError: assert Decimal('100.00') == Decimal('95.00'); the 99.99 row passed
  - W1 (wrong version: the code before the fix, in a copy outside the checkout, with the new test): `git show HEAD:orders/pricing.py > orders/pricing.py; python3 -m pytest -q tests/test_pricing.py -k threshold > w1.txt 2>&1; echo "exit=$?"` → exit=1, the same failure as V6
  - W2 (wrong version: threshold lowered to 99.00 by `if sub >= BULK_THRESHOLD - Decimal("1.00"):`, in a copy outside the checkout): `python3 -m pytest -q tests/test_pricing.py -k threshold > w2.txt 2>&1; echo "exit=$?"` → exit=1, FAILED test_bulk_discount_threshold_is_inclusive[lines1-expected1], AssertionError: assert Decimal('94.99') == Decimal('99.99')
  - V7: `python3 -m pytest -q > green_pytest.txt 2>&1; echo "exit=$?"` on the fixed code → exit=0, 6 passed
  - V8: `python3 -m pytest -q tests/test_pricing.py -k threshold -v > green_threshold.txt 2>&1; echo "exit=$?"` → exit=0, 2 passed
  - V9: `mypy --strict orders > green_mypy.txt 2>&1; echo "exit=$?"` → exit=0, Success: no issues found in 4 source files
  - V10: `python3 -m orders.cli order_100.json` (one line, 2 x 50.00) before the fix → Subtotal 100.00, Total 100.00 (cli_before.txt)
  - V11: the same command after the fix → Total 95.00 (cli_after.txt)
  - V12: `python3 -m orders.cli order_100.json --code WELCOME10` after the fix → Total 85.00 (cli_after_code.txt)

- **Reviewed:** none. An independent review needs a separate agent, and none can be started in this session, so the change has only the runs above behind it.

- **Unchecked:** Python 3.12, the CI runner's version, was not run; the runs used Python 3.13.18. Python 3.11, the floor in `pyproject.toml`, was not run. Whether version 0.3.0 reached users, and whether any payment was taken on an exact 100.00 order, cannot be seen from this repository.

- **Waiting on:**
  1. Stacking with a code. The code adds the 5% bulk rate to the code's rate, so VIP20 plus bulk is 25% off. `tests/test_pricing.py` (`test_bulk_discount_stacks_with_code`) pins that: 150.00 becomes 112.50. The README's "a further 5%" could instead mean 5% off the code-discounted amount, which gives 114.00 for the same order. Which is intended? It is not changed here, since a wrong guess would change every bulk order that uses a code.

- **Suggestions:**
  2. Stop tracking bytecode. `orders/__pycache__/` and `tests/__pycache__/` are committed, so every test run changes tracked files and adds binary noise to diffs. Add a `.gitignore` entry for `__pycache__/` and remove the committed files from the index, as a separate change. This prevents stale bytecode and unrelated binary changes in every pull request.
