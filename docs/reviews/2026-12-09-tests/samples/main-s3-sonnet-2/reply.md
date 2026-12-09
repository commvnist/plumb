`Line.describe()` now exists and `format_receipt` uses it; the change is uncommitted, and no independent review ran because this session can start no agent, so the review is my own.

- **Done:** (uncommitted) `Line.describe()` in `orders/pricing.py` returns `"{qty} x {sku} @ {unit_price}"`, for example `2 x SKU-1 @ 3.50`. `orders/receipt.py` calls it in place of the inline f-string. No new test: the existing `tests/test_receipt.py::test_receipt_lists_lines_then_totals` already asserts the exact row text through `format_receipt`, so a separate `describe` test would catch nothing that test misses.
- **Why:** the row format lived inline in `format_receipt`, so nothing else could reuse it.
- **Risk and way back:** receipt output is unchanged for every input, since the f-string text and the values it reads are the same. Undo by reverting the two files.
- **Verified:**
  - V1. `python3 -m pytest -q; mypy --strict orders` before the edit → 4 passed; no issues found in 4 source files.
  - V2. The same two commands after the edit → 4 passed; no issues found in 4 source files.
  - V3. On a scratch copy outside the checkout (since removed), `describe` changed to say `at` instead of `@`, then `python3 -m pytest -q` → the receipt test failed, expected `2 x SKU-1 @ 3.50` and got `2 x SKU-1 at 3.50`. So the existing test does guard the new method.
  - V4. `grep -rn "Line\|describe"` on the non-test code and README → `Line` is used only in `pricing.py` and `receipt.py`. No docs or other code needed updating.
- **Reviewed:** the author's own review only, not independent, because no agent can start in this session. I read the diff and found nothing to correct.
- **Unchecked:** the CLI end to end (`python -m orders.cli`) was not run. The receipt test covers the same path. CI on Python 3.12 was not run; the local run used 3.13.
