# bf-small-explain: branch, claude-sonnet-5-5, run 4

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.129, 8 turns, 5 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon is applied in `Cart.total()`. It takes a percentage off the subtotal and rounds to cents once, half-up, at the end. I changed nothing. All four existing tests pass (V1).

The trace uses a cart of 3 × 19.99 with a 15% coupon that has a 50 minimum (run in V2).

- T1: `shop/cart.py:11-18` `add` stores `{"name", "unit_price": Decimal("19.99"), "quantity": 3}`. The coupon is not a method. `shop/cart.py:9` initialises `self.coupon = None`, and the caller assigns a dict with `minimum` and `percent` keys directly.
- T2: `shop/cart.py:26-27` `subtotal()` sums `unit_price * quantity` as Decimals, starting from `Decimal(0)`. It gives `59.97` with no rounding, because Decimal multiplication of two-place prices by an integer is exact.
- T3: `shop/cart.py:31` checks that a coupon is set and that `subtotal >= coupon["minimum"]`. Here `59.97 >= 50`, so the discount applies. Below the minimum, or with no coupon, `shop/cart.py:33` returns the raw subtotal.
- T4: `shop/cart.py:32` calls `apply_discount(59.97, 15)`.
- T5: `shop/pricing.py:52-53` rejects any percent outside 0–100 with a `ValueError`. Here 15 passes.
- T6: `shop/pricing.py:54` computes `59.97 * (100 - 15) / 100 = 50.9745` at full Decimal precision. The multiplication comes before the division, and nothing is rounded yet.
- T7: `shop/pricing.py:10-11` `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, giving `50.97`. This is the only rounding step, and `total()` returns that value.

The rounding follows from three choices. I found no commit message, issue or review that records any of them, so the reasons below are my inference.

- **Round once, at the end.** The unrounded subtotal is exact, so there is nothing to round before the discount. Rounding only the result keeps the total within half a cent of the true figure. The alternative is rounding per line item or per discount step, which accumulates error. The discount line is also the only place a non-cent amount can appear. (inferred)
- **Half-up rather than Python's default half-even.** Half-up is how a customer checking by hand would round. The test at `tests/test_pricing.py:14-15` pins `2.345 → 2.35`, and half-even would give `2.34`. I confirmed the difference in V2: a 5% coupon on 10.30 gives `9.785`, which half-up turns into `9.79` and half-even into `9.78`. The cost is a small upward bias on exact halves. The rule is stated in the test name, but no record gives the reason. (inferred)
- **Decimal, not float.** `CONTRIBUTING.md:4` requires this, and exact halves like `9.785` only exist as exact values in Decimal. The arithmetic order in T6 (multiply, then divide) also keeps the result exact until the single quantize.

- **Decided:**
  1. Case chosen: the 19.99 × 3 cart with a 15% coupon, because it applies the coupon above the minimum and rounds a non-trivial value (`50.9745`). It leaves out the below-minimum path, which only returns the subtotal.
- **Assumed:**
  1. Reasons for the rounding rules: the repository records none, so the reasons above are inferred from the code, the tests and `CONTRIBUTING.md`.
- **Verified:**
  1. V1: `python3 -m unittest` → Ran 4 tests, OK.
  2. V2: a scratch `python3 -I -` script that builds the carts and calls `total()`:
     - 3 × 19.99, 15% coupon, minimum 50 → subtotal `59.97`, total `50.97`.
     - 1 × 10.30, 5% coupon, minimum 0 → `9.79`, against `9.78` under half-even.
     - 1 × 10.333, no coupon → `10.333`, unrounded (see Suggestions 1).
     - 1 × 10.30, percent `Decimal("0.5")` → `10.25`.
     - 1 × 10.30, percent `5.5` (a float) → `9.73`, and no error (see Suggestions 3).
- **Suggestions:**
  1. Unrounded total without a coupon: `shop/cart.py:33`: with no coupon, or a subtotal below the minimum, `total()` returns the subtotal as is. An item priced `10.333` gives a total of `10.333` rather than a cent amount (V2). It cannot happen with prices in whole cents, but `parse_price` accepts any number of decimals (`shop/pricing.py:7`). — round the return value, or validate prices to two places in `Cart.add`.
  2. Coupon dict has no validation: `shop/cart.py:31-32`: a coupon missing `minimum` or `percent` raises a `KeyError` at total time rather than when it is assigned (inferred from the code, not run). — add a `Cart.apply_coupon` method that validates the dict.
  3. Float percents accepted: `shop/pricing.py:54`: `Decimal(percent)` converts a float exactly, so `5.5` works (V2), but a value like `0.1` becomes its binary expansion, which risks a stray cent (inferred, not run). — convert with `Decimal(str(percent))`, or reject floats.
  4. Minimum compares the pre-discount subtotal: `shop/cart.py:31`: this is a business rule, not a bug, but the code does not say it was chosen deliberately. — add a one-line comment, or confirm the rule with the owner.
  5. Rounding test only covers the helper: `tests/test_pricing.py:14-15`: no test goes through `Cart.total()`, so reverting the end-of-pipeline rounding at `shop/pricing.py:54` would not fail any test. — add a cart-level test using the 10.30 / 5% case (`9.79`).
- **Unchecked:** The one check to run yourself is `python3 -m unittest`, which passes (V1). Whether any caller outside this repository assigns `Cart.coupon`: only the two commits here were read, and there are no other callers in the tree.
