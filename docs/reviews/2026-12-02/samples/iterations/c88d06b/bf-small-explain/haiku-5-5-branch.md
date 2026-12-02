# bf-small-explain: head, claude-haiku-5-5

- Plugin: plumb at `c88d06b` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at c88d06b>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The total is computed in one place, `Cart.total()`, and the discount is rounded to the cent once, at the end, with half-up rounding. I ran the case below from the repo root; the test suite also passes.

**Trace of a 15% coupon on a $10.05 cart with a $10 minimum**

- **T1** `shop/cart.py:14-18`: `add("tea", 3.35, 3)` stores one line `{unit_price: 3.35, quantity: 3}`. Lines are kept as `Decimal`s, not rounded.
- **T2** `shop/cart.py:26-27`: `subtotal()` sums `unit_price × quantity` starting from `Decimal(0)`, giving `10.05` exactly.
- **T3** `shop/cart.py:29-31`: `total()` applies the coupon only if one is set and the subtotal is at least `coupon["minimum"]`. The minimum is checked against the pre-discount subtotal. Here `10.05 >= 10`, so the coupon applies.
- **T4** `shop/cart.py:32` → `shop/pricing.py:18-21`: `apply_discount(10.05, 15)` first checks `0 <= percent <= 100`, then computes `amount × (100 − percent) / 100` = `10.05 × 85 / 100` = `8.5425` exactly, and rounds it with `_round_cents` (quantize to `0.01`, `ROUND_HALF_UP`) to `8.54`.
- **T5** `shop/cart.py:33`: if the coupon does not apply, `total()` returns the subtotal unrounded. Nothing rounds it until display.
- **T6** `shop/pricing.py:14-15`: `format_price` rounds again with the same function, so the display value equals the stored total.

**Runs**

- `cd <repo root> && python3 -c '...'` (cart built as in T1, coupon set per case) → `subtotal 10.05`, `total 15% 8.54`, `total 50% 5.03`, `below minimum 10.05`, `raw 8.5425 … apply_discount 8.54`, `apply_discount(10, 5) 9.50`.
- `python3 -m unittest` → `Ran 4 tests … OK`.

**Why the rounding is the way it is**

- `Decimal`, not `float`: `CONTRIBUTING.md` says "Money is always `Decimal`, never float." Binary floats cannot represent most cent values exactly, so a tie like `5.025` (50% of `10.05`) could round the wrong way. The `Decimal` path gives `5.03`.
- One rounding, at the end: the discount is the only step that produces fractions of a cent. Rounding per line would change totals when several lines are discounted. No commit or review records this choice; the rule that the total is rounded once is read from `cart.py:29-33` and the run above.
- `ROUND_HALF_UP`: the usual retail convention, so `.5` rounds up. The alternative, `ROUND_HALF_EVEN` (banker's rounding), would give `5.02` for the 50% case. The code does not say why this was picked; treat the convention as my inference.

**Assumed**

- The coupon dict is `{"minimum": Decimal, "percent": int}`. `Cart` does not check its shape, so a missing key raises `KeyError` only when `total()` runs.
- Amounts are non-negative. `apply_discount` does not check the amount; a negative price would round away from zero.

**Unchecked**

- `Cart.total()` has no test. `tests/test_pricing.py` covers `parse_price`, `_round_cents` (`2.345 → 2.35`) and the `percent > 100` rejection. The minimum-threshold branch and the `0` and `100` percent boundaries are not run by the suite.
- Only `Decimal` inputs were run. A `float` unit price would make `subtotal()` raise `TypeError` at the `Decimal` sum; I did not run that.

**Suggestions**

1. **Test `Cart.total()` directly:** cover the below-minimum case, the exact-minimum case, and the 50% tie (`10.05` → `5.03`). Without them, a change to the `>=` comparison or to the rounding mode would pass the suite. Reason: `tests/test_pricing.py` exercises only the helpers.
2. **Validate the coupon in `Cart`:** reject a coupon missing `minimum` or `percent` when it is set, rather than failing with `KeyError` at checkout. Reason: the error appears only at `total()`, after the coupon was accepted.

**Check to run:** `python3 -c 'from decimal import Decimal; from shop import pricing; print(pricing.apply_discount(Decimal("10.05"), 50))'` should print `5.03`. A float-based version would print `5.02` or `5.03` depending on binary error; `Decimal` gives `5.03` every time.
