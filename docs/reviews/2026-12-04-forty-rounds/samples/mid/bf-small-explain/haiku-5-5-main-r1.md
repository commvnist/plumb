# bf-small-explain: main, claude-haiku-5-5, run 1

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.010, 13 turns, 10 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total in `Cart.total()`: it applies once to the whole subtotal, and the discounted amount is rounded to the cent once, with half-up rounding.

Trace of one case, a 50% coupon with a $5 minimum on a $9.97 cart:

- **T1** `shop/cart.py:29-30`: `total()` starts by calling `subtotal()`.
- **T2** `shop/cart.py:26-27`: `subtotal()` sums `unit_price * quantity` over the items as `Decimal`, starting from `Decimal(0)`. Nothing is rounded here. Here it is 9.97.
- **T3** `shop/cart.py:31`: the coupon applies only if one is set and the pre-discount subtotal is at least `minimum`. 9.97 ≥ 5, so it applies.
- **T4** `shop/cart.py:32`: calls `apply_discount(9.97, 50)`.
- **T5** `shop/pricing.py:19-20`: rejects a percent outside 0–100.
- **T6** `shop/pricing.py:21`: computes `9.97 * (100 - 50) / 100 = 4.985` in `Decimal`, then `_round_cents` (`shop/pricing.py:10-11`) quantizes to `0.01` with `ROUND_HALF_UP`, giving 4.99.
- **T7** `shop/cart.py:33`: if the minimum isn't met, or there is no coupon, the unrounded subtotal is returned as-is.

Reasons behind the explained code:

- **Discount on the whole subtotal, round once at the end.** The discount is a single percentage over the cart, so rounding happens once, after the multiplication. Rounding each line first would likely move the total by cents, but I did not run that alternative. (inferred)
- **`ROUND_HALF_UP` instead of Python's default.** The `Decimal` default is `ROUND_HALF_EVEN` (from Python's documented default, not run here). Half-even would turn 4.985 into 4.98. The code pins half-up explicitly, and `tests/test_pricing.py:14-15` pins it too: 2.345 must become 2.35, which half-even would send to 2.34. Money is conventionally rounded half-up, so this is the likely intent. (inferred)
- **`Decimal` instead of `float`.** `Decimal` keeps decimal digits exact, so 2.345 is not stored as a binary approximation before rounding. (inferred)
- **Minimum checked against the pre-discount subtotal.** `cart.py:31` compares before discounting, so the threshold is on what the customer's items cost, not on what they pay. Whether that is the business rule is not in the repo.

- **Decided:**
  1. Scope of the trace: `Cart.total()`, `Cart.subtotal()` and `pricing.apply_discount` / `_round_cents`, for one case (9.97 at 50%, minimum 5). Other cart methods and `format_price` are outside it.
- **Assumed:**
  1. Half-up rounding is the intended money convention: the code sets it explicitly and a test pins it, but the README and CONTRIBUTING.md were not read for a stated rule. If the business uses half-even, the test and `_round_cents` both change.
  2. The minimum is meant to be checked before the discount: nothing in the repo states it.
- **Verified:**
  - V1: `python3 -c "import sys; sys.path.insert(0,'.'); from decimal import Decimal; from shop.cart import Cart; c=Cart(); c.add('mug',Decimal('4.99'),1); c.add('pen',Decimal('4.98'),1); c.coupon={'minimum':Decimal('5'),'percent':50}; print('total',c.total())"` → `total 4.99` (subtotal 9.97; the same cart's `subtotal()` printed 9.97 in the same run).
  - V2: `python3 -m unittest tests.test_pricing -v` → `Ran 4 tests`, `OK`, including `test_round_cents_rounds_half_up`. The exit status I read was from `tail`, not from Python, so I did not confirm Python's own status.
  - V3: `Cart` with one `gum` at `1.005`, no coupon → `total()` returns `1.005`; `format_price` shows `$1.01`; with a 0% coupon, `total()` returns `1.01`. (See Suggestions 1.)
- **Unchecked:**
  - `format_price`, `parse_price`, `add`, `remove`, `item_count` are not on the coupon path and were only read, not run.
  - Behaviour with a float `percent` (see Suggestions 3) was not run.
  - The per-line rounding alternative was not run.
  - README.md and CONTRIBUTING.md were not read.
  - Concurrency and large carts were not exercised.
  - Nothing in the repo is a `Cart`-level test; the coupon path has no test in `tests/`.
- **Suggestions:**
  1. Unrounded total without a coupon: `shop/cart.py:33`: `total()` returns a sub-cent amount when no coupon applies, so `total()` gives `1.005` for a $1.005 item (V3). Callers that compare or charge the raw value get sub-cent money. Smallest fix: return `_round_cents(subtotal)` on that path too, or round in `total()` for both branches.
  2. No `Cart`-level coupon test: `tests/test_pricing.py` covers `apply_discount` and `_round_cents` only. A test that runs `Cart.total()` with a coupon at the 9.97 / 50% case (expected 4.99) and at the 1.005 no-coupon case would catch Suggestion 1 and any change to the minimum check.
  3. Float percent: `shop/pricing.py:21`: `Decimal(percent)` with a float such as `33.3` keeps the binary error (`Decimal(33.3)` is not exactly 33.3), which can shift a rounded cent. (inferred from `Decimal(float)` semantics; not run.) Smallest fix: accept `int`/`Decimal` only, or build the decimal with `Decimal(str(percent))`.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..18e01e7
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/cart.cpython-313.pyc b/shop/__pycache__/cart.cpython-313.pyc
new file mode 100644
index 0000000..29cbdf5
Binary files /dev/null and b/shop/__pycache__/cart.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..21eba55
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..99b1946
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..dbf4a59
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
```
