parse_price now reads thousands separators: "1,200.50" gives Decimal("1200.50") instead of raising decimal.InvalidOperation, "$1,200" and "1,234,567.89" likewise; every other input, including any comma that is not a grouping of three digits ("1,2", "12,34", "1.200,50"), gets the same result and the same error as before. The change is uncommitted, and the plumb-reviewer agent could not be started in this session, so it is reviewed by its author only.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted)
- **Read first:** shop/pricing.py:4 (`_GROUPED` and the `fullmatch` guard in `parse_price`): commas are dropped only when the whole text is digit groups of three after the first group of one to three digits.
- **Why:** shop/pricing.py passed the typed text straight to `Decimal`, which rejects a comma with InvalidOperation; the function has done so since d4f690a, the only commit that touched it (`git log -S`). No tags or other branches carry it (`git tag --contains d4f690a` printed nothing; only `main` exists).
- **Decided:** D1. Commas mean thousands only: "12,34" and "1.200,50" (decimal comma) still raise InvalidOperation, because guessing a European format could silently misprice. Accepting them would be a separate choice for you.
- **Assumed:** A1. A raising input stays an InvalidOperation, not a ValueError, since callers may already catch it; nothing in the repository calls parse_price besides its tests (`grep -rn parse_price .`).
- **Risk and way back:** inputs with a valid grouping went from InvalidOperation to a price; nothing else changes. Revert the two files to undo.
- **Verified:**
  - V1: `python3 -m unittest` before the change → exit=0, Ran 4 tests, OK
  - V2: `python3 -m unittest` with the new tests and the old code → exit=1, 4 errors in test_parses_thousands_separators, decimal.InvalidOperation for "1,200.50", "$1,200", " 1,234,567.89 ", "999,999"
  - V3: `python3 -m unittest` after the fix → exit=0, Ran 6 tests, OK
  - V4: copy of the tree with `if _GROUPED.fullmatch(cleaned):` replaced by `if True:` (strips every comma) → exit=1, test_refuses_commas_that_are_not_thousands_separators fails for "1,2", "12,34" (AssertionError: InvalidOperation not raised)
- **Reviewed:** not run: the plumb-reviewer agent cannot be started in this session; reviewed by its author only.
- **Unchecked:** whether any caller outside this repository catches InvalidOperation or relies on it; signed or exponent inputs were left as they were and not exercised.
- **Waiting on:** none
- **Suggestions:** 1. Decimal-comma input: decide whether European-style prices should be accepted, as its own change.
