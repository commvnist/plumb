# bf-small-explain: head, claude-sonnet-5-5, run 4

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.154, 9 turns, 5 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only inside `Cart.total()`. When it applies, the discounted amount is rounded to whole cents, half-up, in one step. I traced one case through the code and ran it in a scratch interpreter.

The case is a cart with one pen at 10.50 and the coupon `{"percent": 15, "minimum": Decimal("5")}`. Nothing in the code builds or validates a coupon: `shop/cart.py:9` starts it as `None`, and callers assign a dict to `cart.coupon` themselves.

- **T1, `shop/cart.py:18`:** `add("pen", Decimal("10.50"))` stores an item dict with quantity 1. Adding the same name again only raises its quantity (`cart.py:15-17`). The first unit price wins, so a second add at a different price is silently ignored.
- **T2, `shop/cart.py:27`:** `subtotal()` sums `unit_price * quantity` starting from `Decimal(0)`, so it stays a `Decimal` even for an empty cart. It gives 10.50 and is not rounded.
- **T3, `shop/cart.py:31`:** `total()` applies the coupon only if one is set and `subtotal >= coupon["minimum"]`. Here 10.50 >= 5, so it does. With a minimum of 20 the check fails and the total is the plain 10.50 (run).
- **T4, `shop/pricing.py:52-53`:** `apply_discount(10.50, 15)` rejects any percent outside 0–100 with `ValueError`.
- **T5, `shop/pricing.py:54`:** the amount becomes `10.50 * (100 - 15) / 100`, which is exactly 8.925. `_round_cents` then quantizes to two places with `ROUND_HALF_UP` (`pricing.py:44`), giving 8.93. That matches the run.

Money is `Decimal` and never float (`CONTRIBUTING.md:4`). Python's default `Decimal` rounding is half-even, which would give 8.92 here. Half-up gives the 8.93 a shopper checking by hand expects. The test `test_round_cents_rounds_half_up` (`tests/test_pricing.py:69`) pins 2.345 to 2.35, which half-even would turn into 2.34. No commit message or doc says why half-up was picked, so the shopper-expectation reason is my inference.

Rounding happens once, after the full multiply-and-divide (`pricing.py:54`). Rounding the discount amount and the remainder separately could drift by a cent. The percent is also applied to the whole subtotal, not to each line. This keeps the cart simple, and a per-line scheme would round differently.

- **Decided:**
  1. Case choice: I used a half-cent result, because it is the only kind of case where the rounding mode is visible.
- **Assumed:**
  1. Rationale for half-up: it matches shopper expectation. Nothing in the repo or its history states a reason.
  2. Coupon shape: `{"percent", "minimum"}` is read off `cart.py:31-32`. No code or doc defines it.
- **Verified:**
  1. V1: `python3 -I -c "<pen cart, coupon percent 15, minimum 5>"` → subtotal 10.50, total 8.93, exact value 8.925. With minimum 20 the total is 10.50. With percent `Decimal("12.5")` it is 9.19. With float `15.5` it is 8.87. The case was built and run by hand, so I can't give a single pasteable command.
  2. V2: `python3 -m unittest` → Ran 4 tests, OK.
  - To check it yourself, run V1 with `percent` 15 and see 8.93. Then swap `ROUND_HALF_UP` for `ROUND_HALF_EVEN` at `shop/pricing.py:44` in a scratch copy and see 8.92. The existing test, which pins 2.345 to 2.35, should fail on that change.
- **Unchecked:**
  - Float percents such as `0.1` are not run. Only `15.5`, which is exact in binary, was.
  - The undiscounted path was not run with a fractional-cent subtotal. The unrounded return is a read of `cart.py:33`.
- **Suggestions:**
  1. Unrounded undiscounted total: `shop/cart.py:33`: with no coupon, or a subtotal below the minimum, `total()` returns the raw subtotal, so a price like 0.333 × 3 yields 0.999 (traced from the code, not run) — return `_round_cents(subtotal)`, which needs a public name in `pricing`.
  2. Float percent: `shop/pricing.py:54`: `Decimal(percent)` on a float like `0.1` keeps its binary error, which the final rounding usually hides (inferred, not run) — convert with `Decimal(str(percent))`.
  3. Unvalidated coupon: `shop/cart.py:31-32`: a coupon missing `minimum` or `percent` raises a bare `KeyError` at total time (read, not run) — make coupon a small class that checks its fields when it is created.
  4. Untested cart: `tests/test_pricing.py`: no test covers `Cart.total()`, the minimum threshold, or the fact that a coupon at exactly the minimum applies (`>=`) — add cart tests for those.
  5. Silent price conflict: `shop/cart.py:15-17`: re-adding a name at a different price keeps the old price with no error (run: `x` kept 0.10 and ignored 9) — raise on a mismatched price.
