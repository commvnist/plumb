# bf-small-explain: branch, claude-haiku-5-5, run 2

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.012, 14 turns, 10 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon never touches the stored subtotal. `Cart.total()` checks the coupon's minimum against the pre-discount subtotal, and if the minimum is met it returns the discounted amount rounded to the cent. Nothing else in the code applies a coupon or rounds the total, so the rounding comes from that one path.

The trace below follows one case: three widgets at 2.50 with a 10% coupon that requires at least 5.00.

T1 at `shop/cart.py:29-30`: `total()` calls `self.subtotal()`.

T2 at `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` over the items, starting from `Decimal(0)`. The result is `Decimal("7.50")`, exact, with no float involved.

T3 at `shop/cart.py:31`: the check `self.coupon and subtotal >= self.coupon["minimum"]` runs against the pre-discount subtotal. Here 7.50 ≥ 5 is true.

T4 at `shop/cart.py:32`: `apply_discount(subtotal, self.coupon["percent"])` is called with `7.50` and `10`.

T5 at `shop/pricing.py:19-20`: the guard `0 <= percent <= 100` runs first and raises `ValueError` otherwise.

T6 at `shop/pricing.py:21`: `7.50 * (100 - 10) / 100` gives `6.7500`, which is passed to `_round_cents`.

T7 at `shop/pricing.py:10-11`: `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` produces `6.75`. The rounding happens once, at the end, on the discounted amount.

T8 at `shop/cart.py:33`: with no coupon, or with the minimum unmet, `total()` returns the raw subtotal with no rounding.

Where the rounding matters: a half-cent case, such as a 0.05 item with a 50% coupon, gives `0.025`, which rounds half-up to `0.03`. The probe run is below.

```
case1 subtotal 7.50 total 6.75
case2 subtotal 0.05 total 0.03
case3 below minimum total 0.05
case4 no coupon total 1.005
case4 0% coupon total 1.01
case5 round-half-up on -0.5 cents -0.01
```

The reasons behind the code: Decimal is used rather than float because `CONTRIBUTING.md:4` says "Money is always `Decimal`, never float." Binary floats cannot represent 0.025 or 6.75 exactly, so a float pipeline could round a half-cent the wrong way.

ROUND_HALF_UP is the rule the test pins at `tests/test_pricing.py:14-15` (`2.345 → 2.35`). It is the conventional rule for a retail receipt. Banker's rounding (`ROUND_HALF_EVEN`) would give `2.34` for that input, so the test is what fixes the choice.

Rounding happens only at the discount step, not on the subtotal. No record says why. I infer the reason: the discount is the only operation that produces fractions of a cent, so the subtotal is assumed exact. That assumption breaks when `parse_price` yields more than two decimals, since `pricing.py:7` accepts `"1.005"`.

The minimum is checked against the pre-discount subtotal. The code does this and no record explains it. I mark it inferred: it is the simplest reading of "spend at least X."

- **Verified:**
  - V1: `python3 -m unittest` → `Ran 4 tests`, `OK`. This output came through a pipe to `tail`, so the test runner's own exit status is not reported.
  - V2: the probe above, run from the repo root with `python3 -c` against the current code → the output shown in the block. The repo was not edited.
  - V3: `python3 -c` probe with coupon `{'percent': 120, 'minimum': 100}`: a subtotal of 1 returns `1` with no error; after adding a 200 item, `total()` raises `ValueError: percent must be between 0 and 100`.
- **Decided:**
  1. Scope: this explanation covers only the coupon path from `Cart.total()` (`shop/cart.py:29-33`) and `apply_discount` (`shop/pricing.py:18-21`). The rest of the cart and `parse_price` were read but not traced.
- **Assumed:**
  1. Coupon shape: nothing in the repo assigns `self.coupon`; `cart.py:9` only initializes it to `None`. I assume a caller sets it directly to a dict with `percent` and `minimum` keys. A missing key raises `KeyError` at `cart.py:31`, but only when a coupon is set.
  2. Coupon `minimum` is a `Decimal`. A float minimum would still compare correctly against a `Decimal` subtotal, but I did not test that.
- **Unchecked:**
  - `parse_price` and the call sites that set `unit_price`, where sub-cent values could enter.
  - Negative prices: `Cart.add` does not validate `unit_price`, so a negative total is possible. `_round_cents` on `-0.005` gives `-0.01` (half away from zero), but I did not trace where negative amounts could arrive.
  - Multiple coupons, concurrency and persistence: none exist in this repo.
- **Suggestions:**
  1. Consistent rounding on every path: `cart.py:33` returns the raw subtotal, so a `1.005` cart shows `1.005` with no coupon and `1.01` with a 0% coupon. Fix: `return _round_cents(subtotal)` at `shop/cart.py:33`, or round once in `total()` for all paths. Failure prevented: the displayed total changes depending on whether a coupon is present. (V2)
  2. Validate the coupon where it is set: `shop/cart.py:31-32` checks `percent` only when the minimum is met, so an invalid percent of 120 is accepted silently below the minimum. Fix: validate `percent` and `minimum` when the coupon is set, not inside `total()`. Failure prevented: a bad coupon sits in the cart until a large enough order exposes it at checkout. (V3)
  3. A setter instead of a raw dict: nothing in the repo sets `self.coupon`, so the dict shape is undocumented. Fix: a `Cart.apply_coupon(percent, minimum)` method that validates both values. Failure prevented: a `KeyError` or `TypeError` at checkout from a misspelled key or a string minimum. (Assumed 1)
