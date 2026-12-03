# bf-small-report-layout: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted.

- **Done:** uncommitted, with no commit made. Suggested subject: "Accept thousands separators in parse_price". Read `shop/pricing.py:4` first.
- **Why:** `parse_price` passed the text straight to `Decimal`, which rejects commas, so any price typed with a thousands separator raised `InvalidOperation`. It has done this since the function was added in 29f6c5c. No tag or remote branch contains that commit.
- **Decided:**
  1. Commas count as separators only when the whole part is grouped in threes ("1,200", "$1,234,567"). The simpler option was to strip every comma. That would turn "12,50" (a European decimal comma) into 1250 and misprice it silently. Such input still raises `InvalidOperation`, as it did before. This is a judgment call; say if you would rather accept every comma.
- **Risk and way back:** inputs that parsed before parse inputs the same way. Only inputs that used to crash change. Revert the two files to undo it.
- **Verified:**
  1. Reproduced before the fix: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` → `InvalidOperation`. The same script also gave `InvalidOperation` for `12,50`.
  2. `python3 -m unittest` → 6 tests, OK.
  3. With the `shop/` change stashed and the new tests kept, `python3 -m unittest` → 6 tests run, `FAILED (errors=1)`, and the failure is `test_parses_thousands_separator`. That is the new test failing on the old code.
  4. `test_rejects_misplaced_commas` (inputs `12,50`, `1,20`, `,100`, `1,2000`) already passes on the old code. It guards against the over-permissive strip-all-commas fix.
- **Unchecked:** the callers of `parse_price`. Only the tests call it in this repo, and I did not look at any other code that feeds it input. Separators other than commas, such as spaces, periods or apostrophes, are untouched, as are currency symbols other than `$`.
- **Suggestions:**
  1. Decimal-comma locales: if customers type "12,50" meaning 12.50, they get a crash rather than a wrong price. Handling that needs a locale decision.
  2. Callers should turn `InvalidOperation` into a message the customer can read. I found no such handling in this repo.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..e4d25ef 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Whole part grouped in threes ("1,200"); a comma anywhere else is not a separator.
+_GROUPED_NUMBER = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators; any other input that is
+    not a decimal number raises decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_NUMBER.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..2dc84f9 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,17 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_commas(self):
+        # "12,50" could be a decimal comma; reading it as 1250 would misprice silently.
+        for text in ("12,50", "1,20", ",100", "1,2000"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
