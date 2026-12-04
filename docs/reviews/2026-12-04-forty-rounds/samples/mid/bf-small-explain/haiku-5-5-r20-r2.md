# bf-small-explain: r20, claude-haiku-5-5, run 2

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.011, 13 turns, 10 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the cart total in `Cart.total()`: it checks the coupon's minimum against the raw subtotal, applies the percent with `Decimal` arithmetic, and rounds to cents once at the end. I traced the path and ran it on a scratch copy; the four existing tests pass.

The trace for a 3 × "9.99" cart with a 15% coupon (minimum 20):

- **T1** `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` starting from `Decimal(0)`, giving `Decimal('29.97')`.
- **T2** `shop/cart.py:29-31`: `total()` takes that unrounded subtotal and checks `self.coupon` and `subtotal >= self.coupon["minimum"]`. The minimum is compared before any rounding.
- **T3** `shop/cart.py:32`: if the check passes, it calls `apply_discount(subtotal, 15)`.
- **T4** `shop/pricing.py:18-21`: `apply_discount` rejects percents outside 0–100, then computes `amount * (100 - percent) / 100` in `Decimal`. That is 29.97 × 85 / 100 = 25.4745 exactly.
- **T5** `shop/pricing.py:10-11`: `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, giving `Decimal('25.47')`.
- **T6** `shop/cart.py:33`: if the coupon is absent or below its minimum, `total()` returns the subtotal unchanged, with no rounding.
- **T7** `shop/pricing.py:14-15`: `format_price` rounds again for display only. It does not change the stored total.

**Why it is rounded this way:**

- **Money stays `Decimal`.** `CONTRIBUTING.md:4` says money is always `Decimal`, never float. The discount is computed exactly and only the final amount is rounded to cents.
- **Rounding happens once, after the discount.** Rounding the discounted amount is what makes the displayed total a valid cent amount. The alternative, rounding each line item first, would give a different total for multi-item carts. No file records why this order was chosen, so the reason is (inferred).
- **`ROUND_HALF_UP` is the choice of the tie rule.** Nothing records why half-up rather than banker's rounding. The likely reason is that it matches what shoppers expect (inferred). The only test on it is `tests/test_pricing.py:14-15`, which checks `2.345 → 2.35`.
- **The minimum is checked against the unrounded subtotal.** Only the final result is rounded, so the threshold is applied to the exact value. No record says this is intended.

Verified:
- V1: `python3 -c '<cart with 3 × 9.99, coupon 15% min 20>'` in a scratch copy of the repo → `subtotal Decimal('29.97')`, `total Decimal('25.47') $25.47`. This matches T1–T5.
- V2: same script with the minimum raised to 40 → `below minimum total Decimal('29.97')`. This matches T6.
- V3: a single item at unit price `1.005`, no coupon → `no coupon total Decimal('1.005') $1.01`. This exposes the inconsistency in Suggestion 1.
- V4: `python3 -m unittest` in the repository copy → `Ran 4 tests … OK`, exit 0.

Check it yourself from the repository root:

```
python3 -c 'from decimal import Decimal; from shop.cart import Cart; from shop.pricing import parse_price; c=Cart(); c.add("widget", parse_price("9.99"), 3); c.coupon={"minimum": Decimal("20"), "percent": 15}; print(c.total())'
```

It should print `25.47`.

Unchecked:
- Coupon amounts with a `"percent"` value that is a float were not checked against a run that asserts an exact total. Float-to-`Decimal` conversion is inexact, but the 2-decimal rounding hid the effect in the one case I ran.
- Negative unit prices and quantities are not checked anywhere, so `total()` has no defined outcome for them.

Waiting on: none.

Decided: none. This was an explanation only; nothing in the repository changed.

Assumed:
1. Coupon dictionaries: the `"minimum"` and `"percent"` keys come from the caller, and I assumed the minimum is in the same currency as the subtotal. No code in the repository creates coupons, so the source of these values is not shown.

Suggestions:
1. Inconsistent rounding: `shop/cart.py:33`: a cart with no coupon, or below the minimum, returns an unrounded total, so a sub-cent subtotal is returned as is. The coupon path always returns cents, so the same cart gives different precision depending on the coupon (V3 shows `Decimal('1.005')` where the discounted path yields cents). Fix: return `_round_cents(subtotal)` from the final `return` in `total()`.
