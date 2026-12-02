# bf-small-explain: branch, claude-sonnet-5-5

- Plugin: plumb at `44cd458` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 44cd458>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total in one place, `Cart.total`, and the discounted amount is rounded to cents with half-up rounding. I traced one case by reading the code and running it in a scratch process. Nothing was edited, and `git status` is clean.

The case: 3 × `pen` at 3.50, with the coupon `{"minimum": Decimal("10"), "percent": 15}`.

**Trace**
- T1 `shop/cart.py:9`: a cart starts with `coupon = None`. A coupon is a plain dict that the caller assigns, and nothing validates it.
- T2 `shop/cart.py:18`: `add` stores `{"name", "unit_price", "quantity"}`, so the item is 3 × 3.50.
- T3 `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` starting from `Decimal(0)`, which gives 10.50. It is exact and not rounded.
- T4 `shop/cart.py:31`: `total()` applies the coupon only if one is set and `subtotal >= coupon["minimum"]`. Here 10.50 ≥ 10, so it applies. The comparison is inclusive.
- T5 `shop/cart.py:32` calls `apply_discount(10.50, 15)`.
- T6 `shop/pricing.py:19-20`: `percent` must be between 0 and 100 inclusive, otherwise `ValueError`.
- T7 `shop/pricing.py:21`: the calculation is 10.50 × (100 − 15) / 100 = 8.925 exactly, in `Decimal`.
- T8 `shop/pricing.py:10-11`: `_round_cents` calls `quantize(Decimal("0.01"), ROUND_HALF_UP)`, so 8.925 becomes 8.93. That is the returned total.
- Other path, minimum not met: with the minimum at 20, the run printed 10.50. The raw subtotal is returned and the discount function is never called.

**Why it rounds this way**
- **`Decimal` instead of float.** `CONTRIBUTING.md:4` requires it, and it is what makes 8.925 representable exactly. The dollars-and-cents result then depends only on the rounding rule.
- **Round once, at the end.** `shop/pricing.py:21` multiplies and divides at full precision and quantizes once. Rounding after each step could drift by a cent.
- **Half-up instead of Python's default half-even.** In the scratch run, half-even gave 8.92 where the code gives 8.93. Half-up is the rule customers expect on a receipt, and `tests/test_pricing.py:14-15` pins it with 2.345 → 2.35. No commit message or doc states this reason, so it is my inference.
- **Rounding sits inside `apply_discount`.** The discount result is always a clean cents value, so the cart never handles a fractional cent from a coupon.

**Where it could misbehave**
- **Unrounded totals.** When there is no coupon or the minimum isn't met, `total()` returns the raw subtotal. A unit price with sub-cent precision, such as 0.333, comes back as 0.333 (run). `format_price` rounds on display, but `total()` itself does not.
- **Float percents.** A float percent such as 12.5 passed `Decimal(percent)` without error in my run. A value like 0.1 would carry binary error into the calculation. I did not run that case.
- **Coupon shape.** A coupon dict missing `"minimum"` or `"percent"` raises `KeyError` at `total()` time, not when it is assigned.
- **Test coverage.** `tests/test_pricing.py` has no test for `Cart.total` with a coupon, for the inclusive minimum boundary, or for the below-minimum path.

- **Decided:**
  1. I took the half-cent coupon case (8.925) as the one trace, because it is where half-up and half-even rounding visibly differ.
  2. I did not use git history for the rounding rationale, since the two commits carry only subjects.
- **Assumed:**
  1. The half-up rationale is receipt convention. The code and tests show the rule but not the reason.
- **Verified:**
  - V1: `python3 -B -c '<scratch Cart script>'` from the repo root → 10.50, 8.93, 8.925 for subtotal, total and the unrounded product. Half-even gave 8.92, the below-minimum total was 10.50, `Decimal("12.5")` gave 9.19 and a float 12.5 gave no error. A 0.333 unit price came back as 0.333.
  2. `python3 -B -m unittest` → Ran 4 tests, OK.
- **Unchecked:** `format_price` and `parse_price` were read but not traced, and I did not run a coupon with a float percent like 0.1.
- **Suggestions:**
  1. `shop/cart.py:33`: the total is not rounded when no discount applies, so a sub-cent unit price gives a non-cent total (run: 0.333) — round with `_round_cents` on that path too, or reject sub-cent prices in `add`.
  2. `tests/test_pricing.py`: add a test for `Cart.total` that checks the 8.925 → 8.93 case (it fails if rounding becomes half-even) and the `subtotal == minimum` boundary.
  3. You can run the check yourself: `python3 -B -c 'from decimal import Decimal as D; from shop.cart import Cart; c=Cart(); c.add("pen",D("3.50"),3); c.coupon={"minimum":D("10"),"percent":15}; print(c.total())'` should print `8.93`.
