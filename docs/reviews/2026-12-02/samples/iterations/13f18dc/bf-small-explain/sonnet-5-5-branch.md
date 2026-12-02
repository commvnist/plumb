# bf-small-explain: branch, claude-sonnet-5-5

- Plugin: plumb at `13f18dc` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 13f18dc>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total in one place, `Cart.total` (`shop/cart.py:29-33`). It either returns the subtotal untouched or passes it to `apply_discount`, which is the only step that rounds.

## Trace

My case is a cart with 3 × `19.99` and 1 × `0.05`, plus a coupon `{"percent": 15, "minimum": Decimal("50")}`.

- **T1. `shop/cart.py:11-18` (`add`).** Items are stored as dicts holding `Decimal` unit prices. Adding the same name again increases the quantity instead of adding a second line.
- **T2. `shop/cart.py:26-27` (`subtotal`).** It sums `unit_price * quantity` starting from `Decimal(0)`. For my case that is 59.97 + 0.05 = `60.02`. Nothing is rounded here, so a subtotal keeps whatever precision the prices had.
- **T3. `shop/cart.py:31` (the coupon gate).** The coupon applies only if one is set and `subtotal >= coupon["minimum"]`. Here 60.02 ≥ 50, so it applies. With the minimum at 80, `total()` returned the plain `60.02`. A coupon below its minimum is skipped without any message.
- **T4. `shop/pricing.py:19-20` (`apply_discount`, validation).** A percent outside 0–100 raises `ValueError`.
- **T5. `shop/pricing.py:21` (`apply_discount`, arithmetic).** It computes `amount * (100 - percent) / 100`, which is 60.02 × 85 / 100 = `51.017` exactly. The whole calculation stays in `Decimal` with no float.
- **T6. `shop/pricing.py:10-11` (`_round_cents`).** It calls `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`. That turns `51.017` into `51.02`, and `total()` returns it.

## Why it is rounded this way

- **`Decimal`, not float.** `CONTRIBUTING.md:4` requires it. Binary floats cannot represent most cent values exactly, so their errors would show up at the half-cent boundary.
- **Round once, after multiplying.** The multiply and divide at T5 are exact in `Decimal`, and rounding happens a single time on the final result. Rounding the discount amount and the remainder separately could leave the two off by a cent from each other.
- **`ROUND_HALF_UP`.** This matches how a customer rounds by hand: a half-cent goes up. Python's `Decimal` default is half-even (banker's rounding), which would turn 0.175 into 0.18 but 0.165 into 0.16. I ran 0.35 at 50% off and got `0.18`, as half-up predicts. `tests/test_pricing.py:14-15` pins this with 2.345 → 2.35.
- **Why half-up and not half-even.** The repo has no commit message, comment or doc giving a reason, so this is my inference, not recorded fact.
- **Rounding only on the discount path.** `total()` returns the raw subtotal when no coupon applies. The `_round_cents` call at `shop/pricing.py:15` is inside `format_price`, so display rounds again.

## Where it could misbehave

1. **`shop/cart.py:33`: an un-couponed total is not rounded to cents.** A cart with one item at `10.005` returned `10.005` from `total()`, but a discounted total is always at cents (shown by my run). A caller that charges `total()` directly would charge a different precision depending on whether a coupon applied. Fix: round the no-coupon branch too, or round in `subtotal()`.
2. **`shop/cart.py:31`: the minimum is checked against the unrounded subtotal.** It is rarely a visible problem, but it is only a concern for prices with sub-cent precision. Fix: compare against the rounded subtotal if that precision can occur.
3. **`shop/cart.py:31-32`: a coupon with a missing key fails late.** A coupon dict without `"minimum"` or `"percent"` raises `KeyError` from `total()` rather than when it is assigned (read from the code, not run). Fix: validate in a setter.
4. **`shop/pricing.py:21`: `percent` is converted with `Decimal(percent)`.** A float such as `12.5` converts with its binary error. This is inferred from the code, not run. Fix: require `int` or `Decimal`.

## Check you can run

`python3 -m unittest` → `Ran 4 tests ... OK`, which I ran. To see the rounding yourself, run the scratch case above (3 × 19.99 plus 0.05, 15% off, minimum 50). It should print `60.02 51.02`.

- **Verified:**
  1. `python3 -B -c '<cart with 3×19.99 + 0.05, 15% coupon, min 50; print(subtotal, total)>'` → `60.02 51.02`. Minimum 80 gave `60.02`; 0.35 at 50% gave `0.18`; 10.005 with no coupon gave `10.005`. This ran on commit b822971 (clean tree), using the script written inline in the command.
  2. `python3 -B -m unittest` → `Ran 4 tests ... OK`.
- **Decided:** I chose one concrete cart as the trace case, and I scoped the answer to `cart.py` and `pricing.py`. `README.md`, `CONTRIBUTING.md` and the tests were read only for the rounding rules.
- **Assumed:**
  1. The reason for half-up is my inference, as noted above. If a different rule was intended, the tests and T6 are what to check.
  2. Coupons are plain dicts set directly on `cart.coupon`. I found no other code that creates them.
- **Unchecked:** `tests/test_pricing.py` beyond its rounding test (only line 14-15 was read), and any callers outside this repository.
