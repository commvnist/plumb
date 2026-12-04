# bf-small-explain: main, claude-sonnet-5-5, run 2

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.148, 9 turns, 5 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only through `Cart.total` calling `apply_discount`, and `apply_discount` rounds to cents. The rounding is half-up (ties round away from zero), but only when a coupon applies.

The trace uses a cart with 3 × `Decimal("3.33")` and a coupon `{"percent": 15, "minimum": Decimal("5")}`. I ran it. `subtotal()` gave 9.99 and `total()` gave 8.49.

- **T1, `shop/cart.py:9`:** the coupon is a plain dict, `None` by default. Nothing in `Cart` validates its shape or has a setter, so callers assign `cart.coupon = {...}` directly.
- **T2, `shop/cart.py:26-27`:** `subtotal()` sums `unit_price * quantity` starting from `Decimal(0)`, so it stays a `Decimal`. Here that is 3.33 × 3 = 9.99. It is not rounded.
- **T3, `shop/cart.py:31`:** `total()` applies the coupon only if one is set and `subtotal >= coupon["minimum"]`. Here 9.99 ≥ 5, so it applies. A 4.00 cart with the same coupon returned 4.00 unchanged.
- **T4, `shop/pricing.py:52-53`:** `apply_discount` rejects a percent outside 0–100 with `ValueError`.
- **T5, `shop/pricing.py:54`:** it computes `9.99 * (100 - 15) / 100 = 8.4915` exactly, because `Decimal` does not introduce float error. It then calls `_round_cents`.
- **T6, `shop/pricing.py:10-11`:** `_round_cents` calls `quantize(Decimal("0.01"), ROUND_HALF_UP)`, which turns 8.4915 into 8.49. That value is the total.

The reasons for the rounding are mostly inferred, because the commit messages are only subjects and record none.

- **Decimal and exact intermediate:** `CONTRIBUTING.md` says money is always `Decimal`, never float. The discount is multiplied first and divided by 100 afterwards, with the rounding done once at the end, so no intermediate rounding error builds up (inferred). The alternative would be rounding the discount amount and subtracting it, which can differ by a cent.
- **Half-up instead of Python's default:** `quantize` defaults to banker's rounding (`ROUND_HALF_EVEN`). The code overrides it with `ROUND_HALF_UP`, and `tests/test_pricing.py:14-15` pins 2.345 → 2.35. This matches the convention shoppers expect, since banker's rounding would give 2.34 (inferred).
- **Rounding inside `apply_discount`:** every discounted total is a whole number of cents, and callers cannot forget the rounding (inferred).

- **Decided:**
  1. Case: I used a mid-sized cart with a percent coupon, the main path from `Cart.total` to `_round_cents`. I did not trace `format_price` or `parse_price`.
- **Assumed:**
  1. Reasons: the rationale for each design choice above comes from the code and `CONTRIBUTING.md`, not from any recorded decision. If the authors intended something else, those reasons are wrong.
- **Verified:**
  1. `python3 -m unittest` → OK, 4 tests ran.
  2. A Python snippet run from the repository root → `Cart` with 3 × 3.33 and a 15% coupon printed subtotal 9.99 and total 8.49. A 0.15 item with a 12.5% coupon (0.13125) printed 0.13. A 4.00 cart below the minimum printed 4.00. A 9.999 item with no coupon printed 9.999.
  - **Check to repeat:** set `cart.coupon` to a 15% coupon on a 3 × 3.33 cart and `total()` should return `Decimal("8.49")`.
- **Suggestions:**
  1. Unrounded no-coupon total: `shop/cart.py:33`: a cart with no coupon, or one below the minimum, returns the raw subtotal without rounding, while the coupon path is rounded. A 9.999 item gave 9.999 (the run above). Fix: round the subtotal in `total()` by making `_round_cents` public or rounding in `Cart`.
  2. Float percent: `shop/pricing.py:54`: `Decimal(percent)` on a float such as `12.1` carries binary error into the result. This contradicts the money rule. Fix: reject floats or convert via `Decimal(str(percent))`.
  3. Unvalidated coupon dict: `shop/cart.py:31`: a coupon missing `"minimum"` or `"percent"` raises a bare `KeyError`. Fix: validate it when assigned.
  4. Rounding tests: `tests/test_pricing.py`: only `_round_cents` and the over-100 case are tested, and `Cart.total` is never tested with a coupon. A change to the formula or the minimum check would pass all four tests. Fix: add a cart test for 8.49, one for below the minimum, and one for exactly the minimum.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..4c4a00c
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/cart.cpython-313.pyc b/shop/__pycache__/cart.cpython-313.pyc
new file mode 100644
index 0000000..60e4bec
Binary files /dev/null and b/shop/__pycache__/cart.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..44d3a20
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..997ea6b
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..cf625eb
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
```
