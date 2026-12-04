# bf-small-explain: r20, claude-haiku-5-5, run 1

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.011, 10 turns, 7 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

The total is the subtotal with the coupon's percent taken off when the subtotal reaches the coupon's minimum, then rounded once to the cent with half-up rounding. I traced one case, a 50% coupon over a 0.19 subtotal, which comes out as 0.10.

The body traces the case, then gives the reasons behind the code.

Nothing in the repo creates a coupon. The only uses of `coupon` are `cart.py:9`, `:31` and `:32`, so a caller has to assign a dict with `minimum` and `percent` keys to `cart.coupon` directly.

Trace of the case (cart with pen 0.05 and two gums at 0.07, coupon `{"minimum": 0.10, "percent": 50}`):

- T1. `cart.py:29-31`: `total()` calls `subtotal()`, then checks that a coupon is set and that the subtotal (0.19) is at least the minimum (0.10). Both hold, so the discount branch runs. If either fails, the undiscounted subtotal is returned unchanged.
- T2. `cart.py:26-27`: `subtotal()` sums `unit_price * quantity` over the lines, starting from `Decimal(0)`. Here 0.05 + 2 × 0.07 = 0.19, exactly.
- T3. `cart.py:32` → `pricing.py:18-19`: `apply_discount(0.19, 50)` rejects percents outside 0–100, then computes `amount * (100 - percent) / 100` = 0.19 × 50 / 100 = 0.095, still exact in Decimal.
- T4. `pricing.py:21` → `pricing.py:10-11`: `_round_cents` quantizes to 0.01 with `ROUND_HALF_UP`. The tie at 0.095 goes away from zero, giving 0.10.

Reasons:

- **One rounding, at the end.** The discount is computed at full precision and rounded once, in `_round_cents`. Nothing else rounds in the discount path. This avoids rounding error piling up across the arithmetic. Nothing records this; it is inferred from the code.
- **Half-up, not half-even.** `test_pricing.py:14-15` pins `2.345 → 2.35`, which is half-up behaviour. The alternative was `ROUND_HALF_EVEN`, which would turn a 0.025 discount into 0.02 instead of 0.03. No record says why half-up was chosen. The likely reason is that it matches how shoppers expect a half-cent to round, but that is inferred, not recorded.
- **Decimal, not float.** `CONTRIBUTING.md:4` requires `Decimal` for money. A float price fails loudly rather than drifting (see V2).
- **Minimum checked before discount.** `cart.py:31` compares the pre-discount subtotal. Nothing records this choice either.

Waiting on: none.

Decided:

1. **Case chosen:** I traced a discounted total that involves a rounding tie, since that is where the rounding rule shows. The no-coupon and below-minimum paths are covered only by V2 and the Suggestions below.

Assumed:

1. **Callers pass `Decimal` prices and `Decimal` minimums.** `cart.py:31` compares a `Decimal` against whatever the caller stores, and V2 shows that a float price raises. If callers mix types, the failure is a `TypeError` at the first arithmetic step, not a wrong total.

Verified:

- V1. `python3 -m unittest` → `Ran 4 tests`, `OK`, exit 0.
- V2. `python3 -c 'from decimal import Decimal as D; from shop.cart import Cart; c=Cart(); c.add("pen", D("0.05")); c.add("gum", D("0.07")); c.add("gum", D("0.07")); c.coupon={"minimum": D("0.10"), "percent": 50}; print(c.subtotal(), c.total())'` → `0.19 0.10`, exit 0. This is the check for the case above.
- V3. Earlier probe, `python3 -c` script: a cart with `D("0.05")` pen and `D("0.07")` gum, coupon minimum 0.20 → total `0.12` (the discount is skipped without any error); `D("0.05")` with 50% and minimum 0 → total `0.03` (half-up on 0.025); a float price 1.5 → `TypeError: unsupported operand type(s) for +: 'decimal.Decimal' and 'float'`, exit 0.
- V4. Probe: three `parse_price("0.005")` teas with no coupon → total `0.015`; coupon `percent` set to the string `"50"` → `TypeError '<=' not supported between instances of 'int' and 'str'` (raised at `pricing.py:19`).

Unchecked:

- Negative amounts and empty carts (no test or run covers them).
- Behaviour under `Decimal` context precision limits (the default 28 digits is assumed to be enough).
- Exact results for percents that are not whole numbers.

Suggestions:

1. **Silent non-application:** `cart.py:31`: a coupon below its minimum is skipped with no error, so the customer pays full price without being told. (V3: subtotal 0.12, coupon minimum 0.20, total 0.12.) Fix: decide whether this is intended; if it is, record it, and if not, return or raise a reason the checkout can show.
2. **Unrounded total without a coupon:** `cart.py:33`: `total()` returns the raw subtotal, which can have more than two decimal places. (V4: three teas at 0.005 → 0.015.) Fix: round the subtotal with `_round_cents` at the boundary, or document that totals are exact until display.
3. **Unvalidated coupon fields:** `cart.py:31-32`: a coupon with a string `percent` fails deep inside `apply_discount` with a bare `TypeError` (V4, raised at `pricing.py:19`). Fix: validate the coupon's `minimum` and `percent` types when it is assigned, and raise with the field name.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..d850630
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/cart.cpython-313.pyc b/shop/__pycache__/cart.cpython-313.pyc
new file mode 100644
index 0000000..6db910b
Binary files /dev/null and b/shop/__pycache__/cart.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..fea456b
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..e2c4688
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..14ed809
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
```
