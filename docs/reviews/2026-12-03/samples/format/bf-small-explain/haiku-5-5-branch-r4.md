# bf-small-explain: branch, claude-haiku-5-5, run 4

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.011, 11 turns, 8 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon is applied once, at the end, to the whole pre-discount subtotal, and the result is rounded to the cent once, half-up. Only `Cart.total()` in `shop/cart.py` does this, so all the behaviour below comes from that file and `shop/pricing.py`.

Trace, using the case of a Mug at 4.99 × 3, a Pen at 0.35, and a 15% coupon with a 10.00 minimum:

- **T1** `Cart.add` (`shop/cart.py:11-18`) stores each unit price as given and merges repeat adds of the same name by adding to the quantity.
- **T2** `Cart.subtotal` (`shop/cart.py:26-27`) sums `unit_price * quantity` in `Decimal`, starting from `Decimal(0)`. Here 4.99 × 3 + 0.35 = 15.32, exactly.
- **T3** `Cart.total` (`shop/cart.py:29-31`) applies the coupon only if `self.coupon` is set and the subtotal is at least `coupon["minimum"]`. The minimum is checked against the pre-discount subtotal.
- **T4** `apply_discount` (`shop/pricing.py:18-21`) rejects a percent outside 0–100, then computes `amount * (100 - percent) / 100` in `Decimal`. Here 15.32 × 85 / 100 = 13.022, exactly.
- **T5** `_round_cents` (`shop/pricing.py:10-11`) quantizes to 0.01 with `ROUND_HALF_UP`, giving 13.02.
- **T6** When there is no coupon or the minimum isn't met, `total()` returns the subtotal unchanged (`shop/cart.py:33`). It is not rounded there. Rounding to cents happens only in `format_price` (`shop/pricing.py:14-15`), for display.

Why it's rounded this way:
- `Decimal` throughout, not float, because `CONTRIBUTING.md:7` says money is always `Decimal`. Float can't hold 2.115 exactly, so a half-cent could round the wrong way.
- The discount is applied to the whole subtotal and rounded once. That avoids a cent of drift per line item. Per-line rounding would give different totals on multi-item carts; I haven't run that comparison.
- `ROUND_HALF_UP` is chosen explicitly. Python's default quantize mode is half-even, which would round 2.105 to 2.10 instead of 2.11. The repo's test (`tests/test_pricing.py:14-15`) pins half-up for 2.345 → 2.35.

- **Decided:**
  1. Single rounding point: the discount is applied to the whole subtotal and rounded once in `_round_cents` (`shop/pricing.py:21`). The alternative is per-line rounding. Judgement, inferred from the code; the commit messages record no reason.
  2. Half-up rounding (`shop/pricing.py:11`) over the default half-even. Judgement, inferred; the repo's test pins it.
- **Assumed:**
  1. A coupon is a dict with `percent` and `minimum` keys, assigned directly to `cart.coupon`. The repo has no setter or caller besides the tests, so this shape comes from reading `cart.py:31-32`. If a caller passes another shape, `total()` raises `KeyError`.
- **Verified:**
  - V1: `cd /tmp/explain-scratch && python3 trace.py` → exit 0. Output: `subtotal 15.32`; `total with 15% 13.02`; `raw discount 13.022`; `half-up 2.115 2.12`; `half-up 2.105 2.11`; `below minimum 15.32`; `float price: TypeError unsupported operand type(s) for +: 'decimal.Decimal' and 'float'`. The scratch directory is a copy of `shop/` at commit f2e88ac; the script is in that directory.
- **Unchecked:** `tests/test_pricing.py` covers parsing, `_round_cents`, and the percent > 100 error. Nothing tests `Cart.total()` or the coupon path. The repo's own check, `python3 -m unittest` from the repository root, was not run.
- **Suggestions:**
  1. Float prices are accepted at add time: `shop/cart.py:11-18`: `add("X", 1.5, 2)` is accepted and `total()` then raises `TypeError` at checkout (V1's last line). Fix: reject non-`Decimal` prices in `add()`.
  2. Unrounded total without a coupon: `shop/cart.py:33`: a unit price with sub-cent digits (e.g. `Decimal("0.333")`) returns an unrounded total from `total()`; only `format_price` rounds it. Inferred from the read; not run. Fix: round in `total()` or document that `total()` is unrounded.
  3. Coupon shape isn't checked when set: `shop/cart.py:31-32`: a coupon with a percent over 100 is accepted by assignment and only fails inside `total()` with `ValueError`. Fix: validate the coupon when it is assigned, or in a setter.
- **Waiting on:** none.
