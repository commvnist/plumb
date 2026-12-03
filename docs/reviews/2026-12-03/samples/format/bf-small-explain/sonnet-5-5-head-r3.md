# bf-small-explain: head, claude-sonnet-5-5, run 3

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.118, 11 turns, 8 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only inside `Cart.total()`, which calls `apply_discount`. That function rounds the discounted amount half-up to whole cents. The code never records why it rounds that way. The same rounding applies to coupon-discounted totals only, not to totals without a coupon (see Suggestions 1).

I traced one case in a scratch run. The cart holds 3 × $3.33 with a coupon of 15% off, minimum $5.

- T1, `shop/cart.py:9`: a new cart starts with `coupon = None`. Nothing in the repo sets it, so a caller assigns a dict with `percent` and `minimum` directly. In the run that was `{'percent': 15, 'minimum': Decimal('5')}`.
- T2, `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` over the items, starting from `Decimal(0)`. The result is 9.99 (V1).
- T3, `shop/cart.py:31`: the coupon applies only if one is set and `subtotal >= minimum`. Here 9.99 ≥ 5, so it applies. If it fails, `total()` returns the raw subtotal with no discount and no rounding (T6).
- T4, `shop/cart.py:32`: it calls `apply_discount(9.99, 15)`.
- T5, `shop/pricing.py:19-21`: percent outside 0–100 raises `ValueError`. Otherwise it computes `9.99 * (100 − 15) / 100`, which is 8.4915, and passes that to `_round_cents`.
- T6, `shop/pricing.py:10-11`: `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, giving 8.49. The cart returns that value (V1). When the coupon does not apply, the unrounded subtotal comes back instead.

The code makes three choices here. The record behind them is the two commits ("Add pricing helpers and cart" and "Add contributing notes") and the README/CONTRIBUTING files. None of them mentions rounding, so the reasons below are my inference.

- **`Decimal` instead of `float`:** `Decimal` keeps money exact (inferred). With floats, 0.1 + 0.2 ≠ 0.3, and a half-cent tie could round the wrong way.
- **`ROUND_HALF_UP` instead of Python's default:** `quantize` defaults to half-even (banker's rounding), which sends 2.345 to 2.34. Half-up sends it to 2.35, which matches what customers expect from a receipt (inferred). `test_round_cents_rounds_half_up` pins this (`tests/test_pricing.py:14-15`).
- **Round once, after the percentage math:** the multiplication and division by 100 stay exact, and rounding happens once at the end. Rounding the multiplier or each line item first would let errors accumulate (inferred).

- **Done:** nothing changed; this was read-only.
- **Decided:**
  1. Scope: I covered the coupon-to-total path and its rounding only. I did not cover `parse_price` or `format_price`.
  2. Case: I used a 15% coupon whose minimum is met, plus three side probes (V1).
- **Assumed:**
  1. Rationale: the reasons for `Decimal` and half-up rounding are inferred. If the author meant something else, such as a legal or accounting rule, only the author can say.
  2. Coupon shape: the `{"percent", "minimum"}` dict is assumed to be the intended interface. No code constructs it, so this comes from `shop/cart.py:31-32` alone.
- **Verified:**
  - V1: `python3 -I -c "<Cart with 3×3.33, coupon 15%/min 5 → subtotal(), total(); plus probes>"` → subtotal 9.99, total 8.49. Probes: a 4.99 cart with a minimum of 5 gives 4.99 with no discount. A 2.345 cart with a 0% coupon gives 2.35. A 0.10 + 2.345 cart with no coupon gives 2.445.
  - V2: `python3 -m unittest discover -s tests -t .` → Ran 4 tests, OK.
  - Check to repeat: run the V1 probe with an item of `Decimal('2.345')` and a 0% coupon. It should print 2.35. Removing the coupon should print 2.345.
- **Unchecked:**
  - `format_price` and `parse_price` were not traced.
  - No test covers `Cart.total()`.
  - Nothing exercised negative prices or a negative or missing `minimum`.
- **Suggestions:**
  1. Uneven rounding: `shop/cart.py:33`: a cart with no coupon, or one below the minimum, returns an unrounded total such as 2.445 (V1), while a 0% coupon on the same cart returns 2.35. Total precision then depends on whether a coupon applied. A fix is to wrap the return in `_round_cents`, or have `format_price` always be the display path.
  2. Coupon not validated: `shop/cart.py:31`: a coupon dict missing `minimum` or `percent` raises `KeyError` at total time, not when it is set (inferred from the code). A fix is to add a `set_coupon` method that validates it.
  3. No cart test: `tests/test_pricing.py`: nothing tests `Cart.total()`, so a change to the minimum check (`>=` vs `>`) would pass the suite (inferred from V2). A fix is to add tests for exactly-at-minimum and just-below-minimum.
