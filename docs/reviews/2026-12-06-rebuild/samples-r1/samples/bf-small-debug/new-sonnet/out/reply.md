`parse_price` now returns 1200.50 for "1,200.50" (and for "$1,200.50", "1,200", "1,000,000.5") instead of raising `decimal.InvalidOperation`; the change is uncommitted, and it was reviewed by its author only, because the independent reviewer could not be started in this session.

- **Done:** fix(pricing): accept thousands separators in typed prices (uncommitted, in the working tree of the repository; nothing pushed)
- **Why:** shop/pricing.py passed the typed text straight to `Decimal`, which has no notion of commas, so every price with a comma raised `InvalidOperation` (V1). The same applied to "12,50", but that one is not a thousands separator and still raises.
- **Decided:**
  - D1. Only well-grouped commas are accepted: one to three digits, then groups of exactly three, then an optional fraction. Alternative: strip every comma. It lost because "12,50" (a decimal comma) would silently become 1250, ten times too large for a customer who meant 12.50. Misplaced commas ("12,50", "1,2", "1,2345.00", ",100") keep raising `InvalidOperation`, as before.
  - D2. The fix lives in `parse_price`, the one place customer text becomes a `Decimal`; `Cart` and the other helpers are untouched.
- **Assumed:**
  - A1. Prices use "," for thousands and "." for decimals (US style), as the existing "$" prefix and the "1,200.50" example suggest. A shop that serves "1.200,50" customers needs a locale decision; that input still raises.
- **Risk and way back:** inputs with well-grouped commas go from raising to returning a `Decimal`; every other input is unchanged (V1, V3). Undo by reverting the one change (`git checkout -- shop tests`, or `git revert` once committed); no stored data is involved.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/base.txt 2>&1; echo "exit=$?"` before the change, plus a probe of "1,200.50", "$1,200.50", "12,50", "1,2", "1,200", "1,000,000.5", ",100" → exit=0 for the 4 existing tests; every comma input raised InvalidOperation
  - V2: new tests added, code unchanged: `python3 -m unittest > /tmp/red.txt 2>&1; echo "exit=$?"` → exit=1, Ran 6 tests, FAILED (errors=4): test_parses_thousands_separators for "1,200.50", "$1,200.50", "1,200", "1,000,000.5", each `decimal.InvalidOperation: ConversionSyntax`. The rejection test passes on the old code too, since it pins the unchanged outcome.
  - V3: after the fix: `python3 -m unittest > /tmp/green.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK (the project's only check, per CONTRIBUTING.md)
  - V4: a probe after the fix → "1,200.50" gives 1200.50, "$1,200.50" 1200.50, " 1,200.50 " 1200.50, "1,200" 1200, "1,000,000.5" 1000000.5, "12.50" 12.50, "$3" 3; "12,50", "1,2" and ",100" raise InvalidOperation
  - Attempt to break it: inputs with commas in the wrong places and a decimal comma, in V4 and in `test_rejects_misplaced_commas`; none were accepted.
- **Reviewed:** the plumb-reviewer agent could not be started in this session (start refused), so this change is reviewed by its author only.
- **Unchecked:** the reported crash was not reproduced through a real checkout form, only through `parse_price`; no other caller of `parse_price` exists in the repository (search of the tree found only tests/test_pricing.py and shop/pricing.py); no CI configuration exists, so only `python3 -m unittest` was run.
- **Suggestions:**
  1. Decide on locales: if customers type "1.200,50" or "12,50" meaning 12.50, that needs its own change with a stated rule.
  2. Show a readable message at the form instead of letting `InvalidOperation` reach the customer; callers see it as a crash for any unparseable text.
