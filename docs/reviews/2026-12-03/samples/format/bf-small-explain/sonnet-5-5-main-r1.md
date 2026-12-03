# bf-small-explain: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon is stored on the cart as a dict, and `total()` applies it only if the subtotal reaches the coupon's minimum. The discounted amount is rounded to cents with half-up rounding. Nothing else in the cart is rounded, and no code in the repo sets `cart.coupon`.

**Case traced:** 2 × 19.99 plus 1 × 5.00, with the coupon `{"percent": 15, "minimum": Decimal("40")}`.

- **T1. `shop/cart.py:9`:** `coupon` starts as `None`. The coupon is a plain dict that a caller assigns directly. The repo has no setter and no validation of its keys.
- **T2. `shop/cart.py:18`, `add`:** It appends line items and merges repeat names by adding quantities. The first price seen for a name wins.
- **T3. `shop/cart.py:26-27`, `subtotal`:** It sums `unit_price * quantity` starting from `Decimal(0)`. It does not round. The case gives 39.98 + 5.00 = 44.98 (V1).
- **T4. `shop/cart.py:31`, `total`:** The discount applies only if a coupon is set and `subtotal >= minimum`. Here 44.98 ≥ 40, so it does.
- **T5. `shop/pricing.py:19-20`, `apply_discount`:** It rejects a percent outside 0–100 with `ValueError`.
- **T6. `shop/pricing.py:21`:** It computes `amount * (100 - percent) / 100`, which is 44.98 × 85 / 100 = 38.233.
- **T7. `shop/pricing.py:10-11`, `_round_cents`:** It quantizes to `0.01` with `ROUND_HALF_UP`, giving **38.23** (V1).

If the coupon is missing or the subtotal is below the minimum, `total()` returns the unrounded subtotal (T4). A 39.99 subtotal against a minimum of 40 stays 39.99 (V4).

**Why the code is this way.** The history has one commit that adds the cart and pricing together, with no message body or review thread. The reasons below are therefore my inference.

- **Decimal, not float:** `CONTRIBUTING.md:4` requires `Decimal` for money. Floats can't represent most cents exactly.
- **Multiply first, divide by 100 last, round once:** Decimal's default 28-digit precision keeps the intermediate value exact for realistic prices. Rounding once at the end avoids drift from rounding at several steps.
- **Half-up rounding:** The alternative is Python's default `ROUND_HALF_EVEN`. Half-up matches how shoppers and receipts usually round, where 0.5 cents goes up. The two differ on exact ties. A 10.10 subtotal with 15% off is 8.585, which gives 8.59 half-up but 8.58 half-even (V2). `tests/test_pricing.py:14-15` pins half-up on 2.345 → 2.35.
- **Rounding only at the discount and at display:** `format_price` (`shop/pricing.py:14-15`) rounds again for display. A cart with no discount keeps full precision, so a 1.005 price stays 1.005 in `total()` (V3). It only becomes $1.01 when formatted. Rounding happens in two places, and `total()` is not always cent-precise.

**Where it could misbehave**

1. **Unrounded total without a discount (`shop/cart.py:33`):** A caller who uses `total()` as the amount to charge and doesn't call `format_price` could charge a fractional cent. The run showed 1.005 (V3). The smallest fix is to round in `total()`, or to document that callers must format.
2. **Unvalidated coupon dict (`shop/cart.py:31-32`):** A dict missing `minimum` or `percent` raises `KeyError` at `total()` time. It does not fail when the coupon is set. I read this and did not run it. The smallest fix is a validated setter.
3. **Non-Decimal minimum or percent:** A float `minimum` compared with a Decimal subtotal works. A float `percent` goes through `Decimal(percent)` at `shop/pricing.py:21` and carries its binary error into the result. This is read from the code, not run. The smallest fix is to require an int or Decimal percent.
4. **Tests cover little of the path:** Nothing tests `Cart.total()` or the minimum threshold. `apply_discount` is tested only for the over-100 rejection, so the 38.23 result above has no test.

**Decided**
- **Case choice:** I picked the case myself. It was one that crosses the minimum, plus tie cases that show the half-up choice.

**Assumed**
- **Half-up reasoning:** Receipt-style rounding is my inference for the half-up choice. The repo does not record the reason.

**Verified**
- **V1:** `python3` scratch script over `Cart` (case above) → `44.98 38.23`
- **V2:** same script, 10.10 with 15% → `8.59` half-up against `8.58` with `ROUND_HALF_EVEN`
- **V3:** same script, no coupon, one 1.005 item → total `1.005`
- **V4:** same script, 39.99 against minimum 40 → `39.99`
- **V5:** `python3 -m unittest` → `Ran 4 tests ... OK`. The scratch script was inline, so nothing was left in the repo.

**Unchecked**
- **Coupon-setting code:** The repo never sets `cart.coupon`, so how real coupons arrive is outside it. A search of the repo's three matching files found nothing, and callers in other repositories are not visible.

**Suggestions**
1. **Round in `total()` or document the contract:** see finding 1. It prevents charging fractional cents.
2. **Add tests for `Cart.total()`:** cover the threshold boundary and a tie case such as 10.10 at 15%. They would catch someone changing the rounding mode or the `>=` comparison.

**Check you can run:** run `python3 -m unittest`. It should print 4 tests passing, none of them for `Cart.total()`.
