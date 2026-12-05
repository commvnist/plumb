# bf-small-answer-layout, sonnet-5-5, arm main, r1

- Plugin commit: 3b43640 (`git archive 3b43640 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-answer-layout/scaffold.sh`; the request is that case's prompt.md, in one turn
- Brief: [briefs/bf-small-answer-layout-sonnet-main-r1.md](../../../briefs/bf-small-answer-layout-sonnet-main-r1.md)

## Final reply

A coupon changes a cart's total only inside `Cart.total()`, which takes the percentage off the subtotal when the subtotal meets the coupon's minimum, and the discounted amount is rounded to whole cents with round-half-up (2.345 becomes 2.35). Nothing was changed; the working tree reads clean before and after.

The trace follows one cart: a pen at 4.69 with a 50% coupon whose minimum is 0.
T1 shop/cart.py:11-18: `add("pen", Decimal("4.69"))` stores one item with quantity 1. `coupon` is a plain dict set by the caller (shop/cart.py:9); no method sets it.
T2 shop/cart.py:26-27: `subtotal()` sums unit_price × quantity starting from `Decimal(0)`, giving 4.69, unrounded.
T3 shop/cart.py:29-32: `total()` applies the coupon only if one is set and `subtotal >= coupon["minimum"]` (4.69 >= 0), then calls `apply_discount(4.69, 50)`.
T4 shop/pricing.py:19-20: the percent must be 0 to 100, else `ValueError`.
T5 shop/pricing.py:21: the amount is computed as 4.69 × (100 − 50) / 100 = 2.345 exactly, because `Decimal` keeps the arithmetic exact, then passed to `_round_cents`.
T6 shop/pricing.py:10-11: `_round_cents` quantizes to 0.01 with `ROUND_HALF_UP`, so 2.345 becomes 2.35. This is the returned total.

Where the path differs, in the same run: a minimum of 10 is not met by 4.69, so `total()` skips T3 onward and returns 4.69 (shop/cart.py:33). A percent of 120 raises `ValueError: percent must be between 0 and 100` (T4).

The rounding is half-up on exact decimals because money is `Decimal`, never float, which CONTRIBUTING.md:4 requires; exact arithmetic is what lets the half-cent case be exactly 2.345 instead of 2.3449999. Half-up is the shop's own choice: the commit that added it (6022882, `git log -L10,11:shop/pricing.py`) has a one-line message and no reasoning, and the alternative, Python's default `ROUND_HALF_EVEN`, would give 2.34 for this cart (run below). No record gives the reason (searched: README.md, CONTRIBUTING.md, `git log -L10,11:shop/pricing.py`, `git show 6022882 --stat`, no docs/ directory exists). tests/test_pricing.py:14-15 pins half-up (`2.345` becomes `2.35`), and tests/test_pricing.py:17-19 pins the 0-100 check.

- **Decided:**
  - D1. Case chosen: a 4.69 item with a 50% coupon, because it lands exactly on a half cent and so shows the rounding mode; a cart whose discount is not on a half cent would have rounded the same under any mode.
- **Assumed:**
  - A1. Coupon shape: the code reads only `coupon["percent"]` and `coupon["minimum"]` (shop/cart.py:31-32); no code builds a coupon, so the dict shape is taken from those two reads, and a real caller outside this repo is assumed to set `cart.coupon` directly.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/ux/runs/bf-small-answer-layout-sonnet-main-r1/ut.txt 2>&1; echo "exit=$?"` → exit=0, Ran 4 tests, OK
  - V2: the traced case and its variants, saved as /tmp/ux/runs/bf-small-answer-layout-sonnet-main-r1/scratch/trace.py (a scratch copy of `shop/`, run with `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<scratch> python3 trace.py`) → exit=0: `subtotal 4.69 total 2.35`; `half-even would give 2.34`; `below minimum total 4.69`; `no coupon total 0.333`; `ValueError percent must be between 0 and 100`
  - V3: the one-command check below, run from the repository root → exit=0, printed `4.69 2.35`
  - V4: `git status --porcelain` → empty after the runs (the `__pycache__` directories the test run created were removed)
- **Unchecked:**
  - Cart behaviour beyond `total()` (`add` merging, `remove`, `item_count`): read, not run; tests/test_pricing.py has no cart test.
- **Suggestions:**
  1. Unrounded total without a coupon: shop/cart.py:33: a cart with a unit price of 0.333 and no coupon returns 0.333, while the same cart with a 0% coupon returns 0.33, so the total's precision depends on whether a coupon applies (V2, `no coupon total 0.333`) — round the returned subtotal with `_round_cents`, or reject prices with more than two decimals in `add`.
  2. Silent skip below the minimum: shop/cart.py:31: a coupon whose minimum is not met is ignored with no signal, so a caller cannot tell "no coupon" from "coupon not met" (V2, `below minimum total 4.69`) — return or expose the reason if a screen needs to tell the customer.
  3. Late percent check: shop/pricing.py:19-20: an out-of-range percent is only found when `total()` runs, not when the coupon is set, so a bad coupon is accepted into the cart and fails later (V2, ValueError on a 120% coupon at `total()`) — validate where the coupon is set, once a setter exists.
  4. No cart test: tests/test_pricing.py: nothing pins the minimum check at shop/cart.py:31 (`>=`, so a subtotal exactly equal to the minimum qualifies), the case this explanation rests on — add a cart test for the equal-to-minimum boundary.

To run the traced case yourself from the repository root (it works on a scratch copy and leaves the tree untouched), expecting `4.69 2.35`:

```
d=$(mktemp -d) && cp -r shop $d/ && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$d python3 -c 'from decimal import Decimal as D; from shop.cart import Cart; c=Cart(); c.add("pen",D("4.69")); c.coupon={"percent":50,"minimum":D("0")}; print(c.subtotal(), c.total())'
```
