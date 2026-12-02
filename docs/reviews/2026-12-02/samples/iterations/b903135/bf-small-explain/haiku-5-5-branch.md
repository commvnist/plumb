# bf-small-explain: branch, claude-haiku-5-5

- Plugin: plumb at `b903135` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b903135>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon is applied to the cart's subtotal, and the result is rounded to cents once, at the end, with half-up rounding. The explanation below is based on reading the code and on runs I made from the repository root. Nothing in the repository was changed.

## The trace

Case: `tea` at 3.33 × 3, `mug` at 0.10 × 1, and a coupon of 15% off with a 5.00 minimum.

- **T1** `shop/cart.py:11-18` `Cart.add`: stores each line as a `Decimal` unit price and a quantity. Adding the same name again increments the quantity.
- **T2** `shop/cart.py:26-27` `subtotal`: sums `unit_price × quantity` exactly, starting from `Decimal(0)`. For the case: 3.33 × 3 + 0.10 = **10.09**. No rounding happens here.
- **T3** `shop/cart.py:29-31` `total`: reads the subtotal, then applies the coupon only if `subtotal >= coupon["minimum"]`. The minimum is checked against the pre-discount subtotal. 10.09 ≥ 5, so the coupon applies.
- **T4** `shop/cart.py:32` → `shop/pricing.py:18-21` `apply_discount(10.09, 15)`:
  - Checks `0 <= percent <= 100`, otherwise raises `ValueError`.
  - Computes `amount × (100 − percent) / 100` in `Decimal`: 10.09 × 85 / 100 = **8.5765** exactly.
- **T5** `shop/pricing.py:10-11` `_round_cents`: `quantize(Decimal("0.01"), ROUND_HALF_UP)` gives **8.58**.
- **T6** `shop/cart.py:33`: if the coupon doesn't apply, the unrounded subtotal is returned unchanged.

Runs (from the repo root):

- `python3 -m unittest` → `Ran 4 tests … OK`
- Trace script above → `subtotal 10.09`, `total 8.58`, `total below min 10.09` (coupon with 50 minimum, not applied)

## Why the rounding looks the way it does

- **Money is `Decimal`, not float.** `CONTRIBUTING.md:7` says so. A float check run here shows `Decimal(0.1)` is `0.1000000000000000055…`, so float would make the discount arithmetic drift.
- **Rounding happens once, after the discount.** Rounding each line first would make the total depend on how the cart is split into lines. Rounding only the final result keeps the coupon math exact until the end.
- **`ROUND_HALF_UP`** is the rule people expect for money: 0.05 rounds to 0.10 and 2.345 rounds to 2.35. `tests/test_pricing.py:14-15` pins the 2.345 case.
- **The `quantize` call sets the scale.** Passing `Decimal("0.01")` produces exactly two decimal places.

Alternatives I did not measure: `ROUND_HALF_EVEN` (banker's rounding) is common in accounting, but it is not what this code does. The choice is inferred from the code, since there is no record of a decision.

## Where it could misbehave

1. **Rounding is inconsistent when prices carry sub-cent digits.** A run of a 0.335 unit price shows `no coupon total Decimal('0.335')` and `0% coupon total Decimal('0.34')`. The coupon path rounds and the no-coupon path does not, so `total()` can return a value that is not whole cents. `format_price` only rounds for display, so the two outputs can disagree. Smallest fix: round in `total()` on both paths, or round each line price when it is added. This is a judgment call, and I have not changed anything.
2. **Minimum is checked before rounding, and against the pre-discount amount.** A subtotal of exactly the minimum qualifies. Expected behavior, but it is not tested.
3. **The coupon is a plain dict.** Missing `minimum` or `percent` keys raise `KeyError` at checkout, not a clear error at creation. The code does not validate the coupon.
4. **Only one test covers the discount path, and it is a rejection test.** No test checks a successful discount end to end or the minimum threshold, so the 8.58 result above is not pinned by the suite.

## One check to run

```
python3 -c "from decimal import Decimal as D; from shop.cart import Cart; c=Cart(); c.add('tea', D('3.33'), 3); c.add('mug', D('0.10'), 1); c.coupon={'minimum': D('5'), 'percent': 15}; print(c.total())"
```

It should print `8.58`. I ran it, and it did.

**Done:** Explanation only; no files changed. Read first: `shop/cart.py:29`.

**Waiting on:** Whether you want the sub-cent inconsistency (finding 1) fixed. I can make that change and its test in a separate diff if you say so.

**Why:** You asked how a coupon changes a cart total and why the result is rounded that way. The answer is above.

**Decided:** None. This explanation made no choices.

**Assumed:** Prices in real use have at most two decimal places. If they can carry more, finding 1 is a live bug, not a theoretical one.

**Verified:**
- V1: `python3 -m unittest` → `Ran 4 tests in 0.000s`, `OK`
- V2: trace script above → `subtotal 10.09`, `total 8.58`, `total below min 10.09`
- V3: `Cart` with a 0.335 unit price → `no coupon total Decimal('0.335')`, `0% coupon total Decimal('0.34')`

**Unchecked:** Behavior for huge amounts (`quantize` can raise `InvalidOperation` past the default 28-digit precision). I did not run it. Also not run: any caller outside this repository.

**Suggestions:**
1. `shop/cart.py:29-33` [impact: anyone reading `total()`; likelihood: any price with sub-cent digits; severity: wrong-looking totals] — round in `total()` on both paths so the result is always whole cents.
2. `tests/test_pricing.py` — add a test that a coupon applies at or above the minimum and not below it, and one that pins the 8.58 case, so a change to the rounding breaks a test.

Note: my runs created `shop/__pycache__/` and `tests/__pycache__/`, which now show as untracked. I can remove them if you want the tree clean.
