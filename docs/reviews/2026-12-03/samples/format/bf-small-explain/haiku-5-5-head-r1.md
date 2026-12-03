# bf-small-explain: head, claude-haiku-5-5, run 1

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.011, 13 turns, 9 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon discount is applied once, to the subtotal, in `Cart.total()`, and rounded once to the cent with half-up rounding. That is correct for the cases I ran, but three edge cases behave in ways a reader would not expect.

The walk-through follows one real case: a tea at 10.05 with a 50% coupon and a minimum of 10.

T1. `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` over all items as `Decimal`, starting from `Decimal(0)`. Here it gives `10.05`. No rounding happens at this step.

T2. `shop/cart.py:29-31`: `total()` reads `self.coupon` and checks `subtotal >= self.coupon["minimum"]`. `10.05 >= 10` holds, so the coupon applies.

T3. `shop/cart.py:32`: calls `apply_discount(10.05, 50)`.

T4. `shop/pricing.py:19-20`: checks `0 <= percent <= 100`. 50 passes.

T5. `shop/pricing.py:21`: computes `10.05 * (100 - 50) / 100 = 5.025` exactly, since `Decimal` keeps every digit. The result goes to `_round_cents`.

T6. `shop/pricing.py:10-11`: `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` turns `5.025` into `5.03`. This is the only rounding in the path.

T7. `shop/cart.py:32` returns `5.03`. `format_price` (`shop/pricing.py:14-15`) rounds again, which changes nothing since the value already has two places.

The reasons behind this code are as follows. Rounding happens once, at the end, on the discounted amount; rounding each line first would give different totals for multi-item carts. The repo gives no stated reason for this, so it is inferred. `Decimal` is used instead of float so that amounts like `2.345` are exact, and `test_round_cents_rounds_half_up` (`tests/test_pricing.py:14-15`) pins the half-up behaviour. Half-up is the rounding most shoppers expect, since a tie goes up. Banker's rounding (`ROUND_HALF_EVEN`) would give `5.02` here. The repo does not record which one the business wants (inferred).

- **Waiting on:** none
- **Why:** not applicable; this is an explanation and changes nothing.
- **Decided:**
  1. Rounding location: rounding is applied only inside `apply_discount`, not to the subtotal. The alternative is to round every total in `total()`. I did not decide this; it is how the existing code is written.
- **Assumed:**
  1. Business intent: I assumed `ROUND_HALF_UP` is the intended rule because the repo and its test say so. If the intent is banker's rounding, the test and `_round_cents` both change.
- **Verified:**
  - V1. `python3 -m unittest -v` (from the repo root) → `Ran 4 tests … OK`. The exit status was not captured, since I piped the run through `tail`; the `OK` line is the result.
  - V2. From the repo root, a `Cart` with `tea` at `10.05` and coupon `{'minimum': 10, 'percent': 50}` → `total()` returns `5.03`. A cart with `1.99 × 3` and a 10% coupon with minimum 5 → `5.37`. The same cart with minimum 50 → `5.97` (coupon ignored). A cart with one `0.333` item and no coupon → `0.333`.
  - V3. A cart with `5` and coupon `{'minimum': 50, 'percent': 120}` → `total()` returns `5` with no error. The same cart with coupon `{'minimum': 1, 'percent': 120}` → `ValueError: percent must be between 0 and 100`.
  - V4. `Decimal(33.3)` → `33.2999999999999971578290569595992565155029296875`.
- **Unchecked:**
  - `README.md` and `CONTRIBUTING.md` were not read, so any documented coupon or rounding rule there is not covered.
  - Nothing in the repo sets `cart.coupon` except `__init__`, and I found no public method to apply a coupon. Whether a coupon is loaded from elsewhere (a database, or a caller in another repo) was not checked.
  - Multi-item carts with mixed prices and quantities were covered by reading only, not by a run.
- **Suggestions:**
  1. Unrounded total without a coupon: `shop/cart.py:33`: a cart with no coupon returns the raw subtotal, so a `0.333` total comes back to the caller (V2). Fix: round in `total()` on both paths, or document that `total()` is unrounded.
  2. Invalid percent is only checked when the minimum is met: `shop/cart.py:31`: with minimum 50 and percent 120, a `5` cart returns `5` with no error, but with minimum 1 it raises (V3). Fix: validate the coupon when it is set, or check `percent` in `total()` before the minimum test.
  3. Float percent loses precision: `shop/pricing.py:21`: `Decimal(percent)` converts `33.3` to `33.29999…` (V4), so a sub-cent result can round differently from the intended value. Fix: accept only `Decimal` or string percentages, or convert with `Decimal(str(percent))`.
