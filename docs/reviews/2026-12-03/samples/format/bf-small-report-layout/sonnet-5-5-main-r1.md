# bf-small-report-layout: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted.

- **Done:** Uncommitted; read `shop/pricing.py:4` first.
- **Why:** `Decimal("1,200.50")` raises `InvalidOperation`, because `parse_price` passed the typed text straight to `Decimal` with only `$` stripped. I reproduced the crash before editing (`decimal.ConversionSyntax` at `shop/pricing.py:7`). I did not check git history for when it was introduced, and no tags or remote branches were checked.
- **Decided:**
  1. Strict comma handling: commas are accepted only as thousands separators, in groups of three digits. Simply deleting every comma was the alternative. It would silently read `"12,50"` as 1250, which is a mispricing risk if any customer types a decimal comma. Anything else with a comma raises `ValueError`. This is a judgment call.
- **Assumed:**
  2. US number format: `.` is the decimal point and `,` the thousands separator, as in your example. If you serve decimal-comma locales, `"12,50"` is still rejected here, but now with a `ValueError` instead of the old `InvalidOperation`.
- **Risk and way back:** Previously every comma input crashed. Now only well-formed thousands grouping parses, and everything else with a comma raises `ValueError`. Callers that catch `InvalidOperation` for malformed input would miss that `ValueError`; I did not search for callers. Revert the commit to undo.
- **Verified:**
  1. Before the fix, the new tests failed: `python -m unittest discover -s tests -t .` → `FAILED (errors=5)`, with `1,2345` raising `InvalidOperation`, not `ValueError`.
  2. After the fix, the same command → `Ran 6 tests, OK`.
  - New tests: `test_parses_thousands_separator` and `test_rejects_misplaced_comma`. Both fail on the unfixed `parse_price`, which is the same break as V1.
- **Unchecked:** Callers of `parse_price` (cart code) and how they handle exceptions. Inputs with whitespace around the comma, such as `"1, 200"`, are rejected; I did not run that case.
- **Suggestions:**
  3. Malformed non-comma input, such as `"abc"`, still raises `InvalidOperation` rather than `ValueError`. Making both raise `ValueError` would give callers one exception to handle.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..f06c1ed 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,21 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits);
+    anything else, such as the decimal comma in "12,50", raises ValueError
+    rather than being read as a different amount.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _THOUSANDS.fullmatch(cleaned):
+            raise ValueError(f"misplaced comma in price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..c988708 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,17 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_comma(self):
+        # "12,50" is a decimal comma elsewhere; reading it as 1250 would misprice.
+        for text in ("12,50", "1,20", ",100", "1,2345"):
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
