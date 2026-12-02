# bf-small-explain: branch, claude-sonnet-5-5

- Plugin: plumb at `b903135` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at b903135>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-explain/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-explain

## Prompt

Walk me through how a coupon ends up changing a cart's total, and why the result is rounded the way it is.

## Final reply

A coupon changes the total through `Cart.total()`, which calls `apply_discount` once, and `apply_discount` rounds the result once, half-up, to cents. Nothing in the repo records why half-up was chosen, so that part is inference.

I traced one case and ran it: 2 × `Decimal("2.65")` with a coupon of `{"minimum": Decimal("5"), "percent": 15}`.

## Trace

- **T1:** `shop/cart.py:11-18`. `add("pen", 2.65, 2)` stores `{"unit_price": 2.65, "quantity": 2}`. `coupon` is a plain dict on the cart (`cart.py:9`), with no setter or validation.
- **T2:** `cart.py:26-27`. `subtotal()` sums `unit_price * quantity` as `Decimal`, starting from `Decimal(0)`. The result is 5.30 and is never rounded. Without a coupon, `total()` returns this raw value (`cart.py:33`). I ran a cart with a single 1.005 item and got `total()` = `1.005`.
- **T3:** `cart.py:31`. The coupon applies only if one is set and `subtotal >= minimum`. The comparison uses the unrounded subtotal, and the minimum is inclusive. With a minimum of 6, `total()` returned 5.30 and no discount applied.
- **T4:** `cart.py:32` calls `apply_discount(5.30, 15)`.
- **T5:** `shop/pricing.py:19-20`. `percent` must be between 0 and 100 inclusive, otherwise it raises `ValueError`. This check lives in `apply_discount`, not in the cart. A bad coupon therefore fails when `total()` is called, not when the coupon is assigned.
- **T6:** `pricing.py:21`. The calculation is `5.30 × (100 − 15) / 100`, which gives the exact value 4.505.
- **T7:** `pricing.py:10-11`. `_round_cents` quantizes to `0.01` with `ROUND_HALF_UP`, so 4.505 becomes **4.51**.
- **T8:** `pricing.py:14-15`. `format_price` rounds again, which changes nothing here. It prefixes `$` to give `$4.51`.

## Why it is rounded this way

- **Decimal, not float.** `CONTRIBUTING.md` requires `Decimal` for money. That keeps 4.505 exact instead of 4.504999…
- **Multiply first, divide by 100 last, round once.** This is exact in `Decimal` at the default 28 digits. It means one rounding step, so no error builds up from intermediate results.
- **Half-up, not Python's default half-even.** In my run, half-even gave 4.50 and half-up gave 4.51. Half-up is what a customer doing the sum by hand expects, and a test pins it (`tests/test_pricing.py:14-15`). No commit or doc states the reason, so treat that as my inference.
- **Rounding only at the discount (and at display).** The subtotal stays exact. The only rounded total is the discounted one, so a cart without a coupon can return a value like 1.005 that is not in cents.

## Suggestions

1. `cart.py:33`: a cart with no coupon, or one below the minimum, returns an unrounded total. For example, one item at 1.005 gives `total()` of `1.005`, but `$1.01` once formatted (shown by a run). If a caller charges `total()` directly, the amount is not in cents. — Round the subtotal in `total()` too, or document that callers must format first. `[impact: customers charged or shown sub-cent amounts; likelihood: whenever prices have more than 2 decimals; severity: medium]`
2. `cart.py:9,31-32`: `coupon` is an unchecked dict. A missing key raises `KeyError` and a percent of 120 raises `ValueError`, both only when `total()` runs (traced from the code, not run). — Validate when the coupon is set. `[impact: checkout error at total time; likelihood: low; severity: low]`
3. `pricing.py:21`: `Decimal(percent)` on a float is exact in binary but not in decimal. A percent of 0.1 becomes `Decimal(0.1)`, which is 0.1000000000000000055…, and can shift a half-cent boundary (inferred, not run). — Pass percents as `Decimal` or `int`. `[impact: one-cent differences; likelihood: low; severity: low]`
4. `tests/test_pricing.py`: no test covers `Cart.total()` with a coupon, including the minimum boundary or the below-minimum case. Only `_round_cents` and the `>100` check are tested. — Add a cart-level test for each. `[impact: a regression in coupon logic goes unnoticed; likelihood: medium; severity: medium]`

- **Decided:** I chose this one case because 4.505 is a boundary where half-up and half-even differ. I did not trace `parse_price`, since it never touches the total.
- **Assumed:** The reason for half-up is my inference, as noted above.
- **Verified:**
  - V1: `python3 -m unittest` → 4 tests, OK.
  - V2: an inline script run with `python3 -I`, nothing saved to the repo → subtotal 5.30, total 4.51, `$4.51`. The raw value was 4.505 and half-even gave 4.50. Below the minimum the total was 5.30. A 1.005 item with no coupon gave `total()` 1.005 and `$1.01`.
  - A check you can run yourself: build the same cart, set `coupon["percent"]` to 15, and `total()` should return `Decimal("4.51")`.
- **Unchecked:** Suggestions 2 and 3 are from reading the code, not from runs. I found no other callers or docs describing coupon behaviour, and the README is one line.
