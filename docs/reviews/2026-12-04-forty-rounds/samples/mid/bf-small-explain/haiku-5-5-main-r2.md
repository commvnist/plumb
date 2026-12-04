# bf-small-explain: main, claude-haiku-5-5, run 2

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.010, 13 turns, 9 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon is applied only inside `Cart.total()`: it takes the unrounded subtotal, multiplies it by the discount, and rounds to cents once at the end.

Trace of one case, a $10.525 subtotal with a 50% coupon:

- T1. `shop/cart.py:11-18`: `add` stores each line as `unit_price` and `quantity`, and merges repeated names. The `Decimal` values come in unrounded, as `parse_price` returns them.
- T2. `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` into `Decimal(0)`, so no rounding happens here. The probe gives 0.525 + 10.00 = `10.525`.
- T3. `shop/cart.py:31`: `total()` checks `self.coupon` and that the subtotal meets `coupon["minimum"]`. No method sets `coupon`; it is a plain dict with `percent` and `minimum` keys, assigned from outside the class.
- T4. `shop/cart.py:32` → `shop/pricing.py:18-21`: `apply_discount` rejects a percent outside 0–100, then computes `amount * (100 - percent) / 100` and passes the result to `_round_cents`. For this case, 10.525 × 50 / 100 = 5.2625, which rounds to `5.26`.
- T5. `shop/pricing.py:10-11`: `_round_cents` quantizes to 0.01 with `ROUND_HALF_UP`. Without a coupon, or below the minimum, `total()` returns the unrounded `10.525` (`shop/cart.py:33`), and `format_price` (`shop/pricing.py:14-15`) rounds it only when displayed, to `$10.53`.

Why the rounding is done this way:

- Money is `Decimal`, never float (`CONTRIBUTING.md:4`). Decimal arithmetic is exact at these magnitudes, so the only inexact step is the one quantize at the end.
- The discount is calculated as one multiplication and divided once, then rounded once. Rounding each line before discounting would give a different total whenever lines are split, and the code has one rounding point instead. That per-line alternative is inferred from the design; I did not run it.
- `ROUND_HALF_UP` is explicit, so the result doesn't depend on Python's default context rounding. `tests/test_pricing.py:14-15` pins the behaviour: `2.345` → `2.35`. The contrast with Python's default `ROUND_HALF_EVEN` is my understanding of the stdlib, not something I ran.

- **Decided:**
  1. Explanation scope: one case (a $10.525 subtotal with a 50% coupon) plus the no-coupon and below-minimum paths. I did not trace coupons that stack or multiple items with per-line discounts.
- **Assumed:**
  1. Coupon source: the coupon dict is supplied by the caller. Nothing in these three files creates or validates it. If a loader elsewhere in the project builds it, that code is outside what I read.
- **Verified:**
  - V1. `python3 -m unittest` → `Ran 4 tests … OK`, exit 0.
  - V2. Probe run from the repo root with `python3 -c` (cart with items 0.525 and 10.00, then coupon 50%/min 5, no coupon, and coupon 15%/min 50) → subtotal `10.525`; total with coupon `5.26`, `$5.26`; no-coupon total `10.525`, displayed `$10.53`; below-minimum total `10.525`. Exit 0.
- **Unchecked:** Callers of `Cart` and `apply_discount` outside these files; git history for why `coupon` is a dict rather than a type; whether any caller passes a float percent.
- **Suggestions:**
  1. Unrounded total without a coupon: `shop/cart.py:33`: `total()` returns `10.525` when no coupon applies, so any arithmetic or comparison on it sees sub-cent values (V2 shows it). Fix: return `_round_cents(subtotal)` from `total()`.
  2. Unchecked coupon shape: `shop/cart.py:31-32`: a missing or misspelled `percent` or `minimum` key raises `KeyError` at checkout instead of when the coupon is set (inferred from the dict access; not run). Fix: validate the coupon when it is assigned, or give `Cart` a setter that does it.
  3. Non-finite input: `shop/pricing.py:6-7`: `parse_price("NaN")` returns a `Decimal` NaN, which can pass through to `_round_cents` and fail there with an `InvalidOperation` that doesn't name the input (inferred; not run). Fix: reject non-finite values in `parse_price`.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..21ed909
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/cart.cpython-313.pyc b/shop/__pycache__/cart.cpython-313.pyc
new file mode 100644
index 0000000..3471881
Binary files /dev/null and b/shop/__pycache__/cart.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..edeb59b
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..8e58d21
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..232a9d0
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
```
