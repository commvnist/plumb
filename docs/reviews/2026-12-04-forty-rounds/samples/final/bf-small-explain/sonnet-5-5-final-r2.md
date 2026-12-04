# bf-small-explain: final, claude-sonnet-5-5, run 2

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain
- Agents the session started: none
- Ended: exit 0; cost $0.132, 9 turns, 6 tool calls

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

I've finished tracing the coupon path and am writing up the explanation now.

A coupon changes the total only when the subtotal reaches its minimum, and the discounted amount is then rounded once to whole cents, with halves going up.

The trace follows one cart holding a single $4.69 item with a 50% coupon whose minimum is 0.

T1 shop/cart.py:11: `add("pen", Decimal("4.69"))` stores the item. The coupon is just a dict, `{"percent": 50, "minimum": Decimal("0")}`, set on `cart.coupon` (default `None` at shop/cart.py:9). Nothing validates it when it is set.
T2 shop/cart.py:26: `subtotal()` sums unit price × quantity from a `Decimal(0)` start, giving 4.69. This sum is not rounded.
T3 shop/cart.py:31: `total()` applies the coupon only if one is set and `subtotal >= coupon["minimum"]`. The comparison is inclusive, so a subtotal exactly at the minimum qualifies. With the minimum raised to 5, the same cart returns the raw 4.69 (the "below minimum" line of the run below).
T4 shop/pricing.py:21: `apply_discount(4.69, 50)` first rejects a percent outside 0–100 (shop/pricing.py:19–20). It then computes `4.69 * (100 - 50) / 100`, which is exactly 2.345.
T5 shop/pricing.py:10–11: `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, so 2.345 becomes 2.35. The cart total is 2.35.

The rounding comes from two choices. The first is `Decimal` instead of float: CONTRIBUTING.md:4 says "Money is always `Decimal`, never float". This keeps 2.345 exactly representable, so the tie is a real tie and not 2.34499….
The second is half-up instead of Python's default half-even. No record gives the reason (searched: README.md, CONTRIBUTING.md, `git log` for both commits, which have no body). Half-up matches the usual retail rule of rounding a half-cent up. On this case half-even would give 2.34, so the choice changes the result. tests/test_pricing.py:15 pins it with `2.345 → 2.35`.
Rounding happens once, after the discount and not on the subtotal, so the only rounding step is the discount. Only `apply_discount` and `format_price` round; `subtotal()` and the no-coupon path of `total()` don't.

- **Decided:**
  1. Traced case: a 50% coupon on $4.69 was chosen because it lands exactly on a rounding tie, so it shows the half-up rule. A case where half-up and half-even agree would not.
- **Assumed:**
  1. Coupon shape: the `{"percent", "minimum"}` dict is read from shop/cart.py:31–32 only. No code in the repository sets `cart.coupon`, so a caller elsewhere could use a different shape, and this trace would not apply to it.
- **Verified:**
  - V1: `python3 -I /tmp/trace.py "$PWD" > /tmp/out.txt 2>&1; echo "exit=$?"` → exit=0. It printed `subtotal 4.69 total 2.35`, `half-even would give 2.34` and `below minimum total 4.69`. The script is /tmp/trace.py, outside the repository. It is the cart, coupon and half-even check described above.
  - V2: `python3 -m unittest > /tmp/ut.txt 2>&1; echo "exit=$?"` → exit=0, 4 tests OK. It left untracked `__pycache__` directories, which I removed; `git status --porcelain` is empty.
- **Unchecked:**
  - The check in step 6 needs a file outside the repository (/tmp/trace.py). It is not a single pasteable command from the repository root, so a reader cannot rerun it as written.
  - A float price or a non-`Decimal` minimum was not run.
- **Suggestions:**
  1. Percent of 0 or 100 and a negative subtotal: shop/cart.py:31: a coupon can be set with any percent, and an out-of-range value only fails later, inside `total()` (shop/pricing.py:19–20), far from where it was set (traced from shop/cart.py:31 to shop/pricing.py:20). Validate when assigning the coupon.
  2. Half-up has no recorded reason: shop/pricing.py:11: the rounding mode is untested against the cart, so a future switch of the mode would only be caught by tests/test_pricing.py:15 (traced). Record the reason in CONTRIBUTING.md, and add a cart-level test of the 4.69 / 50% case.
  3. Unrounded subtotal: shop/cart.py:27: a price with more than two decimals gives an unrounded subtotal when no coupon applies (traced from shop/cart.py:33). Round it, or reject such prices at `parse_price`.
