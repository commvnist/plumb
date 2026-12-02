# bf-small-explain: branch, claude-haiku-5-5

- Plugin: plumb at `dafc7e2` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at dafc7e2>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon is applied in `Cart.total()`, which discounts the pre-discount subtotal and rounds to cents once, at the end, with half-up rounding. Nothing else in the repo sets `coupon`, so the only way a coupon takes effect is direct assignment. I ran the cases below and the existing test suite passes (4 tests).

**Trace: a 15% coupon on 3 × $3.33**

- **T1** `shop/cart.py:11-18`: `add("widget", Decimal("3.33"), 3)` stores one line item with `unit_price` `3.33` and `quantity` `3`.
- **T2** `shop/cart.py:26-27`: `subtotal()` sums `unit_price × quantity` starting from `Decimal(0)`, giving `9.99`. Every value stays an exact `Decimal`.
- **T3** `shop/cart.py:29-31`: `total()` checks that a coupon is set and that `subtotal >= coupon["minimum"]`. Here `9.99 >= 5`, so the coupon applies. The minimum is compared against the pre-discount subtotal.
- **T4** `shop/cart.py:32` → `shop/pricing.py:18-21`: `apply_discount(9.99, 15)` validates the percent, then computes `9.99 × (100 − 15) / 100 = 8.4915` exactly. `_round_cents` quantizes that to `8.49` with `ROUND_HALF_UP`.
- **T5** `shop/cart.py:33`: if the coupon does not apply, `total()` returns the raw subtotal with no rounding.

Run: `python3 -c` with the cart above → `subtotal 9.99`, `total15 8.49`.

**Why it's rounded this way**

- **Single rounding at the end.** The code multiplies first, divides once, then rounds (`pricing.py:21`). Rounding at each step would compound errors. A worked example: `1.01` at 50% is `0.505`, which rounds half-up to `0.51` (run: `half 0.51`).
- **Half-up, not Python's default.** `Decimal` quantizes half-even by default. The code passes `ROUND_HALF_UP` explicitly, so a value ending in exactly half a cent goes up, which is what a customer expects on a receipt.
- **Decimal, not float.** `CONTRIBUTING.md:4` requires `Decimal` for money. Floats cannot represent `0.505` exactly, so a tie could round the wrong way.

**Decided**

1. **Round once, after the discount:** the alternative was rounding each intermediate value. It was rejected because the intermediate values compound error. Judgment; no record.
2. **`ROUND_HALF_UP`:** the alternative was the `Decimal` default, `ROUND_HALF_EVEN`. Judgment; no record found.

**Assumed**

3. **The coupon is a dict with `percent` and `minimum` keys:** this is inferred from `cart.py:31-32`. Nothing in the repo creates or validates a coupon.

**Why** (what the code does not guard)

- An unrounded total with no coupon. `Cart` with one `2.345` item returns `total() == 2.345`, not `2.35` (run: `no coupon unrounded 2.345`). Only `format_price` rounds, so a caller that uses `total()` directly gets sub-cent values.
- A below-minimum coupon is silently ignored. `total()` returns the full subtotal with no error (run: `below min 10`).
- An invalid `percent` is only rejected when the coupon applies. A `percent` of 120 with a subtotal below the minimum never raises; one above the minimum raises `ValueError` at `total()` time, not when the coupon is set.
- A missing `minimum` or `percent` key raises `KeyError` at `total()` time. Inferred from `cart.py:31-32`; not run.

**Suggestions**

4. **Test the coupon path:** `tests/test_pricing.py` covers `_round_cents` and the `percent` check, but nothing covers `Cart.total()` or the minimum. The first bug that changes a coupon result would go unnoticed. Add a test that asserts `Cart` with a 15% coupon on `9.99` totals `8.49`, plus one for the below-minimum case.
5. **Validate coupons on assignment:** a coupon with a bad `percent` or missing `minimum` is only caught at checkout. Checking it when set would fail at the source.

**Verified**

- `python3 -c "...Cart..."` (cart from T1, coupon `{'percent':15,'minimum':Decimal('5')}`) → exit 0, `subtotal 9.99`, `total15 8.49`.
- Same run, `1.01` at 50% → `half 0.51`; `10` at 20% with minimum 50 → `below min 10`; `2.345` no coupon → `no coupon unrounded 2.345`.
- `python3 -m unittest` → `Ran 4 tests … OK`.

**Unchecked**

- `Cart.total()` with a coupon is not covered by any test.
- Non-`Decimal` inputs (floats, a float `percent`) are not run. The behaviour is inferred from Python's `Decimal` rules, which reject mixing with `float`.
- Only `shop/cart.py` and `shop/pricing.py` were read. `shop/__init__.py` was not read.

Nothing was changed.
