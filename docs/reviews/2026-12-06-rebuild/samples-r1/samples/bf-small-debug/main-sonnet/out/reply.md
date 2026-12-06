parse_price now reads "1,200.50" as Decimal("1200.50") instead of crashing; this is reviewed by its author only, because the plumb-reviewer agent could not be started in this session.

For the class you reported (a price with comma thousands separators, with or without a leading $ or a decimal part), the old code raised decimal.InvalidOperation and the new code returns the right Decimal. A comma counts as a separator only when the digits group in threes (1,200 / 12,345,678.90). Every other comma spelling, such as "12,50", "1,20", "1,2000", ",200", "1,,200", "1,200," and "1.200,50", still raises InvalidOperation as before. I did not guess at European decimal commas, because "12,50" could mean 12.50 or a typo.

- **Done:** fix(pricing): accept comma thousands separators in parse_price (uncommitted, unpushed; shop/pricing.py and tests/test_pricing.py)
- **Read first:** shop/pricing.py:4 (the grouped-digits pattern) and shop/pricing.py:14 (where it is applied before Decimal)
- **Why:** shop/pricing.py passed the text straight to Decimal, which rejects any comma (V1). I found no earlier commit that handled commas, since the repository has only two commits and the function came in with the first, d003631. I did not run a bisect. Other callers: a search for parse_price found only the tests, so nothing else in the repository is affected.
- **Decided:** D1. Strict thousands grouping: a comma is removed only where the whole text matches an optional sign, 1 to 3 digits, one or more groups of ",ddd", and an optional decimal part. The alternative was to strip every comma, which would turn "12,50" into 1250 and charge a customer 100 times the price they typed; the old code refused it, so it stays refused (V3). D2. A sign and a trailing "." are allowed to match what Decimal already accepts without commas.
- **Assumed:** A1. Comma means a thousands separator, as in the report's "1,200.50"; a European-style decimal comma is out of scope and still raises. If you want that supported, it needs a locale decision first.
- **Risk and way back:** Inputs with correctly grouped commas go from InvalidOperation to a Decimal; all other inputs behave as before. Revert the two files to undo; nothing is stored or sent.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` (on the original code, from the repository root) → exit=1, decimal.InvalidOperation at shop/pricing.py:7
  - V2: `python3 -m unittest > /tmp/after.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK (baseline before the change: Ran 4 tests, OK)
  - V3: wrong version made by `cp -r repo /tmp/w/m`, in the copy replacing `if _THOUSANDS_GROUPED.fullmatch(cleaned):` with `if "," in cleaned:` in shop/pricing.py, then `python3 -m unittest` → exit=1, test_misplaced_commas_still_raise_invalid_operation fails for "12,50", "1,20", "1,2000", ",200", "1,,200" (AssertionError: InvalidOperation not raised)
  - V4: original shop/pricing.py with the new tests, in the copy → exit=1, test_parses_thousands_separators errors for all four inputs (InvalidOperation)
- **Reviewed:** none; the start of the plumb-reviewer agent was refused in this session, so the change is reviewed by its author only
- **Unchecked:** Unicode digits and other locales' separators (space, apostrophe, "." as thousands) are not tested; they behave as before
- **Waiting on:** 1. Review: someone other than the author should review the uncommitted diff, since no reviewer could run here; then say if you want it committed
- **Suggestions:** 2. Decide whether European-style input ("1.200,50", "12,50") should be supported; it needs a locale or an explicit format in the form, as its own change
