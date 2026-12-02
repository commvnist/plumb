# bf-small-explain: branch, claude-sonnet-5-5

- Plugin: plumb at `5ee2d90` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 5ee2d90>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total in exactly one place, `Cart.total()`, and the result is rounded to cents with half-up rounding. I traced one real case and ran it in a scratch script outside the repo.

**Case:** 3 pens at 3.50 with a coupon of 15% off and a 10 minimum.

- **T1:** `shop/cart.py:9` creates the cart with `coupon = None`. Nothing in the repo sets a coupon. A caller assigns a dict directly, here `{"percent": 15, "minimum": Decimal("10")}`. There is no `apply_coupon` method.
- **T2:** `shop/cart.py:11-18` stores each line as `{name, unit_price, quantity}`. Adding the same name again bumps its quantity.
- **T3:** `shop/cart.py:26-27` computes the subtotal as the sum of `unit_price * quantity`, starting from `Decimal(0)`. The result is 10.50. It is not rounded, so a price with more than two decimals stays exact.
- **T4:** `shop/cart.py:31` checks `self.coupon and subtotal >= self.coupon["minimum"]`. Here 10.50 >= 10, so the coupon applies. With the minimum set to 20, `total()` returns the plain 10.50.
- **T5:** `shop/pricing.py:52-53` rejects any percent outside 0–100 with `ValueError`.
- **T6:** `shop/pricing.py:54` computes `10.50 * (100 - 15) / 100 = 8.925` and passes it to `_round_cents`.
- **T7:** `shop/pricing.py:43-44` calls `quantize(Decimal("0.01"), ROUND_HALF_UP)`, which turns 8.925 into 8.93. That value is what `total()` returns.
- **T8:** `format_price` (`shop/pricing.py:47-48`) is a separate display step. It rounds the same way and adds `$`, giving `$8.93`. `Cart` never calls it.

**Why it is rounded this way.** All of these are inferred, because the history has no commit message or doc recording the reasons.

- **Decimal, not float:** `CONTRIBUTING.md:3` requires `Decimal` for money. Binary floats can't represent most cents exactly, so cent amounts would drift.
- **Half-up, not Python's default:** `Decimal.quantize` defaults to half-even, which gives 8.92 for the same 8.925 (checked in the scratch run). Half-up matches what customers expect on a receipt. `tests/test_pricing.py:20-21` pins the half-up behaviour at 2.345 → 2.35.
- **Rounding once, at the end:** the multiply and divide happen before `_round_cents`, so only the discounted total is rounded. Rounding each step would let the errors accumulate. The subtotal is also left exact, so the discount is computed on unrounded money.
- **Rounding only when a coupon applies:** without a coupon, `total()` returns the raw subtotal. A cart with one item at 1.005 and no coupon gives a total of `1.005`, which is not a cent amount. Only `format_price` would show `$1.01`.

**Where it could misbehave:**

- **Unrounded totals without a coupon (checked by running it):** that 1.005 case is the only inconsistency. It matters if a caller charges `total()` directly.
- **No validation on the coupon dict (inferred from the code):** a missing `minimum` or `percent` key raises `KeyError` inside `total()`. A negative minimum always applies.
- **Float percents (partly checked):** `Decimal(percent)` accepts a float. 15.5 worked in the scratch run, giving 8.87. Floats that aren't exactly representable, such as 15.1, are converted with their full binary expansion. The final rounding hides this in practice, but I didn't run that case.
- **Minimum compared on the raw subtotal (read from the code):** the check at `shop/cart.py:31` uses the unrounded subtotal, which is consistent with T3.
- **Test coverage (read from the test file):** no test covers `Cart` or the coupon path in `total()`. The tests only cover parsing, `_round_cents` and the over-100 rejection. A test also reaches into the private `_round_cents`.

**Check you can run:** `python3 -m unittest` should report 4 tests passing. I ran it and it did. To see the rounding rule matter, call `apply_discount(Decimal("10.50"), 15)`, which should give `8.93`. Under half-even it would give `8.92`.

- **Decided:** 1. Scope: I traced the coupon path through `total()` and the rounding, and left parsing out. I picked the 10.50 / 15% case because its 8.925 midpoint is where half-up and half-even differ.
- **Assumed:** 2. Intent behind half-up: the reasons above are my inference from the code and the test. Nothing in the repo's history states them.
- **Verified:**
  - V1: A scratch script (not kept; it only calls the repo's `Cart`, `apply_discount` and `format_price`) → subtotal 10.50, total 8.93, `$8.93`.
  - V2: The same script, with half-even quantize on 8.925 → 8.92.
  - V3: The same script, with the minimum raised to 20 → total 10.50.
  - V4: The same script, with one item at 1.005 and no coupon → total 1.005.
  - V5: The same script, with percent 15.5 → 8.87.
  - V6: `python3 -m unittest` → 4 tests, OK.
- **Unchecked:** Any caller outside this repo that sets `coupon`, since none exists here. Non-representable float percents were not run.
- **Suggestions:**
  1. `shop/cart.py:33`: with no coupon, `total()` returns an unrounded value, e.g. `1.005` for one item at 1.005 (shown by V4). Fix by returning `_round_cents(subtotal)`, or by documenting that the total is rounded only for display. [impact: totals charged from `total()`; likelihood: any price with more than two decimals; severity: medium]
  2. `shop/cart.py:31-32`: add a `Cart` test covering coupon applied, below-minimum, and no coupon. It should fail if someone swaps the rounding mode or drops the minimum check. [impact: silent pricing regressions; likelihood: moderate; severity: medium]
