# bf-small-explain: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total in exactly one place, `Cart.total`. The discount is calculated at full precision, then rounded once to cents, half-up.

## Trace

I used a cart with 2 × 19.99 and 1 × 5.00, and the coupon `{"percent": 15, "minimum": 40}`. I ran it in a scratch invocation that wrote nothing.

- **T1.** `shop/cart.py:9` sets `self.coupon = None`. The cart has no method for attaching a coupon. The caller assigns a dict with `percent` and `minimum` keys directly.
- **T2.** `shop/cart.py:11-18` stores each line as `unit_price` and `quantity`. Adding the same name again increases its quantity and ignores the new `unit_price`.
- **T3.** `shop/cart.py:26-27` computes the subtotal as `Decimal` sums. Here that is 39.98 + 5.00 = 44.98, and nothing is rounded yet.
- **T4.** `shop/cart.py:31` is the gate. The coupon applies only if one is set and `subtotal >= minimum`. Here 44.98 ≥ 40, so it applies. Otherwise `shop/cart.py:33` returns the raw subtotal.
- **T5.** `shop/cart.py:32` calls `apply_discount(44.98, 15)`.
- **T6.** `shop/pricing.py:19-20` rejects a percent outside 0–100 with `ValueError`.
- **T7.** `shop/pricing.py:21` computes `44.98 × (100 − 15) / 100`. That is 3823.30 / 100 = 38.233, which is then rounded to 38.23.
- **T8.** `shop/pricing.py:10-11` does the rounding, `quantize(Decimal("0.01"), ROUND_HALF_UP)`.

## Where the rounding applies

- **Rounding happens once.** It runs on the discounted amount after the whole multiplication and division. Line items and the subtotal stay exact.
- **Rounding mode.** `ROUND_HALF_UP` makes an exact half-cent go up. For example, 2.50 at 15% is 2.125, which becomes 2.13. Python's default for `quantize` is half-even, which would give 2.12.
- **No coupon, or minimum not met.** The total is the subtotal with no rounding, because `shop/cart.py:33` skips `_round_cents`. With 2-decimal prices this changes nothing visible. A price like `Decimal("2.345")` would come back unrounded.
- **Display.** `format_price` (`shop/pricing.py:14-15`) rounds again when printing. The second rounding changes nothing on a discounted total, which is already at cents.

## Why it is built this way

- **`Decimal`, not float.** `CONTRIBUTING.md:4` requires it. This is documented, and the reason for it is the standard one for money.
- **Half-up, not half-even.** `test_round_cents_rounds_half_up` (`tests/test_pricing.py:14-15`) pins the behaviour. The commit history (`87cc0bb`, the only commit touching `pricing.py`) records no reason for choosing it. My inference is that half-up matches what shoppers expect from hand arithmetic. The alternative, banker's rounding, avoids a systematic upward bias across many orders.
- **Round once, at the end.** Rounding each line, or the discount amount, would let cents drift from the true figure. I infer that this is the reason, but nothing in the repository states it.

## Where it could misbehave

1. `shop/cart.py:31`: a coupon dict missing `percent` or `minimum` raises `KeyError` at total time, not when it is assigned (read, not run).
2. `shop/cart.py:33`: a subtotal that is not a whole number of cents is returned unrounded when no coupon applies, so `total()` can disagree with `format_price` by a fraction of a cent. I did not run this case.
3. `shop/cart.py:15-16`: re-adding an item at a different `unit_price` silently keeps the old price (read).
4. `tests/test_pricing.py`: no test covers `Cart.total`, the minimum threshold, or the exact-minimum boundary (`>=`). The coupon path is untested.

- **Verified:**
  - V1: `python3 -m unittest` → `Ran 4 tests`, `OK`.
  - V2: a scratch run of the cart with the coupon → subtotal 44.98, total 38.23. A 2.50 cart at 15% → 2.13, against an unrounded 2.125. A 30.00 cart, below the 40 minimum → 30.00. A cart with no coupon → 2.50, a `Decimal`.
  - A check you can run: change `ROUND_HALF_UP` to `ROUND_HALF_EVEN` in `shop/pricing.py`. `test_round_cents_rounds_half_up` should then fail, because 2.345 would round to 2.34.
- **Assumed:**
  1. The rounding rationale: no commit message or doc records why, so the reasons above are my inference.
  2. Coupons are assigned as plain dicts. That is the only form the code reads, and no caller in the repository sets one.
- **Unchecked:** The `KeyError` in finding 1 and the fraction-of-a-cent mismatch in finding 2 are inferred from reading, not run.
