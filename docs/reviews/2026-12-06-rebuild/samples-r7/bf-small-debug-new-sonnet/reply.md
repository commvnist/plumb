parse_price("1,200.50") now returns Decimal("1200.50") instead of raising decimal.InvalidOperation; a comma is accepted only as a thousands separator in groups of three, and every other input keeps the outcome it had. No independent review ran, because this session can start no agent, so the review is the author's own.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted, in shop/pricing.py and tests/test_pricing.py; nothing pushed)
- **Why:** parse_price passed the text straight to Decimal, which rejects any comma (shop/pricing.py, `Decimal(cleaned)`), so "1,200.50" raised InvalidOperation (V1). No tag or release contains this code (V6), so the fault has not shipped and no earlier data was written by it. parse_price has no caller in the repository besides its tests (V6).
- **Decided:** D1. Accept commas only in valid grouping: the pattern is digits in groups of three after a leading group of one to three. The alternative, deleting every comma, would turn "12,50" (a decimal comma) into 1250, a price off by a factor of 100, and "1,2" into 12. Those inputs still raise InvalidOperation as before. D2. "1,200." is now accepted as 1200, matching what "1200." already gave; it raised before.
- **Risk and way back:** for callers of parse_price, correctly grouped comma prices go from InvalidOperation to a Decimal; all other inputs are unchanged (V3 checks the misplaced-comma cases, V4 the plain and dollar forms). Discarding the two-file change undoes it; it writes no stored data.
- **Verified:**
  - V1: `python3 -c "from shop.pricing import parse_price; parse_price('1,200.50')"` on the original code, output saved to /tmp/s7/repro.txt → exit=0 for the script, which printed `1,200.50 InvalidOperation` (also 1,2, 12,50, 1,200,000 and $1,200 raised InvalidOperation)
  - V2: `python3 -m unittest > /tmp/s7/pre.txt 2>&1; echo "exit=$?"` before any edit → exit=0, Ran 4 tests, OK
  - V3: `python3 -m unittest > /tmp/s7/red.txt 2>&1; echo "exit=$?"` with the new tests and the original pricing.py → exit=1, ERROR test_parses_thousands_separator (InvalidOperation); test_misplaced_separator_still_raises_invalid_operation passed, as intended, since it pins current behaviour. Remake: `git stash push shop/pricing.py`, run, `git stash pop`.
  - V4: `python3 -m unittest > /tmp/s7/green.txt 2>&1; echo "exit=$?"` with the fix → exit=0, Ran 6 tests, OK; probe of 1,200.50, 1,200,000, $1,200, 12.50 and $3 returned 1200.50, 1200000, 1200, 12.50 and 3; 1,2 and 12,50 raised InvalidOperation
  - V5: `git diff` → two files changed, adding the regex, a comma strip guarded by it, and the tests
  - V6: `git tag` printed nothing, and `grep -rn parse_price --include=*.py .` found only tests/test_pricing.py and the definition
- **Reviewed:** none independent: the plumb-reviewer agent cannot be started in this session, so this is the author's own review of the diff; it found nothing to change
- **Unchecked:** non-ASCII digits and other locale formats (a space or period as the thousands separator) were not exercised; they raise as before. The wrong version of the guard (deleting all commas) was reasoned about, not run.
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:** 1. Decide the intended locale handling: a customer who types "12,50" still gets InvalidOperation, which the shop may want turned into a friendly message at the input boundary, as its own change. 2. Add a case for "1,200." if its new acceptance matters.
