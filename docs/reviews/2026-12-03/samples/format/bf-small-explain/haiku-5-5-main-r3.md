# bf-small-explain: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon is applied in `Cart.total()`: it discounts the pre-discount subtotal, and the result is rounded to the cent once, at the end. Tests pass (4 run, OK), and the traced case gives a $59.97 subtotal and a $50.97 total.

**Trace of one case:** a mug at 19.99 × 3, with a 15% coupon that needs a $50 minimum.

- **T1** `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` from `Decimal(0)`, giving 19.99 × 3 = 59.97.
- **T2** `shop/cart.py:31`: `total()` reads `self.coupon`, a plain dict the caller sets (`cart.py:9` defaults it to `None`). It checks `subtotal >= minimum` before the discount, so the minimum applies to the undiscounted amount, and equal to the minimum qualifies.
- **T3** `shop/cart.py:32` calls `apply_discount(59.97, 15)`.
- **T4** `shop/pricing.py:19-20`: the percent must be in 0..100, otherwise `ValueError`.
- **T5** `shop/pricing.py:21`: computes `59.97 * (100 - 15) / 100` = 50.9745, exactly, because everything is `Decimal`.
- **T6** `shop/pricing.py:11`: `_round_cents` quantizes to 0.01 with `ROUND_HALF_UP` → 50.97. This is the only rounding on the coupon path.
- **T7** `shop/pricing.py:14-15`: `format_price` adds `$` for display only. It is not part of the calculation.

**Why the rounding is the way it is:**

- Money is `Decimal`, not float (`CONTRIBUTING.md`, line 4). Binary floats can't represent most cent values, so sums and percentages drift.
- The discount is applied to the whole subtotal and rounded once. Rounding each line first would make the total differ by cents from rounding the sum once. The code has no per-line discount, so this is an inference from the design, not something a test pins.
- `ROUND_HALF_UP` is set explicitly because Python's `quantize` default is `ROUND_HALF_EVEN` (banker's rounding). Under half-even, 2.345 would become 2.34. The test at `tests/test_pricing.py:14-15` pins 2.345 → 2.35, which is the reason the explicit mode matters. I did not run the half-even comparison; this is from Python's documented default.

**Verified:**

- V1: `python3 -m unittest` (repo root) → `Ran 4 tests … OK`
- V2: `PYTHONPATH=. python3 -c "<trace script>"` (cart, coupon, and edge cases, in a scratch invocation not kept in the repo) →
  - `case1 subtotal 59.97 total 50.97`
  - `raw before round 50.9745`
  - `half-up 2.345 2.35  2.355-> 2.36`
  - `no coupon 3dp total 1.005`
  - `min not met 10`
  - `subtotal == min 45.00`
  - `float price -> TypeError unsupported operand type(s) for +: 'decimal.Decimal' and 'float'`

  Note: `python3 -I` failed in this run (`ModuleNotFoundError: No module named 'shop'`) because isolated mode drops the working directory from the import path. `PYTHONPATH=.` was used instead.

**Unchecked:**

- No test covers `Cart.total()` or the coupon path. The only test is `_round_cents` and `apply_discount` rejecting 120.
- I searched the repo for `coupon|discount|round`. Only `shop/cart.py`, `shop/pricing.py` and `tests/test_pricing.py` match. Callers outside this repository are not visible.

**Assumed:**

- 1. Coupon shape: `{"percent": int, "minimum": Decimal}`. This is inferred from `cart.py:31-32`. Nothing in the repo validates it. If a caller passes a float minimum, the comparison still works, but a float percent would fail at `Decimal(percent)`.

**Suggestions:**

1. `shop/cart.py:29-33`: `total()` returns the unrounded value when no coupon applies or the minimum isn't met. With a 1.005 unit price, `total()` returns `1.005` (V2). Only `format_price` rounds. A caller that charges `total()` directly would charge a sub-cent amount. Fix: quantize in `total()` (or `subtotal()`) so every return path is rounded to the cent.
2. `shop/cart.py:11-18`: `add()` accepts any `unit_price`. A float fails only later, inside `subtotal()` with a `TypeError` (V2). The failure is loud (good), but it surfaces far from the bad input. Fix: check `isinstance(unit_price, Decimal)` in `add()`.
3. `tests/test_pricing.py`: nothing tests the coupon path end to end. The 59.97 case with a 15% discount (→ 50.97) and the minimum boundary (45 with minimum 50 is unaffected; exactly 50 qualifies) would each catch a regression in `total()`.
