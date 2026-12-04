# bf-small-explain: b39, claude-sonnet-5-5, run 1

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.164, 10 turns, 6 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon only changes a cart's total when the subtotal reaches the coupon's minimum. The discounted amount is then rounded to cents, with halves rounded up.

The trace follows one cart with a single 10.50 mug and the coupon `{"percent": 15, "minimum": Decimal("10")}`.
T1 shop/cart.py:26-27: `subtotal()` sums `unit_price * quantity` over the items, starting from `Decimal(0)`. The mug gives 10.50, with no rounding.
T2 shop/cart.py:31: `total()` applies the coupon only if one is set and `subtotal >= coupon["minimum"]`. Here 10.50 >= 10, so it applies.
T3 shop/cart.py:32: it returns `apply_discount(subtotal, 15)`.
T4 shop/pricing.py:52-53: `apply_discount` rejects a percent outside 0 to 100 with `ValueError`. 15 passes.
T5 shop/pricing.py:54: it computes `10.50 * (100 - 15) / 100`, which is exactly 8.925, and passes that to `_round_cents`.
T6 shop/pricing.py:10-11: `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, so 8.925 becomes 8.93. Banker's rounding (`ROUND_HALF_EVEN`) would give 8.92.
T7 shop/cart.py:33: when there is no coupon, or the subtotal is below the minimum, `total()` returns the raw subtotal. In the same run, a minimum of 11 returned 10.50, and a bare 1.005 item returned 1.005.

The rounding rules come from two things in the repo. `Decimal` is used because CONTRIBUTING.md says "Money is always `Decimal`, never float", and the alternative, binary floats, cannot represent 8.925 exactly. Half-up is what customers expect from cents (2.345 gives 2.35), and tests/test_pricing.py:14-15 pins it. The rounding sits inside `apply_discount`, so a discounted price is always whole cents. No record gives the reason for choosing half-up over half-even, or for rounding once at the end instead of per item (searched: README.md, CONTRIBUTING.md, `git log` with 2 commits and no bodies).

Rounding happens only on the discount path, which is the gap behind the first suggestion below.

- **Done:** No changes made. The working tree is clean, and the scratch copy is in a temporary directory.
- **Read first:** shop/pricing.py:54, where the discount is computed and rounded once at the end.
- **Assumed:**
  1. Unit prices have at most 2 decimals: shop/pricing.py:14-15 only rounds on discount and on display, so a cart priced from a 3-decimal `parse_price` input would show unrounded totals. If that input is allowed, the first suggestion below applies directly.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/ut.txt 2>&1; echo "exit=$?"` → exit=0, 4 tests OK. This was the only check in the repo; it has no CI configuration.
  - V2: `python3 -I <scratch>/scripts/trace.py <scratch>/copy` (a `git archive HEAD` copy, script saved apart from it) → `with coupon: 8.93 $8.93`, `raw product: 8.925 half-even would give 8.92`, `below minimum: 10.50`, `no coupon unrounded: 1.005`, exit=0. The script:
    ```python
    import sys
    sys.path.insert(0, sys.argv[1])
    from decimal import Decimal, ROUND_HALF_EVEN
    from shop.cart import Cart
    from shop.pricing import format_price
    c = Cart(); c.add("mug", Decimal("10.50")); c.coupon = {"percent": 15, "minimum": Decimal("10")}
    print("with coupon:", c.total(), format_price(c.total()))
    print("raw product:", Decimal("10.50")*85/Decimal(100), "half-even would give", (Decimal("10.50")*85/Decimal(100)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN))
    c.coupon["minimum"] = Decimal("11"); print("below minimum:", c.total())
    d = Cart(); d.add("x", Decimal("1.005")); print("no coupon unrounded:", d.total())
    ```
- **Unchecked:** Running the tests in the working tree created `__pycache__` directories. I removed them, and `git status --porcelain` is empty again. Nothing exercised a float `percent`, a negative `minimum`, or a missing `minimum` key.
- **Suggestions:**
  1. Unrounded total without a coupon: shop/cart.py:33. A 1.005 item gives a total of 1.005, which is not a whole-cent amount, while discounted totals always are. It shows when `total()` is read directly, as in V2. `format_price` hides it only on display. Fix: round in `total()` for both paths.
  2. Missing coupon fields: shop/cart.py:31. A coupon dict without `"minimum"` or `"percent"` raises `KeyError` mid-checkout. Fix: validate when the coupon is set.
  3. Missing test: tests/test_pricing.py. Nothing covers `Cart.total()` or `apply_discount` with a real percent. Changing `ROUND_HALF_UP` to half-even would still pass the existing tests, because only 2.345 is tested through `_round_cents`. Fix: add a cart test for the 8.93 case above.
