# bf-small-explain: h1, claude-haiku-5-5

- Plugin: plumb at `bcc5687` (h1)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at bcc5687>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon only changes the total in `Cart.total`, which applies the discount to the whole subtotal and then rounds the result once, to the cent, with half-up rounding. I traced one case and ran the code; the behaviour matches the trace.

**Trace** (`shop/cart.py`, `shop/pricing.py`; case: pen 2.50 × 3 and pad 3.33 × 1, then a 15% coupon with a 10.00 minimum)

- **T1** `cart.py:29` `Cart.total()` starts from `self.subtotal()`.
- **T2** `cart.py:26-27` sums `unit_price * quantity` over the items, starting from `Decimal(0)`. Every amount is a `Decimal`, never a float, so the sum is exact. The case gives `10.83` (V1).
- **T3** `cart.py:31` applies the coupon only if one is set and `subtotal >= coupon["minimum"]`. The comparison is inclusive: at exactly the minimum the coupon applies (V1). If the test fails, the function returns the subtotal as it is, with no rounding (`cart.py:33`).
- **T4** `cart.py:32` passes the full subtotal and the percent to `apply_discount`. The discount is not computed per line.
- **T5** `pricing.py:19-20` rejects a percent outside 0–100 with `ValueError`.
- **T6** `pricing.py:21` computes `amount * (100 - percent) / 100` exactly: `10.83 × 85 / 100 = 9.2055`. Then `_round_cents` (`pricing.py:10-11`) quantizes to `Decimal("0.01")` with `ROUND_HALF_UP`, giving `9.21` (V1).
- **T7** `format_price` (`pricing.py:14-15`) runs `_round_cents` again for display. The second pass changes nothing.

**Why the rounding is done this way**

- **Once, at the end.** Only the final total is rounded, so the discount is taken from the exact subtotal and only one rounding error occurs. Rounding each line first would give a different total when the lines carry fractions of a cent. I did not run that alternative, so this comparison is inference.
- **`Decimal`, not float.** Binary floats cannot represent most decimal cents exactly, so ties such as `2.345` could land on the wrong side. Decimal avoids that (V1 shows `10.10 × 95%` and `10.30 × 95%` rounding as expected).
- **Half-up, not banker's rounding.** `ROUND_HALF_UP` is what `test_pricing.py:14-15` pins (`2.345 → 2.35`). The reason for choosing it over `ROUND_HALF_EVEN` is not recorded in the repo; the commit history has only the subject lines I read.

**Decided**
1. **Round once, after the discount:** the discount is applied to the whole subtotal, with a single cent rounding at the end. The alternative (per-line rounding) was not built; the reason is inference (see Assumed 1).

**Assumed**
1. **Reason for per-total rounding:** inferred from the code's shape. Neither the README nor CONTRIBUTING.md was read, and no commit message says why. If the project rounds per line by policy, this explanation is wrong about the intent, not the behaviour.

**Verified**
- V1: `cd <repo root> && PYTHONPATH=. python3 -c '...'` (pen 2.50 × 3, pad 3.33 × 1, coupon 15%/min 10) → `subtotal Decimal('10.83')`, `total 15% Decimal('9.21')`, raw `Decimal('9.2055')`, `apply_discount(10.10, 5) → 9.60`, `apply_discount(10.30, 5) → 9.79`, percent 120 with min 1 → `ValueError: percent must be between 0 and 100`, percent 120 with min 100 → `10.83` (no error, the coupon is simply skipped), no-coupon `2.345` → `Decimal('2.345')`, a 10% coupon on `2.345` → `2.11`, and a 2.345 subtotal at a minimum of 2.345 → `2.11` (boundary applies).
- V2: `PYTHONPATH=. python3 -m unittest tests.test_pricing` → `Ran 4 tests … OK`.
- Note: `python3 -I -m unittest` failed with `ModuleNotFoundError` because `-I` drops the working directory from the import path. That is a run-setup issue, not a code fault.

**Unchecked**
- The `Cart.add` path and `remove`, `item_count`, and `parse_price` were not traced through a coupon; they don't touch the discount.
- Float or non-integer percents (e.g. `0.1` passed as a float) were not run. `Decimal(0.1)` would carry binary noise into the discount.
- Negative unit prices or an empty cart with a coupon were not run.

**Suggestions**
1. **Validate coupons where they are set.** `coupon` is a plain dict assigned directly, and the percent is checked only when the minimum is met (V1: percent 120 with an unmet minimum returns a total without error). This hides bad coupon data until a large enough cart. Validate `percent` and `minimum` at assignment, or in a `Coupon` type.
2. **Check unit prices.** `add` checks `quantity` but not `unit_price`, so a negative price is accepted and reduces the subtotal. Reject non-positive prices where items are added.
3. **Consider rounding the no-coupon total too.** Without a coupon, `total()` returns the raw subtotal (V1: `2.345`). Prices with more than two decimals (which `parse_price` accepts) reach the customer unrounded. Round in `total()` for both branches, or validate price precision on entry.

**One check to run:** the V1 command above. With the rounding in place, the outputs `9.21` and `9.60`/`9.79` confirm the half-up behaviour; the `2.345` no-coupon line shows the unrounded case in Suggestion 3.
