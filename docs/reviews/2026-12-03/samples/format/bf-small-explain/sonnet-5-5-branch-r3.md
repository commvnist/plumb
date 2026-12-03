# bf-small-explain: branch, claude-sonnet-5-5, run 3

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.127, 9 turns, 6 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total in one place, `Cart.total` (`shop/cart.py:29`). It multiplies the subtotal by `(100 − percent)/100` and rounds to cents, half-up. Only the discounted path is rounded. A cart with no coupon returns its raw subtotal. I changed nothing; the four existing tests pass.

I ran one case in a scratch interpreter: 3 × `3.33` plus 1 × `0.10`, with a 15% coupon that has a `5` minimum.

1. T1, `shop/cart.py:27`: `subtotal()` sums `unit_price * quantity` as `Decimal`, starting from `Decimal(0)`. Here that gives `9.99 + 0.10 = 10.09`, exact and unrounded.
2. T2, `shop/cart.py:31`: `total()` applies the coupon only if one is set and `subtotal >= coupon["minimum"]`. Here `10.09 >= 5`, so it applies. With a minimum of `50` it falls through to `return subtotal`, and I got `10.09`.
3. T3, `shop/pricing.py:52`: `apply_discount` rejects a percent outside 0–100 with `ValueError`. 15 passes.
4. T4, `shop/pricing.py:54`: it computes `10.09 × (100 − 15) / 100 = 8.5765`, then `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP` (`shop/pricing.py:11`). The result is `8.58`, and the run printed `8.58`.
5. T5, `shop/pricing.py:15`: `format_price` rounds again for display, which changes nothing here because the value already has two decimals. It prints `$8.58`.

The rounding comes from three choices. None is recorded in the history: the two commits have no body, and `CONTRIBUTING.md` says only "Money is always `Decimal`, never float". So the reasons below are my inference.

- **`Decimal` instead of float (documented rule):** `CONTRIBUTING.md:4` requires it. A float would give `8.576499…`-style drift and rounding errors at the half-cent boundary.
- **Round once, after the multiply and divide (inferred):** the code computes `amount * (100 - percent) / 100` and quantizes at the end. Rounding the discount amount first and then subtracting it could differ by a cent. Rounding only the final figure keeps the error to at most half a cent.
- **`ROUND_HALF_UP` (inferred):** it is the convention customers expect, where `2.345` becomes `2.35`. The default `ROUND_HALF_EVEN` would give `2.34`. `tests/test_pricing.py:14` pins this behavior.
- **Subtotal left unrounded (inferred):** line items are summed exactly and rounded only when a discount is applied or a price is formatted. This keeps intermediate values lossless.

- **Check to run:** the command below should print `$2.35 2.345`. The same cart then gives `2.35` with a 0% coupon, because that path rounds.

```
python3 -B -c "from decimal import Decimal as D; from shop.cart import Cart; from shop.pricing import format_price; c=Cart(); c.add('a',D('2.345')); print(format_price(c.total()), c.total())"
```

- **Verified:**
  - V1: `python3 -m unittest` → Ran 4 tests, OK.
  - V2: the scratch script above, run through `python3 -B -` against the tree as it stands → 3×`3.33` plus `0.10` with a 15% coupon gives subtotal `10.09`, total `8.58`, formatted `$8.58`. The same cart with a `50` minimum gives `10.09`. `2.345` with no coupon gives `2.345` and formatted `$2.35`. The same cart with a 0% coupon gives `2.35`. A `Decimal("12.5")` coupon and a float `12.5` coupon both give `2.05`.
- **Decided:**
  1. Scope: I explained only the coupon-to-total path. `Cart.add`, `remove` and `parse_price` are out of scope.
  2. Case: I traced one case with a minimum met, and varied it for the minimum-not-met and 0% paths.
- **Assumed:**
  1. Rationale: the reasons for `Decimal`, round-once and half-up are inferred from the code and the contributing note. No record states them, and if the author intended something else, those reasons change.
  2. Coupon shape: I assumed `cart.coupon` is a dict with `percent` and `minimum`. Nothing in the repo creates one, so the shape is only what `total()` reads.
- **Unchecked:** how a caller sets `cart.coupon`, since nothing in the repo does. Behaviour for negative or non-`Decimal` subtotals was not run.
- **Suggestions:**
  1. Inconsistent rounding: `shop/cart.py:33` returns the unrounded subtotal when no coupon applies, but `apply_discount` rounds. A cart of `2.345` totals `2.345` with no coupon and `2.35` with a 0% coupon (V2). Callers who read `total()` directly see different precision depending on the coupon. — round the returned total in `total()`, or document that callers must use `format_price`.
  2. Float percent: `shop/pricing.py:54`: `Decimal(percent)` accepts a float exactly, so a float such as `0.1` would carry binary-representation digits. The 12.5 case is exact only because 12.5 is a power-of-two fraction (V2). This is a risk the `Decimal`-only rule in `CONTRIBUTING.md:4` doesn't cover, since percent is not a price. — require `Decimal` or `int` for percent, or convert through `str`.
  3. Unpinned rounding order: no test covers `apply_discount` end to end or `Cart.total` with a coupon. Only `_round_cents` and the over-100 rejection are tested, so a change to rounding order or to the `>=` minimum comparison would pass the suite. — add a test for the `8.58` case and one at exactly the minimum.
