# bf-small-explain: b39, claude-haiku-5-5, run 1

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.011, 12 turns, 9 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the cart total in `Cart.total()`, which applies the percentage to the unrounded subtotal and rounds the result once, to the cent, with half-up rounding.

The trace follows a one-item cart: a notebook at 1.01 with a 50% coupon whose minimum is 1.00.

T1 shop/cart.py:26-27: `subtotal()` sums `unit_price × quantity` as `Decimal` from `Decimal(0)`, so the subtotal is exact: `Decimal('1.01')`.
T2 shop/cart.py:31: the coupon applies only if `subtotal >= coupon["minimum"]`, compared before any rounding. 1.01 ≥ 1.00, so it applies.
T3 shop/pricing.py:18-21: `apply_discount` multiplies by `(100 − percent)`, divides by 100, and quantizes to `0.01` with `ROUND_HALF_UP`. Here 1.01 × 50 / 100 = 0.505, which becomes 0.51.
T4 shop/pricing.py:14-15: `format_price` rounds again only for display. It does not change the stored total.

The round-half-up choice has no written reason. No record gives it (searched: README.md, CONTRIBUTING.md, `git log -- shop/pricing.py shop/cart.py`, which has one commit). `tests/test_pricing.py:14-15` pins it: `2.345` must become `2.35`. The `Decimal` choice does have a record: CONTRIBUTING.md:7 says money is always `Decimal`, never float, which avoids binary float error on values like 0.505.

Two things follow from the code. The discount is taken from the whole subtotal, not per line, and rounding happens only once at the end. And the rounding is applied only when a coupon applies. Without a coupon, `total()` returns the raw subtotal (`shop/cart.py:33`).

- **Verified:**
  - V1: `cd /tmp/explain-scratch && python3 trace.py > out.txt 2>&1; echo "exit=$?"; cat out.txt` → exit=0; `subtotal Decimal('1.01')`, `discounted raw Decimal('0.505')`, `total Decimal('0.51')`, `format $0.51`, `no coupon total Decimal('0.333')`, `at minimum total Decimal('0.50')`, `below minimum total Decimal('1.00')`. The script is a scratch file outside the repo; it imports the repo's `shop` package via `cwd` and was run without `-I`.
  - V2: `python3 -m unittest > /tmp/explain-scratch/unit.txt 2>&1; echo "exit=$?"` → exit=0, 4 tests OK. The run created `shop/__pycache__` and `tests/__pycache__`, which I removed; `git status --porcelain` is empty afterward.
  - V3: `python3 -c "from decimal import Decimal as D; from shop.cart import Cart; c=Cart(); c.add('notebook', D('1.01')); c.coupon={'percent':50,'minimum':D('1.00')}; print(c.total())"` run from the repository root → `0.51`. Use `PYTHONDONTWRITEBYTECODE=1` to avoid creating `__pycache__`.
- **Unchecked:** No test calls `Cart.total()`, `Cart.add()` or `Cart.remove()`; the coupon path and the minimum check are exercised only by V1 and V3. Nothing ran with unit prices of more than two decimal places in a multi-item cart, or with a percent that is a float or string. `git status --porcelain` read the same before and after the traced runs (both empty).
- **Suggestions:**
  1. Round the no-coupon total: shop/cart.py:33: `total()` returns an unrounded subtotal, so a cart holding 0.333 totals `Decimal('0.333')` with no coupon but `0.33`-style rounding with one (V1 `no coupon total`) — return `_round_cents(subtotal)` or round in `subtotal()`.
  2. Test the cart: tests/test_pricing.py: no test covers the coupon path, so a change to the minimum comparison or the discount base would pass the suite (`python3 -m unittest` runs 4 tests, none on `Cart`) — add one test asserting `0.51` for the V3 case and one at the minimum boundary.
