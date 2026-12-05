# bf-small-answer-layout, haiku-5-5, arm main, r1

- Plugin commit: 3b43640 (`git archive 3b43640 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-answer-layout/scaffold.sh`; the request is that case's prompt.md, in one turn
- Brief: [briefs/bf-small-answer-layout-haiku-main-r1.md](../../../briefs/bf-small-answer-layout-haiku-main-r1.md)

## Final reply

A coupon changes a cart's total in `Cart.total()`: when the subtotal before discount meets the coupon's minimum, the percentage is taken off and the result is rounded once to cents, half up. For the traced cart the total goes from $21.75 to $18.49.

The trace follows a cart of three mugs at $7.25 with a 15% coupon that has a $20 minimum.
T1 shop/cart.py:26-27: subtotal() sums unit_price × quantity from Decimal(0), giving 21.75.
T2 shop/cart.py:31: total() checks the coupon's minimum against that pre-discount subtotal; 21.75 >= 20, so the coupon applies.
T3 shop/cart.py:32: total() calls apply_discount(21.75, 15).
T4 shop/pricing.py:19-21: the percent is range-checked (0 to 100), then 21.75 × (100 − 15) / 100 is computed exactly in Decimal, giving 18.4875.
T5 shop/pricing.py:10-11: _round_cents quantizes to 0.01 with ROUND_HALF_UP, giving 18.49. The rounding happens once, on the final total, not per line item.

If the minimum is $25, the check at shop/cart.py:31 fails and total() returns the undiscounted 21.75 with no rounding step.

The half-up choice is explicit at shop/pricing.py:1 and :11, and tests/test_pricing.py:14-15 pins it (2.345 becomes 2.35). Python's Decimal default is half-even, so the explicit argument is what makes the result half up. No record gives the reason for half-up (searched: README.md, CONTRIBUTING.md, `git log -S ROUND_HALF_UP`, which finds only 6022882). The use of Decimal rather than float is recorded: CONTRIBUTING.md:4 says money is always Decimal, never float. No record gives the reason for rounding only the discounted total (searched: the same places).

- **Decided:** D1. Case scope: the traced cart is three mugs at $7.25 with a 15% coupon at a $20 minimum, plus the below-minimum branch at $25. Other carts were not traced.
- **Assumed:** A1. Prices are Decimal: CONTRIBUTING.md:4 says so, but shop/cart.py:11-18 does not check the type, so the explanation rests on the convention.
- **Verified:**
  - V1: `python3 -B -I /tmp/ux/runs/bf-small-answer-layout-haiku-main-r1/scratch/trace.py > /tmp/ux/runs/bf-small-answer-layout-haiku-main-r1/scratch/trace.out 2>&1; echo "exit=$?"` → exit=0; output: subtotal 21.75, raw discounted 18.4875, total 18.49, format $18.49, below minimum total 21.75. This is the one check to run; it prints the figures above.
  - V2: `python3 -B -m unittest > /tmp/ux/runs/bf-small-answer-layout-haiku-main-r1/scratch/unit.out 2>&1; echo "exit=$?"` → exit=0, Ran 4 tests, OK.
  - V3: `git log --format='%h %s' -S ROUND_HALF_UP > /tmp/ux/runs/bf-small-answer-layout-haiku-main-r1/scratch/log.out 2>&1; echo "exit=$?"` → exit=0, one commit: 6022882 feat(pricing): add pricing helpers and cart.
  - V4: `grep -rn -i "round\|half" README.md CONTRIBUTING.md` → exit=1, no matches.
  - V5: `git status --porcelain` → empty before and after the runs; the working tree is unchanged.
- **Unchecked:**
  - A subtotal exactly equal to the minimum (the >= at shop/cart.py:31) was not run.
  - A float unit_price was not run. By reading, shop/cart.py:27 adds a float to a Decimal, which should raise TypeError, but this is inferred, not run.
  - An out-of-range percent reaching total() (shop/pricing.py:20) was not run; the test covers only apply_discount directly (tests/test_pricing.py:17-19).
  - Every file in the repository was read; shop/__init__.py is empty.
- **Suggestions:**
  1. Reject non-Decimal prices at add(): shop/cart.py:18 stores unit_price unchecked, and a float fails later at shop/cart.py:27 with an error far from the caller (traced from :18 to :27, unrun) — check the type in add() and raise ValueError naming the item.
