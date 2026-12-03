# bf-small-explain: branch, claude-sonnet-5-5, run 2

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.119, 10 turns, 7 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only when the subtotal reaches the coupon's minimum. The discounted amount is then rounded to whole cents, half-up, in a single step. Rounding happens only in the discount path. For the case I ran, two $1.25 items with a 15% coupon, the subtotal is 2.50 and the total is 2.13.

The trace below follows that case: `Cart.add("a", Decimal("1.25"), 2)` and `coupon = {"minimum": Decimal("2"), "percent": 15}`.

- **T1, `shop/cart.py:11-18`:** `add` appends one item with `unit_price` 1.25 and `quantity` 2. The coupon is just a plain dict stored in `self.coupon` (`cart.py:9`). Nothing validates it until `total()` runs.
- **T2, `shop/cart.py:26-27`:** `subtotal()` sums `unit_price * quantity` starting from `Decimal(0)`, which gives 2.50. This sum is never rounded. Unit prices with more than two decimals pass straight through (a 1.255 item gives a subtotal of 1.255).
- **T3, `shop/cart.py:31`:** the coupon applies only if one is set and `subtotal >= minimum`, so 2.50 >= 2 holds. With a minimum of 3 I got a total of 2.50, unchanged and unrounded.
- **T4, `shop/pricing.py:19-20`:** `apply_discount` first checks that `percent` is between 0 and 100, otherwise it raises `ValueError`.
- **T5, `shop/pricing.py:21`:** the amount is multiplied by `(100 - 15)` and divided by 100, which gives exactly 2.125. `_round_cents` then quantizes to two places with `ROUND_HALF_UP`, so 2.125 becomes 2.13.

The reasons come from the code and its tests; no commit message or record states them, so they are my inference.

- **Decimal, not float:** `CONTRIBUTING.md` says money is always `Decimal`. A float 1.25 passed to `add` fails at `sum(..., Decimal(0))` with a `TypeError`, as the run shows. Binary floats also can't represent most cents exactly.
- **Multiply first, divide by 100 last:** `amount * (100 - percent) / 100` keeps the intermediate value exact. Rounding once at the end avoids rounding twice. The alternative, computing the discount and subtracting it, would round the discount and the remainder separately.
- **Half-up, not Python's default:** `Decimal.quantize` defaults to half-even, which would give 2.12 for 2.125. Half-up is what a customer expects when checking by hand. `test_round_cents_rounds_half_up` (`tests/test_pricing.py:14`) pins this.
- **Rounding only on discount:** the no-coupon path returns the raw subtotal. `format_price` (`pricing.py:14`) rounds again for display, so the display is always cents. The stored total is cents only if a coupon applied.

- **Decided:**
  1. Case: I traced a half-cent boundary (2.125) because it is where the rounding mode matters. I judged that more informative than a round-number case.
- **Assumed:**
  1. Rationale: the "why" for half-up and for rounding once is my inference from the code and tests. No history records it.
- **Verified:**
  - V1: a scratch Python snippet building the carts above → subtotal 2.50, total 2.13, 2.50 with minimum 3, 1.255 with no coupon, and `TypeError` for a float price.
  - V2: `python3 -B -m unittest` → "Ran 4 tests", OK. None of them exercises `Cart.total` or the minimum check.
- **Unchecked:** `README.md` was not read.
- **Suggestions:**
  1. Unrounded total without a coupon: `shop/cart.py:33`: a 1.255 item with no coupon, or with the minimum unmet, gives a total of 1.255, which is not a valid cents amount (V1) — return `_round_cents(subtotal)` there, or round in `subtotal()`.
  2. Coupon never validated until checkout: `shop/cart.py:31-32`: a coupon with a missing key or a percent above 100 only fails inside `total()` (a `KeyError` or `ValueError` at `pricing.py:20`) (inferred from the code, not run) — validate when the coupon is set.
  3. Cart logic untested: `tests/test_pricing.py`: nothing covers the minimum threshold or the rounded total, so a change to `>=` or the rounding mode in `cart.py` would pass the suite (V2) — add a `Cart.total` test at the 2.50 / 15% boundary.
  4. Float prices fail late: `shop/cart.py:18`: a float is accepted by `add` and only fails later in `subtotal()` (V1) — reject non-`Decimal` prices in `add`.

To check it yourself, run the snippet in V1 from the repository root. The 2.50 / 15% case should print 2.13, not the 2.12 that banker's rounding would give.
