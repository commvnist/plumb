# bf-small-explain claude-haiku-5-5

## Reply

A coupon never changes the cart's stored items. `Cart.total()` computes the subtotal, takes the discount from it only when the minimum is met, and rounds to cents once at the end, half-up. Nothing in the repo sets `cart.coupon`, so as the code stands no coupon ever applies.

**Trace (case: one mug at 10.01, a 50% coupon with a 10.00 minimum)**

- **T1** `shop/cart.py:29-33` `Cart.total()` reads the subtotal. If `self.coupon` is set and the subtotal is at least `coupon["minimum"]`, it calls `apply_discount`. Otherwise it returns the subtotal unchanged. The minimum is checked against the pre-discount subtotal.
- **T2** `shop/cart.py:26-27` `subtotal()` sums `unit_price * quantity` over the items, starting from `Decimal(0)`. Nothing is rounded here. For the case: 10.01.
- **T3** `shop/cart.py:11-18` `add()` stores `unit_price` exactly as passed, with no type or precision check.
- **T4** `shop/cart.py:32` → `shop/pricing.py:18-21` `apply_discount(amount, percent)` rejects percent outside 0–100, then computes `amount * (100 - percent) / 100` in exact `Decimal` arithmetic. For the case: 10.01 × 50 / 100 = 5.005.
- **T5** `shop/pricing.py:10-11` `_round_cents()` quantizes to 0.01 with `ROUND_HALF_UP`. For the case: 5.005 → 5.01.
- **T6** `shop/pricing.py:14-15` `format_price()` rounds again, for display only. It is not part of the total path.

**Why it rounds this way**

- Money is computed in `Decimal`, so the discount arithmetic has no binary-float error. Rounding happens only at the boundary, once, on the discounted total.
- `ROUND_HALF_UP` is used because it is the rounding customers expect: a half cent goes up. Python's default `round()` rounds half to even, which would differ on some totals.
- The alternative is rounding each line item and then summing. That can give a different total from rounding once. This code does not do that.
- Cost: rounding happens only when a coupon applies (T1). A cart with no coupon, or below the minimum, returns the raw subtotal, which can carry more than two decimals.

**Verified**

- V1: `python3 -c "from decimal import Decimal; from shop.cart import Cart; c=Cart(); c.add('mug', Decimal('10.01')); c.coupon={'minimum': Decimal('10'), 'percent': 50}; print(c.subtotal(), c.total()); c.coupon['minimum']=Decimal('20'); print(c.total()); c2=Cart(); c2.add('x', 0.1); c2.total()"` (run from the repo root) → `10.01 5.01`, then `10.01`, then `TypeError: unsupported operand type(s) for +: 'decimal.Decimal' and 'float'`.
- V2: `python3 -m unittest discover -s tests -t . 2>&1 | tail -4` → `Ran 4 tests`, `OK`. The exit status shown is from `tail`, not unittest, so it doesn't establish unittest's exit code.
- Read `shop/cart.py:9` → `self.coupon = None` is the only assignment to `coupon` in the repo; `shop/cart.py:31` is the only read.

**Why**

- The per-line rounding choice and the half-up choice are inferred from the code. No commit message, ADR or comment records them. `CONTRIBUTING.md` and `README.md` were not read for this.

**Assumed**

1. **The coupon is set by code outside this repo:** the coupon dict shape (`minimum`, `percent`) is inferred from `shop/cart.py:31-32`. If a caller passes other keys, or a string percent, the failure is a `KeyError` or `TypeError` at that line.

**Unchecked**

- No test covers `Cart.total()` or any coupon path. The four tests cover parsing, `_round_cents` half-up, and rejection of percent over 100.
- Percent as a float is not run. `Decimal(float)` is exact for values like 12.5 but not for values like 0.1.
- Negative amounts and `ROUND_HALF_UP` on them are not run.

**Suggestions**

1. **Cover the coupon path with tests:** a test on `Cart.total()` for a discount applied, a case below the minimum, and a half-cent case would catch a change to the minimum comparison or the rounding. Without them, the total path has no guard.
2. **Decide the no-coupon rounding:** a cart without a coupon returns an unrounded total (`shop/cart.py:33`). If a sub-cent unit price ever reaches it, the total shows more than two decimals. Rounding the subtotal too, or validating prices at `add()`, prevents that.
3. **Reject non-`Decimal` prices in `add()`:** a float price fails only later, inside `subtotal()` at `shop/cart.py:27`, with an unhelpful `TypeError`. Checking the type at `add()` (`shop/cart.py:11`) fails at the point of the bad input.
4. **Document the coupon shape:** the `minimum`/`percent` dict is an implicit contract with no setter. A short note in `Cart` or a small type would stop a caller from guessing it.

## Commits



## Diff



## .git/plumb left


