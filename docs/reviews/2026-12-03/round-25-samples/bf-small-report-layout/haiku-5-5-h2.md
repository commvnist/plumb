# bf-small-report-layout: h2, claude-haiku-5-5

- Plugin: plumb at `bcc5687` (h2)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at bcc5687>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` no longer crashes; it returns `Decimal("1200.50")`. The change is uncommitted in the working tree.

- **Done:** uncommitted: "Accept thousands separators in parse_price". Read `shop/pricing.py:7` first. I made no commits and no pushes, and touched nothing outside the working tree.
- **Why:** `parse_price` only stripped whitespace and a leading `$`, then passed the rest to `Decimal`, which rejects the comma. Any customer who typed a thousands separator got `decimal.InvalidOperation`. Cause established by reproducing it: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`.
- **Decided:**
  1. Comma handling: the fix removes every comma (`.replace(",", "")`) rather than validating the grouping. It accepts `1,2,3` as `123`. The strongest alternative is to accept only well-formed groups of three digits and refuse the rest. I chose the simpler one because the request only named the crash; a judgement call, and easy to tighten later.
- **Assumed:**
  1. Commas are US-style thousands separators, not a European decimal comma. If customers type `1,50` meaning 1.50, this fix reads it as 150. Nothing in the repo settles this; the change is wrong for that input if the assumption fails.
- **Risk and way back:** Inputs that previously raised now parse. Inferred: no caller relies on the exception, since none is in the repo beyond the tests. Undo: revert the one-line change in `shop/pricing.py:6`.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t .` (before the fix) → `FAILED (errors=2)`, both new tests raising `decimal.InvalidOperation` at `shop/pricing.py:7`.
  - V2: the same command after the fix, run three times → `Ran 6 tests … OK` each time.
  - V3: `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → `1200.50`, exit 0.
- **New tests:** `test_parses_thousands_separator` (`"1,200.50"`) and `test_parses_dollar_sign_with_thousands_separator` (`"$1,234,567"`). Wrong version: the pre-fix code, which raises at `shop/pricing.py:7`.
- **Unchecked:** Malformed input such as `"abc"` or `"1,2.3.4"` still raises `InvalidOperation` with no context, as before (charter rule 11 asks for a clearer error). I did not change that, since it wasn't requested. I did not run a linter or any other project checks beyond the unit tests, since none were visible in the repo.
- **Suggestions:** 1. Input validation: have `parse_price` raise a `ValueError` naming the bad input, so the calling code can show customers a clear message. This would stop a typo from surfacing as a raw `decimal` exception.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..40ad6d7 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -2,8 +2,8 @@ from decimal import Decimal, ROUND_HALF_UP
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
+    cleaned = text.strip().lstrip("$").replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..aec6d5c 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,12 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
