# bf-small-explain: branch, claude-haiku-5-5

- Plugin: plumb at `5ee2d90` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 5ee2d90>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon only touches `Cart.total()`. If the subtotal meets the coupon's minimum, the subtotal is multiplied by `(100 − percent)/100` and rounded once to cents, half-up. Otherwise the unrounded subtotal is returned.

**Trace of one case: mug 2 × 4.99, pen 1 × 0.01, then 9 more pens, 15% off with a 10.00 minimum**

- **T1** `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` over the items, starting from `Decimal(0)`. Nothing is rounded here. The first cart subtotals to 9.99.
- **T2** `shop/cart.py:29-30`: `total()` takes that subtotal.
- **T3** `shop/cart.py:31`: the discount runs only if `self.coupon` is set and `subtotal >= coupon["minimum"]`. At 9.99 against a 10.00 minimum, the total stays 9.99. Adding 9 pens makes the subtotal 10.08, which meets the minimum.
- **T4** `shop/cart.py:32`: `apply_discount(subtotal, percent)` is called.
- **T5** `shop/pricing.py:19-20`: `apply_discount` rejects a percent outside 0–100 with `ValueError`.
- **T6** `shop/pricing.py:21`: it computes `amount * (100 - percent) / 100` in `Decimal`. For 10.08 at 15% that is exactly 8.568, with no intermediate rounding.
- **T7** `shop/pricing.py:10-11`: `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, which rounds ties away from zero. 8.568 becomes 8.57.
- **T8** `shop/cart.py:33`: when the coupon is absent or below the minimum, the unrounded subtotal is returned.

Coupons are never set by the code in this repo. `cart.py:9` sets `self.coupon = None`, and a search for `coupon|discount|round` across the repo finds no setter. A caller must assign `cart.coupon` directly, shaped as `{"minimum": Decimal, "percent": int}`. The search covers only this repository.

**Why it rounds this way:** the amounts are `Decimal`, not `float`, so the arithmetic is exact in decimal and does not produce values like 8.5680000001. The multiply and divide happen before the single rounding step, so the rounding error is at most half a cent, applied once to the total. Rounding once at the end of the total avoids the drift that per-line rounding can introduce when a discount is spread across items. Half-up is the rule the code and its test pin (`tests/test_pricing.py:14-15`: 2.345 → 2.35).

**Decided**
1. **Round once, at the discounted total, half-up:** judgment. The strongest alternative is per-line rounding, which would hold each line to cents but can disagree with the total. Half-even (banker's) rounding is the other common choice; the test at `test_pricing.py:15` would fail under it (2.345 would give 2.34), so the suite pins half-up.
2. **Discount applies to the whole subtotal, and the minimum is checked against the pre-discount subtotal:** judgment; no record or comment states the intent.

**Assumed**
3. **Unit prices are `Decimal`:** the repo has no caller that passes them, so this rests on `Cart.add`'s signature and nothing else. If wrong, `subtotal()` raises `TypeError` on the first `Decimal + float`. That is inferred, not run.
4. **The coupon dict's `minimum` is a `Decimal` and `percent` an int:** comparisons and `Decimal(percent)` work for these. A different type is not tested.

**Verified**
- **V1:** `cd /tmp/sample-bf-small-explain-pok5nca6/work && python3 -m unittest -q` → `Ran 4 tests in 0.000s`, `OK`, exit 0.
- **V2:** run in a scratch copy of `shop/` taken from the clean tree at `cfe733c`, at `/tmp/explain-scratch`: `cd /tmp/explain-scratch && python3 trace.py` → exit 0, output:
  ```
  subtotal 9.99
  total with 15% (subtotal 9.99 < 10 min): 9.99
  subtotal 10.08 total 8.57
  raw product 8.568
  tie 0.005 at 50% off of 0.01: 0.01
  tie 2.345: 2.35
  no coupon total: 0
  no coupon unrounded: 1.001
  ```
  The script, kept in full (it was run as `python3 trace.py`, no `-I`):
  ```python
  from decimal import Decimal
  from shop.cart import Cart
  from shop.pricing import apply_discount, _round_cents

  c = Cart()
  c.add("mug", Decimal("4.99"), 2)   # 9.98
  c.add("pen", Decimal("0.01"), 1)   # 0.01
  print("subtotal", c.subtotal())
  c.coupon = {"minimum": Decimal("10"), "percent": 15}
  print("total with 15% (subtotal 9.99 < 10 min):", c.total())
  c.add("pen", Decimal("0.01"), 9)   # subtotal 10.08
  print("subtotal", c.subtotal(), "total", c.total())
  print("raw product", Decimal("10.08") * (Decimal(100) - Decimal(15)) / Decimal(100))
  print("tie 0.005 at 50% off of 0.01:", apply_discount(Decimal("0.01"), 50))
  print("tie 2.345:", _round_cents(Decimal("2.345")))
  print("no coupon total:", Cart().total(), )
  d = Cart(); d.add("x", Decimal("1.001"), 1); print("no coupon unrounded:", d.total())
  ```
  (`python3 -I` failed with `ModuleNotFoundError` because `-I` ignores the working directory and `PYTHONPATH`; that failure is a harness detail, not a code result.)

**Unchecked**
- Callers outside this repo that set `coupon`, and whatever values they pass.
- Float unit prices (assumption 3), not run.
- The tests cover `_round_cents` and the `ValueError` only. Nothing exercises `Cart.total()` or the coupon path, so a change to the `>=` at `cart.py:31` or the rounding in `total()` would not be caught.

**Suggestions**
5. **Totals round only when a coupon applies:** `cart.py:33` returns the raw subtotal, so a cart with a sub-cent price shows `1.001` with no coupon (V2). Impact: any caller that formats totals without `format_price`. Fix: quantize in `total()` for both branches.
6. **Percent is checked late:** `pricing.py:19` runs only inside `total()`, so an invalid `coupon["percent"]` stays silent until a total is requested. Fix: validate when the coupon is set, or make the coupon a small type that validates on construction.
7. **Missing tests for the coupon path:** a test asserting `Cart.total()` for the 9.99 and 10.08 cases in V2 would catch the `>=` change and the rounding change, and nothing in the current suite does. I have not run either break; the claim is inferred from the test file, which only imports `pricing`.
