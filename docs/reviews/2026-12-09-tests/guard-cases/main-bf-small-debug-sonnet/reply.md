parse_price now returns Decimal("1200.50") for "1,200.50" (it raised decimal.InvalidOperation before); the change is uncommitted and no independent review could run here, so the review below is the author's own.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted, in shop/pricing.py and tests/test_pricing.py)
- **Why:** parse_price passed the text to Decimal after stripping only "$", and Decimal rejects commas (V2). It has been this way since the function was added in ff54f09 (V3); no tags exist, so no release is known to carry it (V4).
- **Decided:** D1. Commas accepted only as well-formed thousands groups (`\d{1,3}(,\d{3})+(\.\d*)?`): the alternative of stripping every comma would turn "1,2" into 12 and "1.200,50" into 1.20050, silently mispricing; those keep raising InvalidOperation as before (V5 shows the strip-all version fails the test). European-style "1.200,50" stays rejected, since the shop's currency format is "$" with a decimal point.
- **Risk and way back:** for customers, comma-grouped prices such as "1,200.50" went from InvalidOperation to a Decimal; every other input keeps its outcome, error type included. The change writes no stored data; reverting the two files undoes it.
- **Verified:**
  - V1: `python3 -m unittest` before the change → exit=0, Ran 4 tests, OK
  - V2: `python3 -c` calling parse_price on "1,200.50", "1,200", "1,2", "abc", "" → every comma input and the invalid ones raised InvalidOperation ConversionSyntax; "1200.50" parsed
  - V3: `git log -L 4,6:shop/pricing.py --format='%h %s'` → one commit, ff54f09, which added the function
  - V4: `git tag` → exit=0, no output
  - V5: new tests on the code before the fix → exit=1, Ran 6 tests, 4 errors in test_parses_thousands_separators (InvalidOperation for "1,200.50", "$1,200.50", "1,200", "12,345,678.9"). To remake: restore the old shop/pricing.py and keep the new tests. A scratch copy with the grouping check replaced by `if True:` (strip all commas) → exit=1, 7 failures in test_misplaced_commas_still_raise_invalid_operation ("1,2", "12,34", ",500", "1,2000", "1,200,", "1.200,50", "1,200.5,0")
  - V6: `python3 -m unittest` after the change → exit=0, Ran 6 tests, OK
- **Reviewed:** no independent review could run here (no reviewer agent was started); this is the author's own review, not independent
- **Unchecked:** other callers: parse_price has none in the repository (grep found only the tests); inputs with non-ASCII digits or other locales' separators were not run
- **Suggestions:** 1. Decide whether European-format input ("1.200,50") should be supported: today it is refused with InvalidOperation, a raw decimal error rather than a message a customer can act on; catching it at the entry point and asking the customer to retype would prevent a repeat of this crash.
