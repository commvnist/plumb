# bf-small-explain: branch, claude-haiku-5-5, run 1

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.009, 12 turns, 9 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

Nothing was changed. A coupon reaches a cart's total through one check in `Cart.total()` and one rounding step in `apply_discount`, which rounds the discounted amount to the cent with ROUND_HALF_UP. The four existing unit tests pass, and my traces match the code as read.

T1. `shop/cart.py:11-18` `Cart.add` stores each line as a dict with a `Decimal` unit price and an integer quantity. No rounding happens here.

T2. `shop/cart.py:26-27` `Cart.subtotal` sums `unit_price * quantity` over the lines, starting from `Decimal(0)`. The result is exact and not rounded. For the example, three pens at 3.33 give 9.99.

T3. `shop/cart.py:29-31` `Cart.total` checks whether `self.coupon` is set and whether the subtotal is at least `coupon["minimum"]`. The check uses the pre-discount subtotal, and `>=` means a subtotal exactly at the minimum qualifies. If either condition fails, the method returns the unrounded subtotal (`cart.py:33`).

T4. `shop/cart.py:32` calls `shop/pricing.py:18-21` `apply_discount(subtotal, percent)`. It rejects a percent outside 0–100, then computes `amount * (100 - percent) / 100` in Decimal and passes the result to `_round_cents` (`pricing.py:10-11`), which quantizes to `0.01` with `ROUND_HALF_UP`. For the example, 9.99 × 85 / 100 = 8.4915, which becomes 8.49.

T5. `shop/pricing.py:14-15` `format_price` applies `_round_cents` again before display. Rounding an already-rounded value changes nothing, so display is consistent with the total.

Reasons: Decimal is used so that money is not subject to binary float error. The rounding is applied once, to the final discounted amount, not per line item and not to the subtotal; this is the only point where the coupon path reaches cents. `ROUND_HALF_UP` is set explicitly because Python's `quantize` default is `ROUND_HALF_EVEN`, which would turn 0.025 into 0.02. The alternative (banker's rounding) is common in accounting; the code's choice of half-up matches ordinary retail receipts (inferred: no record or commit message states the reason).

- **Waiting on:** none.
- **Why:** nothing; this is an explanation of current behaviour. The check below and the suggestions show where it is inconsistent.
- **Decided:**
  1. Explanation scope: the coupon path from `Cart.total` through `apply_discount` and `_round_cents`, with one case traced. Judgement; the other paths were read only enough to show they don't touch the rounding.
- **Assumed:**
  1. Coupons are set by callers writing `cart.coupon = {"percent": ..., "minimum": ...}` directly. Basis: `shop/cart.py:9` is the only assignment and no code path sets it (`grep -ri coupon` over the repo found only `cart.py`). If a setter exists elsewhere, the validation story in Suggestions 3 changes.
- **Verified:**
  - V1: `python3 -m unittest -v` (repo root) → `Ran 4 tests … OK`, exit 0. The four tests cover parsing, `_round_cents` half-up at 2.345, and `apply_discount` rejecting 120; none exercises `Cart`.
  - V2: `python3 -c "from decimal import Decimal; from shop.cart import Cart; c=Cart(); c.add('pen', Decimal('3.33'), 3); c.coupon={'percent':15,'minimum':Decimal('5')}; print(repr(c.subtotal()), repr(c.total()))"` (repo root) → `Decimal('9.99') Decimal('8.49')`.
  - V3: `python3 -c "from decimal import Decimal; from shop.cart import Cart; from shop.pricing import format_price; c=Cart(); c.add('x', Decimal('0.99'), 1); c.coupon={'percent':50,'minimum':0}; print(repr(c.total())); d=Cart(); d.add('x', Decimal('0.05'), 1); d.coupon={'percent':50,'minimum':0}; print(repr(d.total())); e=Cart(); e.add('tea', Decimal('0.333'), 3); print(repr(e.total()), format_price(e.total())); f=Cart(); f.add('tea', 1.5, 1); f.total()"` (repo root) → `Decimal('0.50')`, `Decimal('0.03')`, `Decimal('0.999') $1.00`, then `TypeError: unsupported operand type(s) for +: 'decimal.Decimal' and 'float'`. The 0.99 case shows half-up on 0.495; 0.05 shows 0.025 going to 0.03.
- **Unchecked:** no test calls `Cart.total`; the no-coupon path's rounding is inconsistent with the coupon path (V3); line-level rounding never happens, so a sum of many fractional-cent prices is rounded once at the end. No run covered a `minimum` given as a float, a percent given as a float, or a coupon set through any other code (none found).
- **Suggestions:**
  1. Unrounded total without coupon: `shop/cart.py:29-33`: `total()` returns 0.999 when no coupon applies but 8.49 (cents) when one does, so callers comparing or storing `total()` see different precision. Smallest fix: return `_round_cents(subtotal)` at `cart.py:33` (or round the subtotal in `subtotal()`). (V3)
  2. Float prices crash: `shop/cart.py:27`: a `float` unit price (e.g. `add('tea', 1.5)`) raises `TypeError` in `total()`, not at `add()`, so the bad input surfaces far from its source. Smallest fix: reject non-`Decimal` in `Cart.add` (`cart.py:11`) with a `TypeError` naming the item. (V3)
  3. Unvalidated coupon: `shop/cart.py:9,31`: `coupon` is a free dict, so a bad `percent` (e.g. 120) passes silently until `total()` runs, and a missing `minimum` key raises `KeyError` there. Smallest fix: a `set_coupon(percent, minimum)` method that validates both up front and reuses `apply_discount`'s range check.
- **Reviewed:** not applicable; nothing changed.
