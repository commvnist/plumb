# bf-small-explain: head, claude-sonnet-5-5

- Plugin: plumb at `c88d06b` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at c88d06b>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only inside `Cart.total()`. It takes a percentage off the subtotal and rounds the result once, to cents, half-up. The case I traced is one item at 10.10 with a 15% coupon that needs a 5 minimum, and it gives 8.59.

**Trace**

- T1. `shop/cart.py:9` → a cart starts with `coupon = None`. Nothing in the repo sets it, so the caller assigns a dict with `percent` and `minimum` keys. In my run that was `{"percent": 15, "minimum": Decimal("5")}`.
- T2. `shop/cart.py:18` → `add("a", Decimal("10.10"))` stores the item as `{name, unit_price, quantity: 1}`.
- T3. `shop/cart.py:27` → `subtotal()` sums `unit_price * quantity` and starts from `Decimal(0)`, so an empty cart gives a Decimal and not the int `0`. The result is `10.10`, unrounded.
- T4. `shop/cart.py:31` → the coupon applies only if one is set and `subtotal >= minimum`. Here 10.10 ≥ 5, so it applies. If the minimum is 20, `total()` returns the plain subtotal, 10.10 (I ran that too).
- T5. `shop/pricing.py:19-20` → `apply_discount` rejects a percent outside 0–100 with `ValueError`.
- T6. `shop/pricing.py:21` → it computes `10.10 * (100 - 15) / 100`, which is exactly `8.585`, and then calls `_round_cents`.
- T7. `shop/pricing.py:11` → `quantize(Decimal("0.01"), ROUND_HALF_UP)` turns `8.585` into `8.59`.

**Why it is rounded this way**

- **Rounding mode.** Decimal's default is round-half-even, which would give 8.58 here (I ran it). `ROUND_HALF_UP` is set explicitly, and `tests/test_pricing.py:14-15` pins it with 2.345 → 2.35. This is the usual "0.5 rounds up" a shopper expects. No commit message or doc says why it was chosen, so that reason is my inference.
- **Rounding once, at the end.** The multiply and divide stay in exact `Decimal`, and only the final value is rounded. Rounding the discount amount and the remainder separately could be off by a cent.
- **Decimal, not float.** `CONTRIBUTING.md:4` says "Money is always `Decimal`, never float." Float would turn 8.585 into 8.5849999…, and half-up would then round it the wrong way.
- **Subtotal left unrounded.** `subtotal()` is not rounded and neither is the no-coupon total. This is fine while unit prices have at most two decimals. A price like `parse_price("1.005")` would give an unrounded total.

**Verified**
- V1. A scratch script with `PYTHONPATH=.` and `python3 -I` → subtotal `10.10`, total `8.59`. Half-even on the same value gave `8.58`. A minimum of 20 returned `10.10`. I removed the `__pycache__` folders the runs created, and `git status` is clean.
- V2. `python3 -m unittest` → 4 tests, OK.

**Assumed**
1. Coupon shape: the dict keys come only from `cart.py:31-32`. Nothing in the repo creates a coupon, so another caller could use different keys.

**Suggestions**
2. `shop/cart.py:31`: the no-coupon and below-minimum totals are not rounded to cents, so a subtotal from a three-decimal price such as `parse_price("1.005")` gives an unrounded total (traced by reading, not run) — round in `total()`, or reject extra decimals in `parse_price`.
3. `tests/test_pricing.py`: no test goes through `Cart.total()` for the minimum-threshold branch or for the discounted case, so a break at `cart.py:31` (for example `>` instead of `>=`) would pass all four tests (inferred from reading, not run) — add a cart test for both.
4. `shop/pricing.py:21`: a float percent such as 0.1 is converted by `Decimal(percent)` into its long binary expansion, which could shift a half-cent result (inferred, not run) — convert with `Decimal(str(percent))`, or require a Decimal.

To check it yourself, run the T1–T7 case: `Cart().add("a", Decimal("10.10"))` with `coupon = {"percent": 15, "minimum": Decimal("5")}` should give `total() == Decimal("8.59")`.
