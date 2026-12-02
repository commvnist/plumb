# bf-small-explain: branch, claude-sonnet-5-5

- Plugin: plumb at `dafc7e2` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at dafc7e2>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total in one place, `Cart.total` (`shop/cart.py:29-33`). The discounted amount is rounded to cents, half-up, in `apply_discount`.

I ran one case in a scratch interpreter, which changed no files. The cart holds 3 × 10.99 and 1 × 0.05, and the coupon is `{"percent": 15, "minimum": Decimal("20")}`.

**Trace**
- **T1:** `Cart.subtotal` (`shop/cart.py:26-27`) sums `unit_price * quantity` as `Decimal`, starting from `Decimal(0)`. Here that is 32.97 + 0.05 = `33.02`. Nothing is rounded at this step.
- **T2:** `Cart.total` (`shop/cart.py:31`) checks that a coupon is set and that `subtotal >= coupon["minimum"]`. Here 33.02 ≥ 20, so the discount applies. The comparison is inclusive, so a subtotal exactly at the minimum qualifies. With the minimum at 50 the total stays `33.02`.
- **T3:** `apply_discount(33.02, 15)` (`shop/pricing.py:18-21`) first rejects a percent outside 0–100 with `ValueError`.
- **T4:** The same function computes `33.02 * (100 - 15) / 100 = 28.067` (`shop/pricing.py:21`).
- **T5:** `_round_cents` (`shop/pricing.py:10-11`) quantizes to `0.01` with `ROUND_HALF_UP`, so 28.067 becomes `28.07`. The run printed `33.02 28.07`.

**Why it is rounded this way**
- **`Decimal`, not float:** `CONTRIBUTING.md` says "Money is always `Decimal`, never float." Floats cannot represent 0.1 or 2.345 exactly, so cents would drift.
- **Round once, at the end of the discount:** The multiply and divide stay exact, and `quantize` runs once. Rounding each step would add error. The alternative would be rounding the discount amount and subtracting it. That can differ by a cent, and nothing in the repo says which a shop would want, so this is inference.
- **Half-up, not Python's default half-even:** `quantize` defaults to banker's rounding, where 2.345 becomes 2.34. Half-up gives 2.35, which is what customers expect from a receipt. `test_round_cents_rounds_half_up` (`tests/test_pricing.py:14-15`) pins this. No commit message or doc records the reason; the history is two commits with no bodies. That makes it my inference.

**Where it could misbehave**
- **Rounding only happens under a coupon:** `total()` returns the raw subtotal when there is no coupon or the minimum isn't met (`shop/cart.py:33`). A unit price with more than two decimals, such as 0.005, would give an unrounded total. `format_price` rounds for display, but the value itself is not rounded.
- **Float percents are accepted:** `Decimal(percent)` at `shop/pricing.py:21` accepts them. 10.5 is exact in binary, so it worked in my run. A float like 0.1 would be converted to its long binary expansion before the maths. That is harmless after rounding to cents but breaks the "never float" rule in spirit.
- **Missing coupon keys:** A coupon dict without `percent` or `minimum` raises `KeyError` in `total()`. It is a plain dict with no validation.
- **No test covers the coupon path:** The tests cover `apply_discount` only for the over-100 case, and nothing covers `Cart.total`. A regression in the minimum check or the rounding order would not be caught.

**Check you can run:** `python3 -m unittest` gives `Ran 4 tests … OK`. I ran it and it passed. It confirms half-up rounding in `_round_cents` but not the cart-level total.

- **Verified:** V1: the scratch run above → `33.02 28.07`, `33.02` with the minimum unmet, `29.55` with a 10.5 percent. V2: `python3 -m unittest` → `Ran 4 tests in 0.000s`, `OK`.
- **Assumed:** 1. Rounding choices: no record explains half-up or round-after-discount, so the reasons given are inferred from the code and `CONTRIBUTING.md`.
- **Suggestions:**
  1. `shop/cart.py:33`: a sub-cent unit price gives an unrounded total when no coupon applies (shown by reading; not run) — round the returned subtotal as well.
  2. `tests/`: nothing covers `Cart.total` with a coupon, so a break in the minimum check or rounding order would pass the suite — add a test for the 33.02 / 15% case → `28.07`.
