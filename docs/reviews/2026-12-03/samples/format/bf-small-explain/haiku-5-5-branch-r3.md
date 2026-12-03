# bf-small-explain: branch, claude-haiku-5-5, run 3

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.009, 13 turns, 10 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon never touches the cart's stored prices. `Cart.total()` takes the sum of line items, applies the coupon to that sum if it clears the minimum, and rounds the result once to cents, half-up.

The trace, for a cart holding one "tea" at 0.06 with a 25% coupon whose minimum is 0.05:

- T1 `shop/cart.py:26-27` → `subtotal()` sums `unit_price * quantity` over `self.items`, starting from `Decimal(0)`. Result: 0.06, unrounded.
- T2 `shop/cart.py:29-31` → `total()` stores that subtotal and checks `self.coupon and subtotal >= self.coupon["minimum"]`. 0.06 ≥ 0.05, so the coupon applies. The minimum is compared against the pre-discount subtotal.
- T3 `shop/cart.py:32` → calls `apply_discount(0.06, 25)`.
- T4 `shop/pricing.py:19-20` → rejects any percent outside 0–100.
- T5 `shop/pricing.py:21` → computes `0.06 * (100 - 25) / 100 = 0.045` exactly, then `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, giving 0.05.
- T6 `shop/cart.py:33` → when the coupon is missing or below the minimum, `total()` returns the raw subtotal with no rounding.

Nothing in the repo assigns `coupon`. `Cart.__init__` sets it to `None`, and the only other reference is the check in `total()`. The dict shape (`minimum`, `percent`) is an assumed contract for whatever code sets it.

**Why the rounding is the way it is:** rounding happens once, on the final discounted amount, not per line item or on the subtotal. The discount is multiplied out before dividing, so there's no intermediate rounding to drift. `ROUND_HALF_UP` is what a shopper expects: 0.045 becomes 0.05, not the banker's-rounding 0.04. The test file pins this for `_round_cents` alone (`tests/test_pricing.py:14-15`). The reason for the choice is inferred: no commit message, doc or comment records it, and `CONTRIBUTING.md` and `README.md` weren't read.

- **Decided:**
  1. Scope and case: traced the coupon path in `Cart.total()` and `apply_discount` only. Case chosen: 0.06 at 25%, a half-cent tie, because it's where the rounding mode shows.
  2. Reasons: the reasons for half-up and for single-pass rounding are inferred from the code, not recorded anywhere.
- **Assumed:**
  1. The coupon is a dict with `minimum` (a `Decimal`) and `percent` (an int), set by code outside this repo. Nothing here sets it, so if the caller passes a float `minimum`, the comparison behaves differently than the explanation shows.
  2. The minimum is meant to be checked against the pre-discount subtotal, as the code does. If it should be post-discount, the trace changes at T2.
- **Verified:**
  - V1 `python3 -I -m unittest discover -s tests -t .` → `Ran 4 tests … OK`, exit 0.
  - V2 `python3 -c '<trace script>'` (run from the repo root, in memory, no writes) → A `0.06` no coupon; B `0.045 -> 0.05` (25%, minimum 0.05); C `0.03` (50%, half-up of 0.03 exact); D `0.06` (below minimum 1, unchanged); E `0.999` (no coupon, subtotal of 3 × 0.333 left unrounded).
  - Case B is the rounding case that shows half-up at work. Case E shows the subtotal path isn't rounded.
- **Unchecked:**
  - No test exercises `Cart.total()` or a coupon at all. The discount path has only the over-100 rejection test.
  - I didn't read `README.md` or `CONTRIBUTING.md` for a documented rounding rule.
  - The `-I` run was my own check; I deleted the `__pycache__` directories my runs created, and `git status` is clean.

- **Suggestions:**
  1. Inconsistent rounding in `total()`: `shop/cart.py:33` returns an unrounded subtotal when no coupon applies (E gives `0.999`), but a coupon rounds to cents. Output can carry sub-cent amounts. Fix: `return _round_cents(subtotal)` there, or round the subtotal once in `total()` before the coupon check.
  2. Untested money path: `shop/cart.py:29-33` has no test for a coupon applying, a coupon below its minimum, or the no-coupon total. A regression that drops the minimum check would pass the current suite. Fix: add tests for cases B, D and E above.
  3. Float input: `shop/pricing.py:21` wraps `percent` in `Decimal(...)`, so a float like `25.5` is converted from its binary value rather than exactly. Fix: require `int` or `Decimal` at the boundary, or document it.
