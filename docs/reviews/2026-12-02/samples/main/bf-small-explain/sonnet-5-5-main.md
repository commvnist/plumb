# bf-small-explain: main, claude-sonnet-5-5

- Plugin: plumb at `2c9ac78` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2c9ac78>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total in one place, `Cart.total()`. It applies a percentage discount only when the subtotal reaches the coupon's minimum, and the discounted amount is rounded to whole cents using half-up.

## Worked case

I ran a cart with 3 × 9.99 and 1 × 0.05, with the coupon `{"minimum": 20, "percent": 15}`:

1. `Cart.subtotal()` (`shop/cart.py:26-27`) sums `unit_price * quantity` as `Decimal`, starting from `Decimal(0)`. It gives `30.02` and does no rounding.
2. `Cart.total()` (`shop/cart.py:29-33`) checks `self.coupon and subtotal >= self.coupon["minimum"]`. Here `30.02 >= 20`, so it calls `apply_discount(subtotal, 15)`.
3. `apply_discount` (`shop/pricing.py:18-21`) rejects a percent outside 0–100 with `ValueError`. It then computes `amount * (100 - percent) / 100`, which is `30.02 * 85 / 100 = 25.517`.
4. `_round_cents` (`shop/pricing.py:10-11`) quantizes that to `0.01` with `ROUND_HALF_UP`, giving `25.52`. The run printed `30.02 25.52`.

Where the path differs:

- **Minimum not met:** with `minimum` set to 40, `total()` returned the raw subtotal, `30.02`, and skipped the discount.
- **No coupon:** it also returns the raw subtotal.

## Why it is rounded this way

The README and `CONTRIBUTING.md` record only "money is always `Decimal`, never float". No commit message or doc records why half-up was chosen, so the following is my inference, not documented fact.

- **`Decimal`:** it keeps `25.517` exact until the single rounding step. A float would introduce binary error before the rounding.
- **`ROUND_HALF_UP`:** this is the rounding most people expect for money, where 2.345 becomes 2.35. Python's default for `quantize` is half-even, which gives 2.34. The test at `tests/test_pricing.py:14-15` pins the half-up choice. Half-up is a business convention and is slightly biased upward over many transactions. Banker's rounding avoids that bias but would surprise customers.
- **Rounding once, after multiplying:** rounding at the end avoids compounding error. Rounding the discount amount and the remainder separately could differ by a cent.

## Where it could misbehave

1. **The no-coupon and below-minimum paths are not rounded.** I ran a cart with a single 1.005 item and no coupon, and `total()` returned `1.005`. `format_price` rounds for display (`shop/pricing.py:14-15`), but `total()` itself can have more than two decimal places. That is inconsistent: with a coupon the total is rounded to cents, and without one it isn't. If the total is charged or compared, that matters.
2. **A discount can only be applied once, to the whole subtotal.** There is no per-item rounding. A line-by-line receipt could therefore differ from the total by a cent.
3. **Nothing validates the coupon dict.** It is a plain `dict` with `minimum` and `percent` keys. A missing key raises `KeyError` inside `total()`. A `float` minimum compared with a `Decimal` works, but a `float` percent would fail inside `Decimal(percent)` arithmetic in some paths.
4. **The tests don't cover `Cart` or the end-to-end total.** They cover `parse_price`, `_round_cents` and the over-100 rejection only. The minimum threshold, the discount maths and the unrounded fallback are unpinned.

## Check you can run

```
python3 - <<'E'
from decimal import Decimal as D
from shop.cart import Cart
c=Cart(); c.add("x",D("1.005")); print(c.total())
c.coupon={"minimum":D("0"),"percent":0}; print(c.total())
E
```

It should print `1.005` and then `1.01`. That shows the rounding only happens on the coupon path.

- **Verified:**
  - `python3 -m unittest` → 4 tests OK.
  - The worked-case script → `30.02 25.52`, `30.02` (minimum not met), `26.27` (12.5% on 30.02), `0.10` (5% on 0.10), `1.005` (no coupon).
- **Unchecked:** I didn't run a float `percent`, and I didn't run a coupon dict with a missing key. Both of those claims come from reading the code.
- **Suggestions:**
  1. Decide whether `total()` should always return cent-rounded values. If so, round on the no-coupon path too, which prevents a `1.005` total. Add a `Cart.total()` test covering the coupon, below-minimum and no-coupon paths.
  2. Record the half-up decision in `CONTRIBUTING.md`, so the next reader doesn't have to infer it.
