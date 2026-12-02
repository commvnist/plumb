# bf-small-explain: branch, claude-sonnet-5-5

- Plugin: plumb at `34793b1` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 34793b1>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only inside `Cart.total()`, and the discounted amount is rounded once, half-up to whole cents. I read `shop/cart.py` and `shop/pricing.py` and ran one case in a throwaway `python3 -I` script that wrote nothing.

**Case:** one item at 4.69, coupon `{"minimum": 0, "percent": 50}`.

- **T1** `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` as `Decimal`, starting from `Decimal(0)`. Here it is 4.69, with no rounding.
- **T2** `shop/cart.py:31`: the coupon applies only if one is set and `subtotal >= coupon["minimum"]`. The comparison is inclusive, so a subtotal exactly at the minimum qualifies. If the subtotal is below the minimum, `total()` skips the discount and returns the subtotal (`shop/cart.py:33`). In the run, a minimum of 5 left the total at 4.69.
- **T3** `shop/cart.py:32` calls `apply_discount(4.69, 50)`.
- **T4** `shop/pricing.py:19-20`: a percent outside 0 to 100 raises `ValueError`.
- **T5** `shop/pricing.py:21`: it computes `4.69 * (100 - 50) / 100`, which is exactly 2.345. `Decimal` keeps this exact, so no binary-float error enters.
- **T6** `shop/pricing.py:10-11`: `_round_cents` calls `quantize(Decimal("0.01"), ROUND_HALF_UP)`, so 2.345 becomes 2.35. `total()` returns that.

**Why it is rounded this way**
- **`Decimal`, not float:** `CONTRIBUTING.md:4` requires it. It is also what makes T5 exactly 2.345, so the half-cent tie is real and rounding has a defined answer.
- **Half-up, not Python's default half-even:** I ran both. Half-even gives 2.34 here and half-up gives 2.35. Half-up matches the usual retail convention that a half cent rounds up. The repo records no reason, so this is my inference. The test at `tests/test_pricing.py:14` pins the 2.345 → 2.35 behaviour.
- **One rounding, after multiplying and dividing:** `amount * (100 - percent) / 100` is rounded once at the end. Rounding the discount amount and then subtracting could differ by a cent. This is also my inference.
- **Rounding at the discount, not per line item:** line items stay exact and only the discounted result is rounded. That is simple, but see suggestion 1.

- **Verified:**
  - V1: `python3 -I` script building a `Cart` with a 4.69 item and a 50% coupon → subtotal `4.69`, total `2.35`, half-even alternative `2.34`; with a minimum of 5 → `4.69`.
  - V2: `python3 -m unittest` → 4 tests ran, OK.
  - V3: the check to repeat is the V1 script. You should see 2.35, and 4.69 when the minimum is above the subtotal.
- **Assumed:**
  1. Half-up intent: I assumed half-up is deliberate retail rounding. Git history and docs give no reason, and nothing breaks if it is wrong except which cent ties land on.
- **Suggestions:**
  1. `shop/cart.py:33`: a total with no coupon (or below the minimum) is returned unrounded (V1: three units at 0.005 gave `0.015`), so a total can show a fraction of a cent — round the subtotal through `_round_cents`, or fix prices at entry.
  2. `shop/pricing.py:21`: a float percent such as `33.3` goes through `Decimal(percent)` as its binary expansion, which could shift a tie by a cent. I did not run that case. Callers should pass `Decimal` or `int` percents, or the function should convert via `str`.
  3. `tests/test_pricing.py`: nothing tests `Cart.total()` or the minimum boundary, so the coupon path is untested end to end — add cart tests for a subtotal at, above and below the minimum.
