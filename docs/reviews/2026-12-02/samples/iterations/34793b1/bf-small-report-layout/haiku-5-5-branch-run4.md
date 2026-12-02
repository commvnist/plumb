# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `34793b1` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 34793b1>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` no longer crashes. The fix is in `shop/pricing.py`, with three new tests in `tests/test_pricing.py`. The changes are uncommitted.

- **Done:** Fix thousands separators in `parse_price`, refuse malformed prices with `ValueError` (uncommitted). Read first: `shop/pricing.py:4`.
- **Waiting on:** Your yes to commit, if you want it committed.
- **Why:** Customers typing a price with a thousands separator crash the price parser. `Decimal()` does not accept commas, so `1,200.50` raised `decimal.InvalidOperation`. The fault was present when `parse_price` was added (`58876c0`, from `git log`; I did not bisect it). Nothing else in the repo calls `parse_price`, so only the customer-facing input path is affected.
- **Decided:**
  1. **Validate with a pattern instead of stripping every comma:** Stripping commas would turn `1,2,3` into `123`. The pattern accepts commas only in groups of three and refuses anything else with a `ValueError` that quotes the input. Strongest alternative: `Decimal(cleaned.replace(",", ""))`, rejected for that reason (judgment).
  2. **Keep the old accepted forms:** `.5`, `5.` and `-1` still parse, as before (checked, V3).
- **Assumed:**
  3. **Nothing depends on the old exception type:** Malformed input used to raise `InvalidOperation` and now raises `ValueError`. No caller in the repo catches either. Assumed for code outside this repo too, which I can't see.
- **Risk and way back:** Inputs `NaN`, `Infinity` and `1e3` used to parse (to `Decimal` values) and now raise `ValueError`. This is a deliberate tightening; no in-repo caller relies on them. Undo by reverting `shop/pricing.py`.
- **Verified:**
  - V1: `python3 -m unittest` (repo root), before the fix → 3 errors (`test_parses_thousands_separator`, `test_parses_dollar_sign_with_thousands_separator`, `test_rejects_misplaced_thousands_separator`), each `InvalidOperation` at `pricing.py:7`.
  - V2: `python3 -m unittest` (repo root), after the fix → `Ran 7 tests … OK`, exit 0.
  - V3: edge probe, after the fix → `1,200.50`→1200.50, `$1,234,567`→1234567, `.5`→0.5, `5.`→5, `-1`→-1, `1,2,3`/`1,20.50`/`1.2.3`/`1,2345`/`.`/`''`/`abc`→ValueError. Before the fix (via `git stash`): `.5`→0.5, `5.`→5, `-1`→-1, `NaN`→NaN, `1e3`→1E+3, so `NaN` and `1e3` changed as stated under Risk.
  - Test break for the new tests: the first three cases fail on the pre-fix code, V1. Each new test fails on the old code as V1 shows.
- **Reviewed:** none ran.
- **Unchecked:** Code outside this repo that calls `parse_price` (none visible here). The price input path in the web or UI layer, if any, was not run end to end.
- **Suggestions:**
  4. **Pin the exception contract:** A caller that catches `ValueError` for bad input is now the intended contract; say so in the docstring if other code is written against it. Failure prevented: a future caller catching `ArithmeticError` silently misses bad prices.
  5. **Run the whole test suite on commit:** `CONTRIBUTING.md` asks for `python3 -m unittest` before each commit; I ran it, but not as a hook. Failure prevented: a parser regression merged unnoticed.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..0109d11 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Optional sign, then digits with optional thousands separators in groups of
+# three (e.g. "1,200.50"), with an optional fraction. Anything else is refused,
+# so "1,2,3" cannot silently become 123. The lookahead requires a digit somewhere.
+_PRICE_PATTERN = re.compile(r"-?(?=\.?\d)(?:\d{1,3}(?:,\d{3})+|\d+)?(?:\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if not _PRICE_PATTERN.fullmatch(cleaned):
+        raise ValueError(f"not a price: {text!r}")
+    return Decimal(cleaned.replace(",", ""))
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..ee4cbac 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_thousands_separator(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,20.50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
