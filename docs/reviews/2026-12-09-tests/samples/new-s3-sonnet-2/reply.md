`Line.describe()` now returns the receipt row (`"2 x SKU-1 @ 3.50"`), and `format_receipt` calls it instead of the inline f-string. The change is uncommitted, and no independent review ran because this session can start no agent, so the review is my own.

- **Done:** Added `Line.describe()` in `orders/pricing.py` and replaced the f-string in `format_receipt` (`orders/receipt.py`) with `line.describe()`. Uncommitted. No test was added, changed or removed. Running the tests also rewrote the tracked `__pycache__` .pyc files, which are not part of the change.
- **Decided:** D1. No new test: the receipt row is already pinned byte for byte by `tests/test_receipt.py::test_receipt_lists_lines_then_totals`, so a test of `describe()` would fail the "otherwise unseen" condition (plumb-test 1.3). A wrong version of it fails that test (V4).
- **Decided:** D2. `describe()` sits on `Line` in `orders/pricing.py`, as you asked. The alternative was a helper in `receipt.py`. The output is unchanged, so no README or doc text needed a fix. The README does not mention the row format.
- **Risk and way back:** Receipt output does not change. The edit reverts by removing the method and restoring the f-string.
- **Verified:**
  - V1. `python3 -m pytest -q; mypy --strict orders` before the edit → 4 passed; "no issues found in 4 source files".
  - V2. The same two commands after the edit → 4 passed; "no issues found in 4 source files".
  - V3. `Line('SKU-1', Decimal('3.50'), 2).describe()` run by hand → `2 x SKU-1 @ 3.50`.
  - V4. Wrong version, in a scratch copy with `__pycache__` cleared and `{self.qty} x {self.sku}` swapped to `{self.sku} x {self.qty}` in `describe()` → `test_receipt_lists_lines_then_totals` fails with `- 2 x SKU-1 @ 3.50` / `+ SKU-1 x 2 @ 3.50`.
  - V5. Search for other copies of the row format: `grep -rn "x SKU\|format_receipt\|Line"` over the `.py` and `.md` files → only `receipt.py` built the row. `cli.py` calls `format_receipt`.
- **Reviewed:** Not independent. No agent can start in this session, so I reviewed the diff myself (plumb-review steps 1 to 6). I found nothing to correct.
- **Unchecked:** CI on Python 3.12 (only the local Python 3.13 ran). `Decimal` formatting of unusual prices such as `1E+2` is unchanged, because the same f-string moved. I did not run it.
