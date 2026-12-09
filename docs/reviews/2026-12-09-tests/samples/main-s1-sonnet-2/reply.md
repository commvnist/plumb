An order that comes to exactly 100.00 now gets the 5% bulk discount, as the README says (100.00 prices to 95.00; it was 100.00); orders under and over 100.00 price as before. The change is uncommitted.

The cause was orders/pricing.py:28, which compared the subtotal with `>` the threshold, so the threshold itself was excluded. It is now `>=`. The README already said "100.00 or more", so only the code changed.

- **Done:** fix(pricing): give the bulk discount at exactly 100.00 (uncommitted, not pushed); one test added, `test_bulk_discount_starts_at_100_inclusive` (rows 99.99 and 100.00), which catches the boundary being excluded (the old `>`) or moved below 100.00.
- **Why:** `discount_rate` used `sub > BULK_THRESHOLD`, so a subtotal of exactly 100.00 got no bulk rate, against the README's "100.00 or more".
- **Decided:** D1. Two test rows, not three: the 99.99 and 100.00 rows pin both sides of the limit; a value above it is already covered by `test_bulk_discount_stacks_with_code` (150.00), so a 100.01 row was dropped as redundant.
- **Risk and way back:** for whoever prices an order whose subtotal is exactly 100.00, the total was 100.00 and is now 95.00 (with a code, the code's rate plus 5%); every other subtotal is unchanged, since only the equality case of the comparison differs. Reverting the one line undoes it; it writes no stored data.
- **Verified:**
  - V1: `python3 -m pytest -q` before any edit → exit=0, 4 passed; `mypy --strict orders` → exit=0, no issues
  - V2: new test on the code before the fix → exit=1, 1 failed, 6 passed: `test_bulk_discount_starts_at_100_inclusive[100.00-95.00]`, `assert Decimal('100.00') == Decimal('95.00')`
  - V3: after the fix, `python3 -m pytest -q` → exit=0, 7 passed (before dropping the redundant row; rerun after it: 6 passed); `mypy --strict orders` → exit=0, no issues
  - V4: wrong version, a copy of the fixed code in /tmp/w with the line changed to `sub >= BULK_THRESHOLD - 1` → exit=1, `[99.99-99.99]` failed: `assert Decimal('94.99') == Decimal('99.99')`
  - V5: `grep -rn "BULK\|100" --include=*.py --include=*.md .` outside tests → the threshold is used only at orders/pricing.py:28; README.md:9 is the only prose stating it, and it is now true. It cannot see text outside .py and .md files.
- **Reviewed:** none; no agent can start in this session. The diff is one operator change and one test, self-checked against the reproduction above.
- **Unchecked:** CI itself (Python 3.12); the local runs used Python 3.13.
