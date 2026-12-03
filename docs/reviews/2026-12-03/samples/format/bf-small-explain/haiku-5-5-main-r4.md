# bf-small-explain: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The path is `Cart.total()` → `apply_discount()` → `_round_cents()`, and the result is rounded exactly once, at the end, to the cent with half-up rounding. Nothing was changed.

**Trace (one case: a $10.01 item, a 15% coupon with a $10 minimum)**

- **T1. `shop/cart.py:26-27`** `subtotal()` sums `unit_price * quantity` over `items` as `Decimal`, starting from `Decimal(0)`. The result is exact and unrounded: 10.01.
- **T2. `shop/cart.py:30`** `total()` takes that subtotal.
- **T3. `shop/cart.py:31`** The coupon applies only if `self.coupon` is set and `subtotal >= coupon["minimum"]`. The comparison uses the unrounded subtotal. Here 10.01 ≥ 10, so the coupon applies.
- **T4. `shop/cart.py:32`** `apply_discount(subtotal, coupon["percent"])` is called with 10.01 and 15.
- **T5. `shop/pricing.py:18-19`** `apply_discount` rejects percents outside 0–100 and raises `ValueError`.
- **T6. `shop/pricing.py:21`** It computes `amount * (100 - percent) / 100` = 10.01 × 85 / 100 = 8.5085 exactly, then passes that to `_round_cents`. The discount is not rounded before the final step.
- **T7. `shop/pricing.py:10-11`** `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`: 8.5085 → 8.51.
- **T8. `shop/cart.py:33`** If the minimum isn't met, `total()` returns the raw subtotal, with no rounding at all.

**Why the rounding looks the way it does**

- Rounding happens only once, after the discount is computed, so the customer sees one correctly rounded result rather than a result compounded from intermediate roundings.
- `Decimal` keeps the arithmetic exact, so a half-cent value like 8.5085 is compared against the rounding boundary without binary floating-point error. That is the stated purpose of `test_round_cents_rounds_half_up` (`tests/test_pricing.py:14-15`, `2.345` → `2.35`).
- `ROUND_HALF_UP` is the everyday convention for money: a value exactly on a half cent goes up. The repo doesn't record this choice; it is my inference from the code and test.

**Decided** (choices this explanation covers; none made by me)
1. **Round once, at the end of the discount:** the alternative is rounding the subtotal first, which can shift the result by a cent. Not recorded anywhere; judgment from the code.
2. **`ROUND_HALF_UP` instead of banker's rounding (`ROUND_HALF_EVEN`):** banker's rounding would send 8.5085-style ties to even cents. The code gives no reason; judgment.

**Assumed**
- The coupon is a plain dict with `minimum` and `percent` keys. Nothing in the repo sets it except direct assignment (`shop/cart.py:9`); I found no setter or validation.
- The customer-facing rule is "round half up to the cent." I have not checked this against any spec, because the README and CONTRIBUTING.md contain no mention of rounding, coupons or discounts (grep → no matches).

**Verified**
- V1: `python3 -c` (from the repo root, with the case above) → `subtotal 10.01 total 8.51`; raw value `8.508500000000000000000000000`.
- V2: same script, minimum raised to 20 → `below minimum total 10.01` (no rounding, no discount).
- V3: `apply_discount(Decimal("0.10"), 50)` → `0.05`; `apply_discount(Decimal("0.30"), 50)` → `0.15`.
- V4: `Cart()` with `add("x", Decimal("0.333"), 3)`, no coupon → `total()` returns `0.999`, which is not a cent value.
- V5: `python3 -m unittest tests.test_pricing` → `Ran 4 tests … OK`. The run wrote no bytecode files (`PYTHONDONTWRITEBYTECODE=1`).

**Unchecked**
- What happens with non-`Decimal` inputs (for example a float or string percent) was not run; from reading, a string percent would raise `TypeError` at the comparison on `pricing.py:19`.
- No test covers `Cart.total()` at all; the existing tests cover only parsing, `_round_cents` and the over-100 check.
- The `Decimal` context's precision limit (28 digits) on `quantize` was not exercised.

**Suggestions**
1. **Round the no-coupon path too.** `total()` returns unrounded values such as `0.999` when no coupon applies (V4). Without rounding there, `total()` and `format_price()` can disagree about what a customer owes. Fix: round in `total()` on both branches.
2. **Add a `Cart.total()` test for the coupon path** (a `10.01` × 15% case → `8.51`, and a below-minimum case). Without it, a change to the rounding order would pass the suite unnoticed.
3. **Record the rounding rule** (one-cent, half-up, applied once after discounting) in the README or a decision record, so the next change doesn't reintroduce intermediate rounding.
