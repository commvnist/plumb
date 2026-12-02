# bf-small-explain: main, claude-haiku-5-5

- Plugin: plumb at `2c9ac78` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2c9ac78>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon never touches the cart's stored items. `Cart.total()` takes the subtotal, and if a coupon is set and the subtotal meets its minimum, it returns the subtotal reduced by the percent, rounded to the cent. Otherwise it returns the subtotal unchanged.

**Walk-through (one case: two items, subtotal 25.00, coupon 10% off with a 20.00 minimum)**

1. `Cart.add` (`shop/cart.py:11-18`) stores each line as `{name, unit_price, quantity}`. Repeat adds of the same name bump the quantity.
2. `Cart.subtotal` (`shop/cart.py:26-27`) sums `unit_price * quantity` starting from `Decimal(0)`. Nothing is rounded here, so the sum keeps whatever precision the prices carry.
3. A coupon is a plain dict assigned to `cart.coupon`, with `minimum` and `percent` keys. Nothing in the repo sets it except `__init__` (`shop/cart.py:9`), so callers assign it directly and there is no validation at that point.
4. `Cart.total` (`shop/cart.py:29-33`) checks `subtotal >= coupon["minimum"]`. That comparison is inclusive and uses the pre-discount subtotal. If it passes, it calls `apply_discount(subtotal, percent)`.
5. `apply_discount` (`shop/pricing.py:18-21`) rejects percents outside 0–100, then computes `amount * (100 - percent) / 100` and quantizes that result. For the example, 25.00 × 90 / 100 = 22.50, which is already exact.

**Why the rounding is done this way**

- **Single rounding at the end.** The multiply comes before the divide, and with `Decimal` the intermediate result is exact at these magnitudes. So the only rounding step is the final quantize, and no cent is lost partway through.
- **`ROUND_HALF_UP` explicitly.** Python's `Decimal` context defaults to round-half-even (banker's rounding). Passing `rounding=ROUND_HALF_UP` overrides that, so a half cent always goes up, as a customer would expect on a receipt. The alternative was the context default, which would make 0.125 round to 0.12.
- **Cents only in one helper.** `_round_cents` is the single place the two-decimal rule lives, and `format_price` reuses it. Rule 9: one home per fact.

**Where it can misbehave** (each checked with a run, see Verified)

- **Rounding applies only on the discounted path.** With no coupon, `total()` returns the raw subtotal. A cart of three items at 0.333 returns `Decimal('0.999')`, while the same cart with a 10% coupon returns `Decimal('0.90')`. Callers who show the no-coupon total unformatted will see sub-cent values.
- **Ties go up in magnitude.** A 0.25 item at 50% off gives 0.125 and rounds to 0.13. Half-up is applied to the final amount, so a customer's discount can differ from a line-by-line rounding of the discount amount.
- **Missing keys raise.** A coupon dict without `minimum` raises `KeyError` only when `total()` runs with a coupon set.
- **Non-Decimal prices fail.** `add("x", 1.10)` followed by `subtotal()` raises `TypeError`. Callers must pass `Decimal` (`parse_price` returns one).
- **Float percent is accepted.** `apply_discount(Decimal("10.00"), 12.5)` returns `8.75`. Only exact binary fractions are safe; a float like 12.1 would go through `Decimal(float)` with its binary expansion.
- **Test gap.** The only rounding test calls `_round_cents` directly (`tests/test_pricing.py:14-15`). Nothing tests `Cart.total()` with a coupon, so the minimum boundary and the no-coupon path are unguarded.

**Why:** Not a defect report, but the no-coupon branch returning an unrounded subtotal is the one inconsistency that could surprise a caller. The code has no rule for when rounding should happen, only that the discounted path rounds.

**Verified:**
- `python3 -m unittest -v` → Ran 4 tests, OK (none cover `Cart.total`)
- Probe of `Cart` with coupon and no coupon → `no coupon, 3×0.333 → Decimal('0.999')`; `10% coupon → Decimal('0.90')`; `min equal 10.00, 15% → Decimal('8.50')`; `below min → Decimal('10.00')`
- Probe of `apply_discount(Decimal("0.25"), 50)` → `Decimal('0.13')`

**Unchecked:**
- I did not read `README.md` or `CONTRIBUTING.md`, so any documented rounding rule there is not covered.
- Large amounts near `Decimal`'s 28-digit context precision were not probed.
- I did not check for other callers of `Cart` or `apply_discount` outside this repo.

**Suggestions:**
1. Add a `Cart.total()` test for the coupon minimum boundary (equal, just below) and the no-coupon path. Without it, a change to the `>=` check or the rounding would pass the suite. Check it red by changing `>=` to `>`.
2. Decide whether the no-coupon total should also be quantized to cents, so the cart total is always a two-decimal amount. Changing it changes a value callers can observe, so it is a decision for you, not a silent fix.
3. Validate coupon dicts when assigned (a setter or a small constructor), so a missing `minimum` fails at assignment rather than at `total()`.
