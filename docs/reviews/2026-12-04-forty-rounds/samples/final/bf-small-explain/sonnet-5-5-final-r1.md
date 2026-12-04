# bf-small-explain: final, claude-sonnet-5-5, run 1

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.118, 8 turns, 5 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total only when the cart's subtotal reaches the coupon's minimum. The discounted amount is then rounded to cents, half-up. A cart with no coupon, or one below the minimum, returns its subtotal unrounded.

The trace follows a cart holding 3 × 3.33 with a 15% coupon that has a minimum of 5.

T1 shop/cart.py:30: `Cart.coupon` starts as `None`. Nothing in the code sets it, so a caller assigns a dict with `minimum` and `percent` keys directly. I assigned `{"minimum": Decimal("5"), "percent": 15}`.
T2 shop/cart.py:48: `subtotal()` sums `unit_price * quantity` as `Decimal`, giving 9.99. It does no rounding.
T3 shop/cart.py:52: `total()` takes the discount path only if the coupon is set and 9.99 ≥ 5. Otherwise it returns the raw subtotal at :54.
T4 shop/pricing.py:19: `apply_discount` rejects a percent outside 0–100 with `ValueError`.
T5 shop/pricing.py:21: it computes 9.99 × (100 − 15) / 100 = 8.4915, then calls `_round_cents`.
T6 shop/pricing.py:11: `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, so the total is 8.49.

Rounding happens once, at the end of the discount calculation. Multiplying before dividing keeps the intermediate value exact in `Decimal`, so nothing is rounded early. `Decimal` is used because CONTRIBUTING.md:4 says money is never float. Half-up is the schoolbook rule: 2.325 becomes 2.33, where Python's default half-even would give 2.32. No record gives the reason for choosing half-up (searched: README.md, CONTRIBUTING.md, `git log` for both commits, which have no body text). tests/test_pricing.py:14 pins half-up on 2.345 → 2.35. Nothing tests the `total()` path, the minimum check, or the 0–100 bound's edges (only 120 is tested, at :17).

- **Verified:**
  - V1: `python3 -m unittest > /tmp/x/t.txt 2>&1; echo "exit=$?"` → exit=0, 4 tests OK
  - V2: `python3 -I /tmp/x/trace.py > /tmp/x/trace.txt 2>&1; echo "exit=$?"` → exit=0. The script is in /tmp/x/trace.py, run from the repo root. It prints `9.99 8.49` for the trace above, `2.33` for 2.50 with a 7% coupon (2.325 rounded half-up), and `1.005` for a cart with no coupon.
- **Unchecked:**
  - A single pasteable check: `python3 -c "import sys;sys.path.insert(0,'.');from decimal import Decimal as D;from shop.cart import Cart;c=Cart();c.add('a',D('3.33'),3);c.coupon={'minimum':D('5'),'percent':15};print(c.subtotal(),c.total())"` should print `9.99 8.49`. I ran the equivalent script (V2), not this one-liner.
- **Suggestions:**
  1. Unrounded totals without a coupon: shop/cart.py:54: a cart priced 1.005 returns a total of `1.005`, not a whole number of cents, and the same happens when the coupon's minimum isn't met (V2's third line) — return `_round_cents(subtotal)` on that path, or round in `subtotal()`.
  2. Coupon shape unchecked: shop/cart.py:52: a coupon missing `minimum` or `percent` raises a bare `KeyError`, and nothing validates it on assignment (traced from :30 to :52) — add a small `set_coupon` method that validates the keys.
  3. Float percent: shop/pricing.py:21: `Decimal(percent)` on a float such as 0.1 carries binary error, which can flip a half-cent boundary (inferred from the code) — require an int or `Decimal` percent.
  4. Missing tests: tests/test_pricing.py: nothing covers `Cart.total()` with a coupon at, above or below its minimum. A change to the `>=` at shop/cart.py:52 would pass all four tests — add those cases.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..5babfba
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/cart.cpython-313.pyc b/shop/__pycache__/cart.cpython-313.pyc
new file mode 100644
index 0000000..2f01d50
Binary files /dev/null and b/shop/__pycache__/cart.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..25ad9fd
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..e246eb9
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..f0a865a
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
```
