# bf-small-explain: final, claude-haiku-5-5, run 1

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.012, 11 turns, 8 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon is applied only to the cart's subtotal, and only when that subtotal meets the coupon's minimum. The discount is then rounded once, to the cent, with half-up rounding. The explanation changes nothing: `git status --porcelain` was identical before and after my runs.

The trace follows one case: three Mugs at 3.30 with a 5% coupon that needs a 5.00 minimum.
T1 shop/cart.py:26-27: `subtotal()` sums `unit_price × quantity` starting from `Decimal(0)`, giving 9.90.
T2 shop/cart.py:31: the coupon applies only if one is set and `subtotal >= coupon["minimum"]`. The check is inclusive and runs on the pre-discount subtotal, so 9.90 qualifies.
T3 shop/cart.py:32 and shop/pricing.py:18-21: `apply_discount(9.90, 5)` checks that 5 is within 0–100, then computes 9.90 × 95 / 100 = 9.405 exactly.
T4 shop/pricing.py:10-11: `_round_cents` quantizes to 0.01 with `ROUND_HALF_UP`, so the tie 9.405 becomes 9.41. Half-even would have given 9.40.
T5 shop/pricing.py:14-15: `format_price` rounds again, which changes nothing here, and prints `$9.41`.
T6 shop/cart.py:33: with no coupon, or with a subtotal below the minimum, `total()` returns the subtotal unrounded. A single Pen at 0.333 totals 0.333.

No record gives the reason for half-up rounding, or for rounding once on the total rather than per line. No record gives it either way (searched: README.md, CONTRIBUTING.md, `git log -L10,11:shop/pricing.py`, and the two commit messages). CONTRIBUTING.md:4 gives the general rule that money is `Decimal`, never float. tests/test_pricing.py:14-15 pins half-up for `_round_cents`.

- **Decided:**
  1. Case choice: I traced 3 × 3.30 at 5% off because its discount lands exactly on a half-cent tie, which shows the rounding mode.
- **Assumed:**
  1. Minimum semantics: the coupon minimum is meant to be checked against the pre-discount subtotal, as shop/cart.py:31 does. The code does not say whether that is the intended business rule.
- **Verified:**
  - V1: scratch copy of the trace script below, run as `cd /tmp/explain-scratch && python3 trace.py > trace.out 2>&1; echo "exit=$?"` → exit=0. Output: subtotal 9.90; no coupon total 9.90; with coupon total 9.41; format $9.41; raw discount 9.405; below minimum total 9.90; unrounded no-coupon total 0.333.
  ```python
  from decimal import Decimal
  from shop.cart import Cart
  from shop.pricing import apply_discount, format_price

  c = Cart()
  c.add("Mug", Decimal("3.30"), quantity=3)
  print("subtotal", c.subtotal())
  print("no coupon total", c.total())
  c.coupon = {"percent": 5, "minimum": Decimal("5")}
  print("with coupon total", c.total())
  print("format", format_price(c.total()))
  print("raw discount", Decimal("9.90") * 95 / 100)
  c.coupon = {"percent": 5, "minimum": Decimal("10")}
  print("below minimum total", c.total())
  c2 = Cart()
  c2.add("Pen", Decimal("0.333"), quantity=1)
  print("unrounded no-coupon total", c2.total())
  ```
  - V2: in the scratch copy, `python3 -I -m unittest > unit.out 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests … OK". Only the helpers are tested.
  - V3: `git status --porcelain` before and after the runs, compared with `cmp` → identical.
  - V4: `git log -L10,11:shop/pricing.py` → only commit 8bbd32b, with an empty commit body.
  - V5: `grep -rn "Cart" tests/` → no matches (exit=1).
- **Unchecked:**
  - The one-command check, run from a fresh temp copy, prints `9.41` then `0.333`. It exits 0 and was run as I wrote it.
  - `Cart` has no tests at all, so the coupon path in `total()` is only exercised by the trace above.
  - Not run: a coupon dict missing `"minimum"` or `"percent"` (a KeyError from shop/cart.py:31-32), negative prices, and a `percent` of a non-numeric type.
- **Suggestions:**
  1. Sub-cent totals without a coupon: shop/cart.py:33: a cart with a 0.333 item returns 0.333, while the coupon path returns whole cents (V1 output). Fix: round the return value of `total()` on both paths, which needs `_round_cents` made public or a wrapper added.
  2. Unhelpful coupon errors: shop/cart.py:31-32: a coupon without `"minimum"` or `"percent"` fails with a bare KeyError. Fix: validate the coupon dict when it is assigned, so the error names the missing key.
