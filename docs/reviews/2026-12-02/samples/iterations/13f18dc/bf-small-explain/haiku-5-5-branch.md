# bf-small-explain: branch, claude-haiku-5-5

- Plugin: plumb at `13f18dc` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 13f18dc>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon never touches the cart's stored prices. `Cart.total()` takes the subtotal, applies the percentage only when the subtotal meets the coupon's minimum, and rounds to cents only on that discounted path. The unrounded subtotal is returned otherwise.

**Trace of one case: a $29.97 cart with a 15% coupon whose minimum is $20**

- **T1.** `shop/cart.py:26-27` → `subtotal()` sums `unit_price * quantity` over the items, starting from `Decimal(0)`. Three items at 9.99 give `Decimal("29.97")`. Exact decimal arithmetic, no float.
- **T2.** `shop/cart.py:30-31` → `total()` checks `self.coupon and subtotal >= self.coupon["minimum"]`. The minimum is compared against the pre-discount subtotal, so 29.97 ≥ 20 passes.
- **T3.** `shop/cart.py:32` → calls `apply_discount(subtotal, 15)`.
- **T4.** `shop/pricing.py:19-20` → rejects a percent outside 0–100 with `ValueError`.
- **T5.** `shop/pricing.py:21` → computes `29.97 * (100 - 15) / 100` = 25.4745, then `_round_cents` quantizes it to `0.01` with `ROUND_HALF_UP`, giving 25.47.
- **T6.** `shop/pricing.py:10-11` → `_round_cents` is `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`. Half-up means exact halves round away from zero: 2.345 becomes 2.35, while 2.344 becomes 2.34.
- **T7.** `shop/cart.py:33` → if the minimum isn't met, `total()` returns `subtotal` unchanged, unrounded.

**Why it's rounded this way**

- Rounding happens once, at the end, on the final discounted amount. Rounding the subtotal first and then discounting would compound error across steps. Only the final result is rounded.
- `Decimal` avoids binary float drift, so 0.1 + 0.2 style errors don't appear in money.
- `ROUND_HALF_UP` is the rule people expect on receipts. Python's default `ROUND_HALF_EVEN` (banker's rounding) would turn 2.345 into 2.34 and 2.355 into 2.36.
- Rounding happens in `apply_discount`, not in `total()`. That's why the unrounded path differs (see below).

**Verified**

- **V1.** `python3 -m unittest tests.test_pricing -v` → `Ran 4 tests … OK`. This covers parsing, `_round_cents` half-up at 2.345, and rejecting percent 120. It does not test `Cart.total()` at all.
- **V2.** Inline scratch snippet run from the repo root (not kept in the repo), importing `shop.cart.Cart`:
  - subtotal 2.345, coupon `{minimum: 1, percent: 0}` → `total 2.35`
  - three × 9.99, coupon `{minimum: 20, percent: 15}` → `subtotal 29.97 total 25.47`
  - one × 10, coupon `{minimum: 50, percent: 120}` → `below minimum, bad percent -> 10`
  - one × 10, coupon `{minimum: 5, percent: 120}` → `above minimum, bad percent -> percent must be between 0 and 100`

**Decided** (choices this explanation made about the reading)

- Scope was the path from `Cart.add` to `Cart.total()` through `apply_discount`. I did not trace `parse_price` or `format_price` beyond reading them.

**Assumed**

- `grep` found no other place that sets `coupon`. Only `cart.py:9` initialises it to `None`, and nothing in the repo outside `cart.py` references it. The coupon is assigned directly as a dict, so nothing validates its shape in the code I read. Other repositories and runtime-built keys are outside what the search could see.

**Suggestions** (where this could misbehave)

1. `shop/cart.py:33`: an unrounded total leaks out. Without a coupon, a subtotal like 2.345 is returned as-is, while the same cart with a coupon gives 2.35. Scenario: a cart whose unit price has three decimals and no coupon gets a total with a sub-cent amount that `format_price` would later round. Fix: round in `total()` on every path, e.g. `return _round_cents(subtotal)`. [impact: every cart with sub-cent subtotals; likelihood: needs a price with more than two decimals, e.g. from `parse_price("2.345")`; severity: a wrong total shown or charged.]
2. `shop/cart.py:31-32`: the percent is only validated when the minimum is met. Scenario: a coupon with `percent: 120` and a subtotal below its minimum silently returns the full subtotal, and the bad coupon is never reported (V2 line 3). Fix: validate the coupon when it is set, or check the percent before the minimum test.
3. `shop/cart.py:31`: the minimum compares the pre-discount subtotal. That is probably intended, but the code doesn't say so. Add a comment or a test naming the rule.
4. `tests/`: no test covers `Cart.total()`, so the two findings above are not caught. A test for a cart with a coupon, and one for a cart without, would catch them.
