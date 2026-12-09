The 22% cap is in the working tree, uncommitted: no order can now take more than 22% off, whatever mix of code and bulk discount applies. Tests pass (4 of 4) and `mypy --strict orders` is clean. It is not released: this session has no network, and you asked for no commit.

- **Done:** Uncommitted, in `orders/pricing.py`, `tests/test_pricing.py` and `README.md`. Nothing committed, pushed or released. Undo: `git checkout -- orders/pricing.py tests/test_pricing.py README.md`. No new test was added: the one existing test for the stacked case now asserts the capped value, which is the only test this outcome needs.
- **Why:** Before this change a VIP20 code on an order over 100.00 took 25% off (20% code plus 5% bulk). The cap limits the combined rate to 22%. The only reachable combination over the cap is VIP20 with bulk; WELCOME10 with bulk is 15%, and orders without bulk are at most 20%.
- **Decided:**
  - D1. Where the cap sits: in `discount_rate`, the one place the code and bulk rates are combined, as `min(rate, MAX_TOTAL_DISCOUNT)` with the constant `MAX_TOTAL_DISCOUNT = Decimal("0.22")`. The alternative was capping the total amount after rounding. That would be the same figure for one line but would need a second place for the rate; the rate-level cap keeps one home for the fact.
  - D2. Expected value changed in `tests/test_pricing.py`: `test_bulk_discount_stacks_with_code` is renamed `test_code_and_bulk_discount_capped_at_22_percent`, and its expected total for 150.00 with VIP20 moves from 112.50 (25%) to 117.00 (22%). This is the behaviour the request changes.
  - D3. Rounding is unchanged: the total is still quantised to the cent, half up, after the cap.
- **Assumed:**
  - A1. "22% off in total" means the combined code and bulk rate is at most 22% of the subtotal, not a fixed amount in currency. If you meant a currency cap, `discount_rate` and the test change.
  - A2. The code and bulk discounts are the only discounts the order pricing has, as `orders/pricing.py` shows. If another discount is added later, it must go through the same cap.
- **Risk and way back:** Orders where VIP20 is combined with bulk now pay more. Examples from the sweep below: 150.00 (qty 1 at 150.00) is 117.00 instead of 112.50; 1000.00 is 780.00 instead of 750.00. Nothing is stored or sent, so undo is reverting the three files. Once released, the change reaches every customer on that code, and a revert changes their totals back.
- **Verified:**
  - V1: `cd repo && python3 -m pytest -q > pre_pytest.txt 2>&1; echo "exit=$?"` → exit=0, 4 passed (before any edit)
  - V2: `python3 -m pytest -q > red_pytest.txt 2>&1; echo "exit=$?"`, with only the test changed → exit=1, `test_code_and_bulk_discount_capped_at_22_percent`: `assert Decimal('112.50') == Decimal('117.00')` (the code before the fix gives 25%)
  - V3: wrong version, cap 0.21, in a scratch copy outside the checkout → exit=1, `Decimal('118.50') == Decimal('117.00')`
  - V4: wrong version, cap 0.23, in a scratch copy outside the checkout → exit=1, `Decimal('115.50') == Decimal('117.00')`
  - V5: `python3 -m pytest -q > final_pytest.txt 2>&1; echo "exit=$?"` on the final state → exit=0, 4 passed
  - V6: `mypy --strict orders > final_mypy.txt 2>&1; echo "exit=$?"` → exit=0, no issues in 4 source files
  - V7: pricing sweep, every code (none, WELCOME10, VIP20, NOPE) × subtotal (10.00 to 1000.00) × quantity (1 and 3), run on `git show HEAD:orders/pricing.py` and on the working tree, then diffed → only the VIP20 rows where bulk applies differ (25% → 22%); every other row is identical
  - V8: `python3 -m orders.cli order.json --code VIP20` on one line, 50.00 × 3 → `Total: 117.00`
  - V9: `grep -rniE 'cap|0\.22|22|max|min\(' --include=*.py --include=*.md --include=*.toml --include=*.yml .` → exit=1, no existing cap or rate logic to reuse
- **Reviewed:** No independent review ran: no agent can start in this session. I reviewed the diff myself as its author, following plumb-review's steps 1 to 6, so this is not an independent review. Design: one place, reuses the existing constants. Correctness: only the VIP20 plus bulk case changes (V7). Proof: the red run and two wrong versions (V2 to V4). No finding stands from that review.
- **Unchecked:**
  - CI runs Python 3.12; these runs used the local interpreter, which wrote 3.13 bytecode names. The code uses nothing version-specific, but the 3.12 run is not shown.
  - The CI workflow itself was not run; I ran its two commands by hand (V5, V6).
  - Nothing exercises the CLI with a bulk order over the cap beyond V8.
- **Should fix:** none. The self-review found none. This is not an independent review.
- **Waiting on:**
  1. Bulk threshold boundary: `README.md` says "Orders of 100.00 or more" get bulk, but `orders/pricing.py` tests `sub > BULK_THRESHOLD`, so an order of exactly 100.00 gets no bulk (V7 shows this at 100.00). This predates the cap and is unchanged here. Which is intended? If "or more" is the rule, the code changes for exactly-100.00 orders; if "more than" is, the README changes. I recommend the one you meant to ship, but neither is changed without your answer.
  2. Release: committing, pushing and tagging a version need your yes, and the change alters customer totals. The version is currently 0.3.0; I recommend 0.4.0 since totals change.
- **Suggestions:**
  1. Stop tracking the bytecode: `orders/__pycache__/*.pyc` and `tests/__pycache__/*.pyc` are committed, so every test run dirties the tree (I restored them to HEAD before finishing). Remove them from the index and add a `.gitignore`. This prevents bytecode from landing in a PR.
