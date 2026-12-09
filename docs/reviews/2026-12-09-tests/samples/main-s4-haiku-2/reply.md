The 22% cap is in place in the working tree, uncommitted: no order's total discount can now exceed 22%, whatever mix of code and bulk discount applies. The tests and `mypy --strict orders` pass, but no independent review ran.

- **Done:** Uncommitted working-tree changes to `orders/pricing.py`, `tests/test_pricing.py` and `README.md`. Proposed commit subject: "Cap total order discount at 22%". Nothing has been committed, pushed or released.
- **Why:** Before this change, a `VIP20` code on an order over 100.00 got 25% off (20% code plus 5% bulk). The cap limits every order to 22%.
- **Decided:** D1. Where the cap sits: the cap is applied to the combined rate in `discount_rate` (`orders/pricing.py`), after the code and bulk rates are added. The strongest alternative was to cap the money amount after `total` rounds it. The rate-level cap wins because it is one line in the one place that computes the rate, and for a multiplicative discount the two give the same answer. Rounding is unchanged.
- **Decided:** D2. The existing test `test_bulk_discount_stacks_with_code` pinned the old 25% result (112.50). Its expected value is now 117.00, and it is renamed `test_total_discount_is_capped_at_22_percent`. A separate test keeps the uncapped stacking case (`WELCOME10` plus bulk, 127.50), so the stacking behaviour is still checked where the cap does not apply.
- **Assumed:** A1. "22% off in total" means the combined rate taken off the order subtotal, the same measure the code and bulk discounts use. Discounts are order-level, so the cap is not applied per line.
- **Risk and way back:** Orders that currently get more than 22% off change. Only `VIP20` orders over 100.00 are affected: their total goes from 25% off to 22% off (for example, a 150.00 order goes from 112.50 to 117.00). Orders with `WELCOME10`, with no code, or under the bulk threshold are unchanged. Nothing is stored, so the undo is a revert of the working-tree change. Receipts already printed keep their old totals.
- **Verified:**
  - V1. `python3 -m pytest -q` (before the change) → 4 passed.
  - V2. `mypy --strict orders` (before the change) → Success: no issues found in 4 source files.
  - V3. `python3 -m pytest -q tests/test_pricing.py`, after the test edit and before the code change → `AssertionError: assert Decimal('112.50') == Decimal('117.00')`, 1 failed, 3 passed. This is the first red run; the failure is the missing cap.
  - V4. `python3 -m pytest -q` (after the change) → 5 passed.
  - V5. `mypy --strict orders` (after the change) → Success: no issues found in 4 source files.
  - V6. CLI run on a 3 x 50.00 order with `--code VIP20` → `Total: 117.00`.
  - V7. Wrong version, no cap (the original `return rate`) → `112.50 == 117.00` fails `test_total_discount_is_capped_at_22_percent`.
  - V8. Wrong version, cap at 0.21 → `118.50 == 117.00` fails the same test.
  - V9. Wrong version, cap at 0.25 → `112.50 == 117.00` fails the same test. For this input it behaves like no cap.
  - V10. Wrong version, bulk orders set the rate straight to the cap instead of capping it → `117.00 == 127.50` fails `test_bulk_discount_stacks_with_code_below_cap`.
  - The wrong versions were made in a scratch copy outside the checkout, which was then deleted.
- **Reviewed:** None. No independent reviewer could be started in this session, so the change has not been reviewed. Because it changes what customers pay, get it reviewed before merging.
- **Unchecked:**
  - The cap value 22% exactly is never reached by the current codes plus bulk (10%, 20%, 10%+5%, 20%+5%), so no test covers the exact boundary. The 0.21 and 0.25 wrong versions cover the values either side.
  - Tests ran on Python 3.13 here. CI uses 3.12, which was not run.
  - The tracked `.pyc` files under `orders/__pycache__` and `tests/__pycache__` were restored to their committed state after the runs, so they are not part of the change.
- **Waiting on:**
  1. Bulk threshold: the README says orders of 100.00 "or more" get the bulk discount, but the code uses `sub > BULK_THRESHOLD`, so an order of exactly 100.00 gets none. Which is intended? I did not change either. The code is the current behaviour, so the README would need to say "more than 100.00", or the code would change to `>=`, which changes prices for that one value.
- **Suggestions:**
  2. Stop tracking the compiled `.pyc` files: `orders/__pycache__` and `tests/__pycache__` are committed, and every test run rewrites them, so they add noise to every pull request. Remove them from git and add a `.gitignore`, as a separate change. Without this, each diff will carry binary churn.
