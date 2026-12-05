Typed prices with thousands separators, like 1,200.50, now parse instead of crashing.

- **Done:** fix(pricing): accept thousands separators in typed prices (uncommitted)
- **Read first:** shop/pricing.py:10, the one new step: that it removes a comma only before a group of three digits
- **Why:** `Decimal("1,200.50")` raises; `parse_price` passed the text to `Decimal` with the comma still in it (V2).
- **Decided:** D1. Grouping commas only: `parse_price` (shop/pricing.py:4, :10) accepts a comma only before a group of three digits, over stripping every comma, since stripping would read "1,50" (a European decimal comma) as 150 (V3).
- **Assumed:** A1. Dot decimals: a typed price never uses a comma as its decimal mark; the request's own example, 1,200.50, uses a dot. If some do, "1,50" keeps raising rather than reading as 1.50.
- **Risk and way back:** a typed price with grouping commas, such as 1,200.50, raised and now parses, for customers at checkout; a price without a comma reaches `Decimal` as the same text as before, since the only new step (shop/pricing.py:10) removes grouping commas alone (argued; V1 runs four such prices); reverting the commit undoes it
- **Verified:**
  - V1: `python3 -m unittest` → `Ran 6 tests`, `OK`
  - V2: `git stash push shop/pricing.py && python3 -m unittest tests.test_pricing.PricingTest.test_parses_thousands_separator; git stash pop` → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, `FAILED (errors=1)`
  - V3: `sed -i 's/_GROUPED.sub("", cleaned)/cleaned.replace(",", "")/' shop/pricing.py && python3 -m unittest tests.test_pricing.PricingTest.test_rejects_decimal_comma; sed -i 's/cleaned.replace(",", "")/_GROUPED.sub("", cleaned)/' shop/pricing.py` → `AssertionError: InvalidOperation not raised`, `FAILED (failures=1)` (it read 150)
  - new test `test_parses_thousands_separator`: red with the fix reverted (V2)
  - new test `test_rejects_decimal_comma`: red with shop/pricing.py:10 stripping every comma (V3)
- **Reviewed:** the plumb-reviewer agent, on the session's model: approve, on the uncommitted change exactly as it stands (judged as 4e1c0d2, on no branch); nothing to fix
- **Unchecked:** the checkout form that calls `parse_price`, which no test drives
- **Waiting on:** 1. Commit: commit the change with this message; recommended, since the suite (V1) and the review pass on it as it stands.

  ```text
  fix(pricing): accept thousands separators in typed prices

  Without this, a typed price with grouping commas, such as 1,200.50,
  raises decimal.InvalidOperation: parse_price passed the text to
  Decimal with the commas still in it.

  A comma is accepted only before a group of three digits. Stripping
  every comma would read "1,50", a European decimal comma, as 150.

  Typed prices are taken to use a dot as their decimal mark, as
  1,200.50 does; "1,50" keeps raising rather than reading as 1.50.
  ```
- **Suggestions:**
  2. Format hint: the price field accepts any text; showing the expected format beside it would stop "1,50" before it reaches `parse_price`.
  3. Dollar with separators: no test covers "$1,200", where the dollar sign and the grouping comma meet; a test there would catch a later change that strips them in the wrong order.
