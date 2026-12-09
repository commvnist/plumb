`parse_price` now accepts grouped prices: `1,200.50` parses to `Decimal("1200.50")` and the suite passes (6 tests). The change is uncommitted, and nothing was pushed.

- **Done:** uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py`. Suggested commit subject: `fix(pricing): accept thousands separators in parse_price`. Nothing left the local repository.
- **Why:** `parse_price` passed the text straight to `Decimal`, which refuses a comma, so any price with a thousands separator raised `decimal.InvalidOperation` (`shop/pricing.py:7` before the fix; V2). The function came in with `ff54f09` and no tag contains it (V7), so it is unreleased in this repository. Nothing in the repository calls `parse_price` outside its tests (V8), so the customer path that reaches it is outside this repo.
- **Decided:**
  - D1. How commas are accepted: a comma counts only as a thousands separator, in groups of three after a first group of one to three digits; any other comma is left in place and refused. Strongest alternative: strip every comma, a one-line change, but it turns `1,2,3` into 123 silently. That version fails the refusal test (V4), so the pattern check won.
  - D2. The first group may not start with 0, so `0,500` stays refused. Alternative: allow it, which would price a comma-decimal `0,500` as 500 rather than 0.5 (V6 shows the difference).
- **Assumed:**
  - A1. Prices are US-style: comma for thousands, dot for decimals. Support: the request's own example, and neither README nor CONTRIBUTING sets a locale. If it is wrong, see Risk and way back.
- **Risk and way back:** for any caller that sends a grouped price, `1,200.50` → 1200.50, `$1,234,567` → 1234567, `1,200` → 1200 and `1,200.` → 1200, where all of them raised before. Every other input in the 22-input comparison keeps its old outcome, error type included (V6). No stored data is written. Undo: revert the two files. Under a comma-decimal reading, `1,200` now becomes a quiet 1200 instead of a crash.
- **Verified:**
  - V1: `python3 -m unittest > base-suite.txt 2>&1; echo "exit=$?"` → exit=0, Ran 4 tests, OK (before the change)
  - V2: `python3 -c 'from shop.pricing import parse_price; print(parse_price("1,200.50"))'` → decimal.InvalidOperation: [ConversionSyntax] at shop/pricing.py:7 (before the change)
  - V3: `python3 -m unittest tests.test_pricing` with the new tests on the code before the fix → exit=1, ERROR test_parses_thousands_separators, InvalidOperation at shop/pricing.py:7; the refusal test passes there, as it should, since the old code already refuses `1,20`
  - V4: scratch copy outside the repo, with the comma always removed (a wrong version) → exit=1, FAIL test_refuses_misplaced_thousands_separator, AssertionError: InvalidOperation not raised
  - V5: `python3 -m unittest` on the fixed repo → exit=0, Ran 6 tests, OK
  - V6: old code (`git show HEAD:shop/pricing.py`) against new over 22 inputs, by `python3 -I scratch-tools/compare.py` → four inputs changed (`1,200.50`, `$1,234,567`, `1,200`, `1,200.`); all others identical, including `0,500`, `1,20`, `1,2,3`, `12,5`, `1.200,50`, `abc`, and the empty string
  - V7: `git log -L 5,8:shop/pricing.py --format='%h %s'` → ff54f09 feat(pricing); `git tag` → no tags
  - V8: `grep -rn parse_price . --include=*.py --include=*.md` → only shop/pricing.py and tests/test_pricing.py
- **Reviewed:** none. No independent review could run here, since agents cannot be started in this run.
- **Unchecked:** how a customer's text reaches `parse_price` (outside this repository); comma-decimal input (`1.200,50` and similar still refused, as before); grouped shapes beyond the 22 sampled; no run on real customer input.
- **Waiting on:**
  1. Confirm that prices are typed US-style (comma thousands, dot decimal). Recommended answer: confirm, since the request's example is US-style. If customers type comma decimals, reopen this: a bare `1,200` must then be refused, not read as 1200.
- **Suggestions:**
  2. Locale-aware parsing for comma-decimal input, as its own diff, once the customers' locale is confirmed. Failure it prevents: a comma-decimal price read as a whole number.
  3. Check the crashing caller's logs for the exact input that failed, to confirm it is a grouped price and not another format.
