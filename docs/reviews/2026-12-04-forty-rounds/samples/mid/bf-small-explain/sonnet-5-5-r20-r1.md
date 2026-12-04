# bf-small-explain: r20, claude-sonnet-5-5, run 1

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.161, 9 turns, 5 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only inside `Cart.total()`, and the discounted amount is rounded to cents half-up. The no-coupon total is never rounded. I traced one case: a 10.10 item with a 15% coupon that needs a 10 minimum.

The coupon is a plain dict that a caller assigns to `cart.coupon`, and nothing in the repo does that for you. The tests in `tests/test_pricing.py` cover `shop/pricing.py` but not `Cart`.

- T1. `shop/cart.py:9` starts `coupon` as `None`. The case sets `cart.coupon = {"percent": 15, "minimum": Decimal("10")}`. `Cart.add` (`shop/cart.py:11-18`) stores `{"name", "unit_price", "quantity"}`, and `pen` at 10.10 × 1 is the only item.
- T2. `total()` (`shop/cart.py:29`) calls `subtotal()` (`shop/cart.py:26-27`). That sums `unit_price * quantity` as `Decimal`, starting from `Decimal(0)`, which gives 10.10. It is exact and unrounded.
- T3. `shop/cart.py:31` applies the coupon only if one is set and `subtotal >= minimum` (10.10 ≥ 10). The comparison is inclusive, so a subtotal exactly at the minimum qualifies. Below the minimum, or with no coupon, line 33 returns the raw subtotal.
- T4. `apply_discount(10.10, 15)` (`shop/pricing.py:51`) first rejects a percent outside 0–100 (line 52). It then computes `amount * (100 - percent) / 100` as `10.10 × 85 / 100 = 8.585` (line 54).
- T5. `_round_cents` (`shop/pricing.py:43-44`) quantizes to `0.01` with `ROUND_HALF_UP`, so 8.585 becomes 8.59. `total()` returns that `Decimal`.
- T6. `format_price` (`shop/pricing.py:47-48`) rounds again and prefixes `$`, giving `$8.59`. Rounding an already-rounded value changes nothing. For a cart with no coupon, `format_price` is the only place rounding happens.

I found no record of why the rounding is half-up, or why it happens only after the discount. The README, CONTRIBUTING and commit messages are silent on it. These reasons are inferred from the code and the tests:

- **Decimal, not float:** `CONTRIBUTING.md:4` says "Money is always `Decimal`, never float". With binary floats, a value like 8.585 can't be held exactly, so a tie could land on either side. `Decimal` keeps the tie exact.
- **Half-up, not Python's default:** `Decimal.quantize` defaults to the context's rounding, which is half-even. For this case that gives 8.58, as V1 shows. Half-up gives 8.59, the "round 5 up" rule customers expect from a receipt. `tests/test_pricing.py:15-16` pins it with 2.345 → 2.35. That a customer-facing total should match what people expect is my inference, not something recorded.
- **Multiply first, divide last, then round once:** the discount is computed in one expression and rounded only at the end. Rounding the multiplier or an intermediate step would add error. The cost is that the subtotal stays unrounded, so a subtotal like 10.005 (a unit price with more than two decimals) passes through unchanged.
- **Round inside `apply_discount`:** every caller gets a cent-precise discounted amount. The alternative is rounding in `total()`, which would also cover the no-coupon path. The cost of the current choice is that the two paths return different precision.

- **Decided:**
  1. Scope and case: I traced only the coupon path through `Cart.total()` and `apply_discount`. I chose a 10.10 item at 15% because 8.585 is an exact half-cent tie, so it shows what the rounding mode decides. A non-tie case would not.
- **Assumed:**
  1. Coupon shape: the `{"percent", "minimum"}` dict is read only from `shop/cart.py:31-32`. I assumed callers build it that way, since nothing in the repo does. If a caller passes something else, `total()` fails with `KeyError` or `TypeError`.
- **Verified:**
  - V1. `PYTHONDONTWRITEBYTECODE=1 python3 -I -c '<the case above, plus a half-even comparison>'` → subtotal `10.10`, total `8.59`, `format_price` `$8.59`. Half-even would give `8.58`. With the minimum raised to 20 the total is `10.10`. A cart with no coupon holding a 10.005 item returns `10.005`, which `format_price` shows as `$10.01`. This run used the code as it stands. It edits nothing tracked, and it is the one check you can run. It prints the numbers above and does not assert them.
  - V2. `python3 -m unittest` → 4 tests, OK. It left untracked `__pycache__` directories in `shop/` and `tests/`, which `git status` shows. They can be deleted.
- **Unchecked:** `Cart.remove`, `item_count` and the quantity check were not traced. No test covers `Cart` at all.
- **Suggestions:**
  1. Unrounded no-coupon total: `shop/cart.py:33`: a cart with a 10.005 item returns `10.005` from `total()` (V1), while a cart with a coupon returns cents — round the subtotal in `total()`, or document that callers must use `format_price`.
  2. Float percent: `shop/pricing.py:54`: `Decimal(percent)` of a float such as 15.1 carries binary noise, which breaks the "never float" rule — accept only int or `Decimal` percents, or convert via `Decimal(str(percent))`.
  3. Untyped coupon: `shop/cart.py:31`: a missing `minimum` or `percent` key raises a bare `KeyError` at `total()` time, not when the coupon is assigned — add a `set_coupon` method that validates it.
  4. No coupon test: `tests/test_pricing.py`: nothing pins the half-up tie, the inclusive minimum, or the below-minimum path through `Cart.total()` — add tests for V1's cases.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..193ff68
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/cart.cpython-313.pyc b/shop/__pycache__/cart.cpython-313.pyc
new file mode 100644
index 0000000..792dac0
Binary files /dev/null and b/shop/__pycache__/cart.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..3842732
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..844552b
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..91a84e8
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
```
