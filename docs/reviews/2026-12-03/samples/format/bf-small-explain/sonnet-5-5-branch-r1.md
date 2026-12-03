# bf-small-explain: branch, claude-sonnet-5-5, run 1

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.133, 9 turns, 6 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only inside `Cart.total()`, which multiplies the subtotal by `(100 − percent)/100` and rounds the result once to cents, half-up. The rounding is a single step at the end, and it is not applied when no coupon takes effect.

The case I traced is one item, a pen at `Decimal("1.15")` × 3, with the coupon `{"percent": 10, "minimum": Decimal("0")}`.

- **T1, `shop/cart.py:11-18`:** `add("pen", 1.15, 3)` stores one dict with the unit price and quantity. Quantities below 1 are rejected, and adding the same name again merges into the existing line.
- **T2, `shop/cart.py:9`:** `coupon` is a plain dict with `percent` and `minimum`, or `None`. Nothing in the repo validates its shape.
- **T3, `shop/cart.py:26-27`:** `subtotal()` sums `unit_price * quantity` as `Decimal`, starting from `Decimal(0)`. It gives 3.45, exact and unrounded.
- **T4, `shop/cart.py:31`:** `total()` applies the coupon only if one is set and `subtotal >= minimum`. Here 3.45 ≥ 0, so it goes on to the discount.
- **T5, `shop/pricing.py:52-53`:** `apply_discount` raises `ValueError` unless `0 <= percent <= 100`.
- **T6, `shop/pricing.py:54`:** It computes `3.45 * (100 − 10) / 100`, which is exactly 3.105. `Decimal` keeps this exact, with no binary-float error.
- **T7, `shop/pricing.py:10-11`:** `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, so 3.105 becomes **3.11**. Half-even rounding would give 3.10 (run below).
- **T8, `shop/cart.py:33`:** If there is no coupon, or the subtotal is below `minimum`, `total()` returns the raw subtotal. In the same cart with `minimum=5`, I got `3.45`.

The code doesn't record why it rounds this way, so these reasons are my inference:

- **`Decimal` instead of float.** `CONTRIBUTING.md:4` states the rule. It keeps 3.105 exactly representable, so a half-cent tie is a real tie that the rounding mode can settle.
- **Half-up instead of Python's default half-even.** `ROUND_HALF_UP` is set explicitly. It matches what a customer expects from "round to the nearest cent", and `tests/test_pricing.py:14-15` pins that behaviour with 2.345 → 2.35. The cost is a small upward bias on ties that half-even would avoid.
- **One rounding at the end.** The discount is computed in full precision and rounded once. Rounding per line item first could drift from the total by a cent or more, and this avoids that. The alternative would be rounding each line to its own cent amount.
- **Rounding inside `apply_discount`.** The result is a valid money amount wherever it is used. The same helper also backs `format_price` (`shop/pricing.py:14-15`), so display and discount use one rule.

- **Verified:**
  1. V1: `python3 -m unittest` → `Ran 4 tests`, OK.
  2. V2: a scratch script (a Python heredoc, run from the repo root and not saved) → the traced case gives subtotal `3.45`, total `3.11`, the unrounded product `3.105`, and the half-even result `3.10`. With `minimum=5`, the total is `3.45`.
  3. V3: the same script with `percent=0` and a unit price of `1.005` → total `3.02`. Without a coupon, `total()` would return the unrounded `3.015` (T8, read, not run).
  4. I deleted the `__pycache__` directories the runs created, and `git status` is clean.
- **Assumed:**
  1. Scope: you asked about the coupon-to-total path, so I left out `parse_price` and `format_price` beyond their link to `_round_cents`.
  2. Coupon shape: I took the `{"percent", "minimum"}` dict from `cart.py:31-32` as the intended format, since nothing else defines it.
  3. Reasons: the repo has no design notes, and the commit messages say nothing about rounding. The reasons for the rounding choices above are inferred.
- **Decided:**
  1. Case: I chose a half-cent tie (3.105) because it shows the rounding mode, and I ran it in memory with no files changed.
- **Unchecked:**
  1. Whether any caller outside this repo sets `coupon`. I searched only this tree.
  2. Percents given as non-integer `Decimal`s were run once (12.5 → 3.02) and are not covered by a test.
- **Suggestions:**
  1. Inconsistent rounding: `shop/cart.py:33`: a total with no coupon, or a coupon below its minimum, is unrounded (a price of 0.333 gives `0.333`), while a coupon total is rounded (V2, V3), so a 0% coupon changes the total (3.015 → 3.02). — Round in `total()` for both paths, or ensure unit prices are already in cents.
  2. Unvalidated coupon: `shop/cart.py:31-32`: a dict missing `minimum` or `percent` raises `KeyError` mid-checkout. — Validate at assignment, or use a small coupon type.
  3. Untested path: `tests/test_pricing.py`: there is no test of `Cart.total()` with a coupon, of the minimum threshold, or of the 100% and 0% limits. Only `apply_discount`'s over-100 rejection and `_round_cents` are covered. — Add a cart-level test for the 3.45 → 3.11 case and for a below-minimum cart.
  4. Private helper under test: `tests/test_pricing.py:15`: the test calls `_round_cents` directly, so a rename of that helper breaks it even if behaviour is unchanged. — Assert through `apply_discount` or `format_price`.
