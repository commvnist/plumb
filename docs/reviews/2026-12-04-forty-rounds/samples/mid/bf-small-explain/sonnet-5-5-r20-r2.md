# bf-small-explain: r20, claude-sonnet-5-5, run 2

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.152, 12 turns, 8 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total in exactly one place, `Cart.total()`. It takes the percentage off the pre-discount subtotal and rounds the result to cents, half-up. Nothing in the repo records why half-up was chosen.

The traced case is one $10.30 pen with a 5% coupon (minimum spend $10). The total comes out at $9.79.

- **T1, `shop/cart.py:11-18`:** `add("pen", Decimal("10.30"))` stores the line with quantity 1.
- **T2, `shop/cart.py:9`:** the coupon is a plain attribute, `None` by default. Nothing validates it or has a setter. The case sets `{"percent": 5, "minimum": Decimal("10")}`.
- **T3, `shop/cart.py:26-27`:** `subtotal()` sums `unit_price * quantity` starting from `Decimal(0)`. Here that is `10.30`. It is not rounded.
- **T4, `shop/cart.py:31`:** the coupon applies only if one is set and `subtotal >= minimum`. The minimum is checked against the pre-discount subtotal, so `10.30 >= 10` passes. With a minimum of 20, `total()` returned `10.30` unchanged.
- **T5, `shop/pricing.py:19-20`:** `apply_discount` rejects a percent outside 0–100 with `ValueError`.
- **T6, `shop/pricing.py:21`:** it computes `10.30 * (100 - 5) / 100`, which is exactly `9.785`. Decimal arithmetic keeps this exact, with no binary-float error.
- **T7, `shop/pricing.py:10-11`:** `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, giving `9.79`. `format_price` (`pricing.py:14-15`) rounds again when it prefixes `$`, which changes nothing here.

The rounding choices come from two places.

- **Decimal rather than float:** `CONTRIBUTING.md` says "Money is always `Decimal`, never float." That is why the `9.785` tie is exactly representable. The alternative, float, would have turned the tie into `9.78499…` or `9.78500…` unpredictably.
- **Rounding once, at the end:** `apply_discount` multiplies, divides, then rounds a single time. The alternative of rounding the discount amount and subtracting would give a different cent in some cases. The history has no commit message or review thread on this, so the single rounding is (inferred).
- **Half-up rather than Python's default half-even:** on the same value, half-even gives `9.78` and half-up gives `9.79`. `tests/test_pricing.py:14-15` pins half-up (`2.345 → 2.35`), so that is the contract. Why it was chosen is unrecorded. Half-up is the schoolbook convention, but nothing in the repo says that was the reason.

- **Decided:**
  1. Scope and case: I traced only the coupon path through `Cart.total()` and `apply_discount`, using one tie-value case (`10.30` at 5%), because a tie is the only input where the rounding mode shows.
- **Assumed:**
  1. Coupon shape: `{"percent", "minimum"}` is the only shape in use. Nothing in the repo constructs a coupon, so this comes from `cart.py:31-32` alone. If coupons carry other fields, the trace misses them.
- **Verified:**
  1. `python3 -m unittest` → `Ran 4 tests … OK`.
  2. A `python3 -I` heredoc run from the repo root with the pen case → printed `9.785 9.79 $9.79 9.78`, then `10.30` for the below-minimum run, then `0.005 $0.01`. It changed nothing in the tree. To rerun it, paste the heredoc; the output above is the expected result.
- **Unchecked:** I did not run percents above 100 or negative quantities. Those are read from `pricing.py:19` and `cart.py:12` only.
- **Suggestions:**
  1. Unrounded total without a coupon: `shop/cart.py:33`: a sub-cent price (`0.005`) returns `0.005` from `total()` when no coupon applies, and only `format_price` rounds it (the `0.005` run above). `total()` is therefore inconsistent: it is rounded with a coupon and unrounded without one. Fix: return `_round_cents(subtotal)` here too, or round in `subtotal()`.
  2. Duplicate names ignore price: `shop/cart.py:14-17`: adding the same name at a different `unit_price` silently keeps the old price (read, not run). Fix: key on name and price, or raise on mismatch.
  3. Unvalidated coupon: `shop/cart.py:31`: a coupon missing `minimum` or `percent` raises `KeyError` inside `total()`, and a float `percent` such as `0.1` flows into `Decimal(percent)` with its binary noise (read, not run). Fix: validate and convert when the coupon is set.
  4. Missing coverage: `tests/test_pricing.py`: nothing covers `Cart.total()` with a coupon, the minimum threshold, or a tie value like `9.785`, so switching to half-even would only fail the `_round_cents` test, not a cart-level one. Fix: add a cart test for the traced case.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..dfb9876
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/cart.cpython-313.pyc b/shop/__pycache__/cart.cpython-313.pyc
new file mode 100644
index 0000000..d7a908a
Binary files /dev/null and b/shop/__pycache__/cart.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..e7758ff
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..031ecd0
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..ddd65c8
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
```
