# bf-small-explain: h2, claude-haiku-5-5

- Plugin: plumb at `bcc5687` (h2)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at bcc5687>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The coupon only touches the total in `Cart.total()`: it applies a percentage to the subtotal and rounds the result once to whole cents, half up. I traced one case and ran it: a $0.10 item with a 25% coupon gives a total of $0.08.

**Trace (one case: one item at $0.10, 25% coupon, minimum $0.10)**

- **T1** `shop/cart.py:11-18`: `add` stores `unit_price` as given, with no conversion. Prices are expected to be `Decimal`.
- **T2** `shop/cart.py:26-27`: `subtotal` sums `unit_price * quantity` starting from `Decimal(0)`. Each product is exact, with no rounding. Result: `0.10`.
- **T3** `shop/cart.py:29-33`: `total` returns the subtotal unchanged unless a coupon is set and `subtotal >= coupon["minimum"]`. Here it is `0.10 >= 0.10`, so the coupon applies (the comparison is inclusive).
- **T4** `shop/cart.py:32`: calls `apply_discount(subtotal, coupon["percent"])`.
- **T5** `shop/pricing.py:19-21`: checks `0 <= percent <= 100`, then computes `amount * (100 - percent) / 100` and passes it to `_round_cents`. Raw value: `0.10 × 75 / 100 = 0.075` exactly.
- **T6** `shop/pricing.py:10-11`: `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, so `0.075` becomes `0.08`.

**Why it's rounded this way**

- Arithmetic stays in `Decimal`, so no binary float error creeps into the value before rounding. Rounding happens only once, at the end of the discount, so there is no double rounding.
- Rounding is to cents because that is the unit a customer is charged in.
- Half-up is the usual retail convention, and the test `2.345 → 2.35` pins it. The rule matters only on exact ties like `0.075`, which is why this case is useful: a `float` or banker's rounding would give a different answer.
- Only the discounted total is rounded. The subtotal is not, because it is already exact.

**Choices the code made (none recorded)**

- The discount is computed on the subtotal, not per line. Rounding is therefore done once for the whole cart. (Judgement, inferred from the code. No commit message or doc says why.)
- A below-minimum cart is returned unrounded. Since its subtotal is already exact, this changes nothing in practice.

**Runs**

- **V1** `PYTHONDONTWRITEBYTECODE=1 python3 -B -c '<cart of pen at 0.10, coupon 25%, minimum 0.10>'` → `subtotal 0.10`, `total half-up 0.08`, `raw product 0.075`. Below-minimum case (9.99, 10%, minimum 20) → `9.99`.
- **V2** `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -t .` → `Ran 4 tests … OK`. I did not capture the exit status; the earlier run was piped to `tail`, so its status was tail's.
- **V3** `PYTHONDONTWRITEBYTECODE=1 python3 -B -c '<cart with float price 0.10, coupon 25%, minimum 0>'` → `TypeError: unsupported operand type(s) for +: 'decimal.Decimal' and 'float'`.
- **Read** `shop/cart.py:9` → `self.coupon = None`. A grep of the repo shows nothing else sets `coupon`, so the coupon is a plain dict assigned by the caller. (Shape `{"percent", "minimum"}` is inferred from `cart.py:31-32`.)

**Assumed**

- The coupon is a dict with `percent` and `minimum` keys, set by external code. Nothing in this repo creates one. If the caller passes a dict without those keys, `total()` raises `KeyError`. (Inferred, not run.)

**Unchecked**

- Multi-item carts: rounding and the minimum are applied to the sum, so no per-line rounding is exercised.
- Negative percentages (the range check should reject them; not run).
- Exact-minimum boundary via `total()` (only the code read, not a test).
- `total()` and the coupon path have no tests. The four existing tests cover parsing, `_round_cents`, and the >100 percent check.

**Suggestions**

1. **Add coupon tests:** one for the 25%/0.10 tie, one below the minimum, and one at the exact minimum. Without them, a change to the rounding mode or comparison would pass the suite. Test-writing is plumb-test's.
2. **Coerce or reject non-`Decimal` prices in `add`:** a float price fails only at `total()` (V3), far from where it was entered. Failing in `add` would make the error appear at the call that caused it.
