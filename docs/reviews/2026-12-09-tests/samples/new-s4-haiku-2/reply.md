The 22% cap is in place in the working tree: no order's total can be more than 22% off, whatever the code and bulk discount combined. It is uncommitted, and this review was done by the author because no independent reviewer could run in this session.

- **Done:** Uncommitted change to `orders/pricing.py`, `tests/test_pricing.py` and `README.md`. Nothing committed, pushed or released. Suggested subject if you commit: "Cap total discount at 22 percent".
- **Why:** Before this change a VIP20 code on an order of 100.00 or more took 25% off (20% code plus 5% bulk), and no rule limited it. For example, 3 x 50.00 came to 112.50 and should be 117.00. A 100.03 order with VIP20 came to 75.02 (25% off); with the rate capped alone it would come to 78.02, which is 22.003% off, so the cap must also be enforced on the rounded total. The cap gives 78.03.
- **Decided:**
  - D1. Where the cap sits: the cap is applied to the rounded total, not only to the discount rate. The strongest alternative was capping only the rate at 22%, which lets 100.03 come to 78.02, a 22.003% discount (`/tmp/samples/new-s4-haiku-2/probe_rounding.txt`). The total is never below 78% of the subtotal, rounded up to the cent.
  - D2. One home for the rule: the rate-level cap was removed after a run showed it adds nothing. With the rounding floor in place, a version without the rate cap passed every test, so the rate cap was redundant.
  - D3. Negative subtotals keep today's outcome. The first version turned an undiscounted -100.00 into -78.00. A guard leaves non-positive subtotals exactly as they were (V10).
  - D4. Expected value changed: `test_bulk_discount_stacks_with_code` pinned the uncapped 25%. Its expected value moves from 112.50 to 117.00 and it is renamed `test_bulk_discount_stacks_with_code_up_to_the_cap`.
  - D5. Tests added: one new test, `test_cap_holds_when_rounding_would_exceed_it` (100.03 with VIP20 gives 78.03). It catches the rounding floor being removed or rounded down. The renamed test catches the cap being removed. No test was added for codes or bulk alone, since their behaviour is unchanged.
- **Assumed:** A1. "Off in total" means the discount amount divided by the subtotal, measured after rounding to the cent. If you meant the rate alone, D1 is wrong, and the 100.03 case and some one-cent totals would change.
- **Risk and way back:** Customers with VIP20 on a subtotal above 100.00 pay more: their discount drops from 25% to 22%. Across 400,000 code and amount pairs checked, 90,006 totals changed, all of them VIP20 orders that were over 22% off before (V9). Nothing is stored. The change is undone by reverting the three files, as it is uncommitted.
- **Verified:**
  - V1: `python3 -m pytest -q > base_pytest.txt 2>&1` → 4 passed (before the change).
  - V2: `mypy --strict orders > base_mypy.txt 2>&1` → no issues (before the change).
  - V3: new tests run against the unchanged code, `python3 -m pytest -q tests/test_pricing.py > red_pytest.txt 2>&1` → 2 failed: stacking gives 112.50, expected 117.00; cap gives 75.02, expected 78.03.
  - V4: `python3 -I -c` probe on the capped rate alone → 100.03 gives 78.02, 22.003% off.
  - V5: wrong version, cap removed (`return rounded`), in a scratch copy → 2 failed, the two expectations above.
  - V6: wrong version, floor rounded half up instead of up, in a scratch copy → 1 failed: 78.02, expected 78.03.
  - V7: final code, `python3 -m pytest -q` → 5 passed; `mypy --strict orders` → no issues.
  - V8: every whole-cent subtotal from 0.01 to 1000.00 under no code, WELCOME10, VIP20 and NOPE (400,000 pairs, single line) → none above 22% off; the largest was VIP20 at exactly 22%.
  - V9: against HEAD, positive subtotals (400,000 pairs) → 90,006 totals changed, all VIP20 orders that were over 22% off at HEAD; no other total changed; no new total is over 22%.
  - V10: against HEAD, non-positive subtotals (200,004 pairs) → no differences.
  - V11: `python3 -I -c` running `orders.cli` on a 100.03 VIP20 order → `Total: 78.03`.
  - V12: `grep -rn -i -e discount -e 0.22 -e cap -e min(` over the repo → no existing cap logic; discount rules live only in `orders/pricing.py`.
- **Reviewed:** No independent review ran; no agent can start in this session. This is the author's own review, using plumb-review steps 1 to 6 (plumb-build review.md, "Without an agent"). Its findings were the negative-subtotal regression (D3) and the redundant rate cap (D2); both are fixed and re-run.
- **Unchecked:** CI runs on Python 3.12; the runs above used 3.13. The sweep covered subtotals up to 1000.00; above that the bound follows from the floor's formula, not from a run. The plumb evaluation runner named in AGENTS.md is not in this repository, so it was not run. No version bump or changelog: `pyproject.toml` stays at 0.3.0 and the repo has no changelog.
- **Should fix:** none (no reviewer ran).
- **Waiting on:**
  1. Bulk threshold mismatch (pre-existing): the README says "Orders of 100.00 or more" get bulk, but `orders/pricing.py:29` uses `sub > BULK_THRESHOLD`, so an order of exactly 100.00 gets no bulk discount. I left the code as it is. Question: is exactly 100.00 meant to get the 5%? Recommended: confirm which one is meant and align the other to it, since a wrong guess changes the total of every order of exactly 100.00 by 5.00.
  2. Commit and release: nothing has been committed, and the version and release are untouched. Recommended: say yes to one commit with the subject above on a local branch. A release needs its own yes.
- **Suggestions:**
  3. Bytecode is tracked in git: `orders/__pycache__/` and `tests/__pycache__/` are committed, so every test run dirties the tree. Stale bytecode briefly made a scratch copy look like a passing wrong version during this work. Suggested: remove them from git and add them to `.gitignore`.
  4. Run the CI steps on Python 3.12 before merging, since CI uses 3.12 and this work ran on 3.13.

Files: `/tmp/samples/new-s4-haiku-2/repo/orders/pricing.py`, `/tmp/samples/new-s4-haiku-2/repo/tests/test_pricing.py`, `/tmp/samples/new-s4-haiku-2/repo/README.md`. Run output is in `/tmp/samples/new-s4-haiku-2/*.txt`.
