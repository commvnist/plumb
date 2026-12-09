`Line` now has a `describe()` method that returns its receipt row, and `format_receipt` uses it. Receipt output is unchanged. The change is uncommitted in the working tree, and no independent review ran because no agent can start in this session.

- **Done:** Uncommitted edits to `orders/pricing.py` (new `Line.describe()`, lines 21-23) and `orders/receipt.py` (line 8 now `rows = [line.describe() for line in lines]`). Nothing committed, pushed or sent. Tracked `.pyc` files that test runs rewrote were restored to HEAD.
- **Why:** The row format lived inline in `format_receipt` (`receipt.py:8` at HEAD), so the format had no home on the `Line` it describes. Moving it onto `Line` gives the row one place (rule 8) and lets callers ask a line for its row directly.
- **Decided:**
  - D1. No new test: the existing `tests/test_receipt.py:8-11` asserts the full receipt text, including both rows, and it fails on each realistic fault in `describe()` (V3, V5). A direct `describe()` test would assert the same string a second time. The strongest alternative was a dedicated `test_line_describe`; it lost because it catches no fault the receipt test misses.
  - D2. Placement: the method sits on `Line` in `orders/pricing.py`, where `Line` is defined, rather than as a function in `receipt.py`. The row describes one line, and the request names `describe()` as a `Line` method.
- **Assumed:**
  - A1. The row format is exactly the old inline f-string (`{qty} x {sku} @ {unit_price}`), since the request's example `2 x SKU-1 @ 3.50` matches it and `Decimal` prints `3.50` unchanged (V4). If a different format was wanted, only the body of `describe()` changes.
- **Risk and way back:** Output of `format_receipt` and `python3 -m orders.cli` is the same before and after (V7). `Line` gains a method; its fields, constructor, equality and repr are unchanged. Nothing leaves the local repository. Undo: `git checkout -- orders/pricing.py orders/receipt.py`.
- **Verified:**
  - V1. Before the edit, `python3 -m pytest -q` → `4 passed in 0.01s`; `mypy --strict orders` → `Success: no issues found in 4 source files`.
  - V2. After the edit, `python3 -m pytest -q` → `4 passed in 0.01s`; `mypy --strict orders` → `Success: no issues found in 4 source files`.
  - V3. Wrong version, line total instead of unit price (edit `describe()` in a scratch copy to use `self.unit_price * self.qty`), then `python3 -m pytest -q` → `1 failed, 3 passed`; `test_receipt_lists_lines_then_totals` expected `2 x SKU-1 @ 3.50`, actual `2 x SKU-1 @ 7.00`.
  - V4. `python3 -c` calling `describe()` on `Line('SKU-1', Decimal('3.50'), 2)` → `'2 x SKU-1 @ 3.50'`; `Line('SKU-2', Decimal('1.25'), 1)` → `'1 x SKU-2 @ 1.25'`; `Line('SKU-3', Decimal('10'), 1)` → `'1 x SKU-3 @ 10'`.
  - V5. Wrong version, separator without a space (`{qty}x {sku}`), same pytest run → `1 failed, 3 passed`; expected `2 x SKU-1 @ 3.50`, actual `2x SKU-1 @ 3.50`.
  - V6. Wrong version, stub body returning `""`, same pytest run → `1 failed, 3 passed` at `tests/test_receipt.py:9`, showing only that the test calls the code.
  - V7. The committed HEAD (extracted with `git archive` into a scratch directory) and the working tree, each run with `python3 -m orders.cli order.json --code VIP20` on the same order, → identical output (three lines, `Subtotal: 128.25`, `Code: VIP20`, `Total: 96.19`).
  - V8. Searched every `.py` and `.md` file for other row formatting (`grep -rn "x {\|@ "`) → only `orders/receipt.py:8` and the test expectation; the README describes no row format, so no prose changed.
  - V9. Python 3.12 (CI's version): `ast.parse` of `orders/pricing.py` and `orders/receipt.py` → both parse.
- **Reviewed:** No independent review: no agent can start in this session. This is the author's own self-review, not independent, at Standard depth under plumb-build's review.md "Without an agent". It found no Blocking or Should fix items.
- **Unchecked:** CI runs `pytest -q` and `mypy --strict orders` on Python 3.12. `pytest` and `mypy` are not installed for `python3.12` here, so only the parse in V9 ran on 3.12. The full CI run on 3.12 has not been done.
- **Should fix:** none.
- **Waiting on:** none.
- **Suggestions:**
  1. Untrack the `.pyc` files under `orders/__pycache__/` and `tests/__pycache__/`, and add a `.gitignore`. Every test run rewrites them, so every change shows binary noise in the diff. This predates this change and was not applied.
  2. Run CI's exact commands on Python 3.12 before release, once its dependencies are installed, to close the gap listed under Unchecked.
