# bf-small-explain: b39, claude-sonnet-5-5, run 2

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.159, 9 turns, 5 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only if the subtotal reaches the coupon's minimum. In that case `Cart.total()` takes `percent` off the subtotal and rounds the result to cents, with halves rounded up. Below the minimum, or with no coupon, the subtotal comes back untouched and unrounded.

The trace uses one item at 10.10 and a coupon of 15% with a minimum of 10.

T1 `shop/cart.py:9`: `coupon` starts as `None`. Nothing sets it except the caller, which assigns a plain dict with `percent` and `minimum`. There is no setter and no validation.
T2 `shop/cart.py:11-18`: `add("pen", Decimal("10.10"))` appends one item with quantity 1.
T3 `shop/cart.py:27`: `subtotal()` sums `unit_price * quantity` as `Decimal`, starting from `Decimal(0)`, giving 10.10. It does no rounding.
T4 `shop/cart.py:31`: `total()` checks that a coupon exists and that `subtotal >= coupon["minimum"]`. Here 10.10 >= 10, so the discount applies. The comparison uses the unrounded subtotal. If either test fails, line 33 returns the raw subtotal.
T5 `shop/pricing.py:19`: `apply_discount` rejects a percent outside 0–100 with `ValueError`.
T6 `shop/pricing.py:21`: it computes `10.10 * (100 − 15) / 100 = 8.585`. It multiplies before dividing, with everything in `Decimal`, so the figure is exact.
T7 `shop/pricing.py:10-11`: `_round_cents` quantizes 8.585 to `0.01` with `ROUND_HALF_UP`, giving 8.59. `format_price` (`shop/pricing.py:14-15`) reuses the same rounding for display.

The reasons behind the code follow.

`Decimal` is used because `CONTRIBUTING.md:4` says "Money is always `Decimal`, never float." That is why 8.585 is exact and lands on a real half. A float would give a value like 8.58499… and round down unpredictably.

Half-up has no recorded reason. No record gives the reason (searched: README.md, CONTRIBUTING.md, the two commit messages, no ADRs exist). The code shows what it does. In the run, half-even gives 8.58 where half-up gives 8.59. Half-up is the usual retail convention of rounding 0.5 of a cent up, and that is probably the intent, but it is not recorded. `tests/test_pricing.py:15` pins half-up on `_round_cents` alone (2.345 → 2.35).

Rounding happens once, at the end. Intermediate values are never rounded, so the customer pays the rounding of the exact discounted amount. That is a consequence of the code layout, not a recorded decision.

The minimum check also uses the unrounded subtotal (see Suggestions 1).

- **Decided:**
  1. Case choice: I used 10.10 at 15% because it lands exactly on a half cent, which is where the rounding mode shows.
- **Assumed:**
  1. Coupon shape: I read the coupon as a dict with `percent` and `minimum`, from `shop/cart.py:31-32` only. No code in the repo builds one.
- **Verified:**
  - V1: `/tmp/trace_case.sh "$PWD" > /tmp/out1.txt 2>&1; echo "exit=$?"` → exit=0. Output: `subtotal 10.10 total 8.59 $8.59`, `half-even would give 8.58`, `below minimum: 10.10`, `no coupon, unrounded: 1.005`. The script copies HEAD into a scratch directory and runs there. `/tmp/trace_case.sh` is outside the repo, so it is not pasteable from the repository root as is. The script body is the check.
  - V2: `python3 -m unittest > /tmp/out2.txt 2>&1; echo "exit=$?"` (in a scratch copy of HEAD) → exit=0, 4 tests OK. The working tree is unchanged (`git status --porcelain` printed nothing).
- **Unchecked:** `Cart.add` and `Cart.remove` were read but not run. No test covers `Cart` or the happy path of `apply_discount`.
- **Suggestions:**
  1. Raw totals: `shop/cart.py:33`: with no coupon, or below the minimum, `total()` returns the unrounded subtotal. A 1.005 item gives a total of `1.005`, while the discounted path always returns two decimals (V1). Rounding is inconsistent, and `format_price` is the only place that hides it. — Round in `total()` on both paths, or document that the total is unrounded.
  2. No cart tests: `tests/test_pricing.py`: nothing tests `Cart.total()`, the minimum threshold, or an `apply_discount` result. A change to rounding mode or to `>=` vs `>` would pass the suite. — Add a cart test for the 10.10 case and for exactly-at-minimum.
  3. Unvalidated coupon: `shop/cart.py:31`: a coupon dict missing `minimum` or `percent` raises `KeyError` at total time, far from where it was assigned. — Validate when the coupon is set.
