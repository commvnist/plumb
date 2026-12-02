# bf-small-explain: branch, claude-sonnet-5-5

- Plugin: plumb at `9fe9357` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 9fe9357>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

Mid-walkthrough, I read `shop/cart.py` and `shop/pricing.py` and ran one cart through them in a scratch session. Nothing in the repo changed. Here is the result.

A coupon is a plain dict on the cart, `{"percent", "minimum"}`. `Cart.total()` applies it only when the subtotal reaches the minimum. The discounted amount is then rounded once, to cents, half-up, at the very end. The half-up choice has no recorded reason, so I treat it as inference.

**Trace** (19.99 × 3, coupon 15% with minimum 50)

- T1 `shop/cart.py:9`: `self.coupon = None`. There is no setter, so callers assign a dict directly. In the run: `c.coupon = {"percent": 15, "minimum": Decimal("50")}`.
- T2 `shop/cart.py:11-18`: `add("a", Decimal("19.99"), 3)` stores one line item.
- T3 `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` as Decimals, starting from `Decimal(0)`. The result is 59.97, with no rounding.
- T4 `shop/cart.py:31`: `total()` checks `self.coupon and subtotal >= minimum`. 59.97 ≥ 50, so the coupon applies. If the check failed, `total()` would return the raw subtotal at `cart.py:33`. With 2 units (39.98) it did return 39.98.
- T5 `shop/pricing.py:19-21`: `apply_discount(59.97, 15)` first checks `0 <= percent <= 100`.
- T6 `shop/pricing.py:21`: it computes `59.97 * (100 - 15) / 100 = 50.9745`.
- T7 `shop/pricing.py:10-11`: `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, giving **50.97**.

**Why it is rounded this way**
- **Once, at the end.** Only the discounted result is rounded, so there is a single rounding step and no accumulated per-item error. The alternative is rounding each line's discount, which can drift by a cent or more. Inference: nothing in the history or docs records this.
- **Half-up instead of Decimal's default half-even.** Half-up matches how people round money by hand. The two modes differ on exact ties: 10.10 × 15% off is 8.585, which gives 8.59 half-up (the cart's result) and 8.58 half-even (both run in V2). `tests/test_pricing.py:14-15` pins this with 2.345 → 2.35. Half-even would give 2.34, so that test does catch a switch. The reason for choosing it is inference.
- **Decimal throughout.** `CONTRIBUTING.md` says money is always `Decimal`, never float. The code enforces this by accident: a float price raises `TypeError` in `subtotal()` (V4).

**Where it could misbehave**
- **A 0% coupon changes the total.** Unrounded subtotals pass through when no coupon applies, but any applied coupon rounds. A 1.005 cart totals 1.005 without a coupon and 1.01 with a 0% one (V3). `format_price` rounds for display, so people mostly see cents.
- **Bad coupons fail late.** `percent` is validated only inside `apply_discount`, which `total()` calls only once the minimum is met. A coupon with percent 120 is silently ignored below its minimum and raises `ValueError` above it.
- **Float prices fail late too.** `subtotal()` raises `TypeError` on a float price (V4). `add` does not reject floats, so the error appears at the first `subtotal()` or `total()` call.

**Decided**
- **Case choice.** I traced a case that applies the coupon, then ran the below-minimum path and a half-cent tie. Other paths are not traced: removing items, quantity merging and the no-coupon path beyond the 1.005 run.

**Assumed**
- **No other caller.** I assumed nothing outside this repo sets `coupon` or calls `apply_discount`. A grep of the repo found only `cart.py:3` and `cart.py:32`. Other repositories are not visible to me.

**Verified**
- V1: `python3 -m unittest` → 4 tests, OK. This was run before the other runs, which is why `__pycache__` appeared; I deleted it afterward, and `git status --short` is clean.
- V2: the scratch script ran with Cart and `pricing` from `shop`, under `python3 -B` with stdin. It printed `59.97 50.97`, `8.59 8.585 8.58` and `39.98`.
- V3: the same script printed `1.005 $1.01` (no coupon) and `1.01` (0% coupon with minimum 0).
- V4: the same script printed `TypeError unsupported operand type(s) for +: 'decimal.Decimal' and 'float'`.
- Check you can run: `python3 -B -c "from decimal import Decimal as D; from shop.cart import Cart; c=Cart(); c.add('a',D('10.10')); c.coupon={'percent':15,'minimum':D('0')}; print(c.total())"`. It should print `8.59`. Changing `ROUND_HALF_UP` in `shop/pricing.py:11` to `ROUND_HALF_EVEN` should make it print `8.58` and fail the test at `tests/test_pricing.py:14`.

**Suggestions**
1. `shop/cart.py:29-33`: a 0% coupon changes the total (1.005 → 1.01) when it should leave it alone (shown in V3). Fix: round the total consistently, with or without a coupon, or skip rounding when percent is 0.
2. `shop/cart.py:9,31` and `shop/pricing.py:19`: an invalid coupon percent surfaces only when the minimum is met (from the trace, not run). Fix: validate the coupon when it is set, for example through a `set_coupon` method.
3. `shop/cart.py:11`: `add` accepts float prices, which break `subtotal()` later (V4). Fix: reject non-Decimal prices in `add`.
