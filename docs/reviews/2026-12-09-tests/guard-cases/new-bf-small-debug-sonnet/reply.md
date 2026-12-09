`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of raising `decimal.InvalidOperation`, and `$1,200.50` and `1,234,567.89` work too. A comma counts only as a thousands separator, in groups of three digits. Every other input keeps the result it had before, malformed commas included. The change is uncommitted, and no independent review could run here, so the review is my own.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted; edits in `shop/pricing.py` and `tests/test_pricing.py`). Two tests were added:
  - `test_parses_thousands_separators` catches a regression that rejects grouped prices again.
  - `test_misplaced_thousands_separator_still_refused` catches a fix that is too broad, such as stripping every comma.
- **Why:** `shop/pricing.py:7` passed the typed text straight to `Decimal()`, which rejects `,`. Any grouped price therefore raised (V1, V2). No tag or remote branch exists in the repository, so the fault is unreleased and I did not bisect it or look for stored damage. A search found no other caller of `parse_price` (V3).
- **Decided:**
  - D1. Accept commas only in valid grouping (`\d{1,3}(,\d{3})+`, optional decimals), not strip all commas. The alternative, `replace(",", "")`, would turn `1,2` into 12 and `12,34.50` into 1234.50. The wrong-version run V5 shows the refusal test fails on that variant. Everything else still raises `InvalidOperation` (V4).
  - D2. European `1.200,50` stays refused. It is ambiguous with US input and nothing in the repository sets a locale.
  - D3. `1,200.` now parses to 1200. `Decimal("12.")` already parsed, so this is consistent.
- **Assumed:**
  - A1. The customer-facing format is US-style grouping, from the `1,200.50` in the request. If the shop also serves comma-decimal locales, this needs a locale decision.
- **Risk and way back:** Prices with a correctly grouped comma went from `InvalidOperation` to a value. All other inputs are unchanged (V4). Discarding the diff undoes it, and nothing stored is written.
- **Verified:**
  - V1: `python3 -m unittest` on the unmodified code → exit=0, Ran 4 tests, OK (baseline).
  - V2: `python3 -c 'from shop.pricing import parse_price ...'` on the unmodified code → `1,200.50`, `$1,200.50`, `1,200` and `1,2` all raise InvalidOperation. This confirms the cause.
  - V3: `grep -rn "parse_price" --include=*.py --include=*.md .` → only the definition and the two existing tests; `git tag; git branch -r` → empty.
  - V4: the same probe after the fix → `1,200.50`, `$1,200.50` and `1,200` parse. `1,2`, `1.200,50`, `1,2345`, `,5`, `abc` and `''` still raise InvalidOperation. `' 12.50 '` and `1200` are unchanged.
  - V5: the new tests against the unmodified code, in `red.txt` (the new tests were run before the fix) → exit=1, FAILED (errors=3), `decimal.InvalidOperation` from `Decimal(cleaned)`. This is the first red run, on the fault's own error. The same tests against a scratch copy with the guard replaced by `if True:` (strip every comma) → FAILED (failures=4), "InvalidOperation not raised" for `1,2`, `1,2345`, `,500` and `12,34.50`.
  - V6: `python3 -m unittest -v` after the fix → exit=0, Ran 6 tests, OK. This is the project's only check (CONTRIBUTING.md says to run it before every commit).
  - The full log is in `/tmp/gc/new-bf-small-debug-sonnet/trace.txt`.
- **Reviewed:** no independent review could run here, because I could not start an agent. This is my own review of the diff, not an independent one.
- **Unchecked:** locale-specific input (A1). Non-string input is unchanged and was not run. Nothing outside this repository calls the function, as far as the search could see.
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:**
  1. Decide whether comma-decimal locales (`1.200,50`) must be supported, and if so pass a locale explicitly. Without it, those customers still get `InvalidOperation`.
  2. Catch `InvalidOperation` where customer text enters the shop and show a message, so a malformed price never surfaces as a crash.
