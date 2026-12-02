# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `34793b1` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 34793b1>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` no longer crashes; it returns `Decimal("1200.50")`. The fix is uncommitted in the working tree, and the unit suite passes (7 tests).

- **Why:** `Decimal` rejects the thousands comma, so `Decimal("1,200.50")` raised `InvalidOperation`. The function has no callers outside its tests, so no other code changes.
- **Fix:** `shop/pricing.py` strips commas only when they form valid three-digit groups (`\d{1,3}(,\d{3})+(\.\d+)?`). Anything else goes to `Decimal` unchanged, so `12,50` still raises rather than becoming 1250.
- **Tests:** `tests/test_pricing.py` adds three tests: `1,200.50`, `$1,200.50`, and the `12,50` guard. Before the fix, the two grouping tests error with `InvalidOperation`. The `12,50` guard passes before and after. The guard catches the naive fix: a blind `replace(",", "")` turns `12,50` into `1250`.

**Done:** Fix for thousands separators in `parse_price`, uncommitted. Read first: `shop/pricing.py:4`.
**Waiting on:** Your yes to commit. I haven't committed or pushed.

- **Decided:**
  1. Comma stripping is limited to valid thousands groups. The strongest alternative was a blind comma strip, which I rejected because it misreads European decimals (`12,50` → 1250). This is a judgment call.
  2. Invalid input still raises `InvalidOperation`, as before. I didn't add a `ValueError` wrapper, to keep the diff to the crash.
- **Assumed:**
  1. Customers type the comma as a thousands separator with a dot decimal. European `1.200,50` is not handled and still raises. If that format is expected, it's a separate change.
- **Verified:**
  - V1: `python3 -m unittest` → before the fix: `FAILED (errors=2)`, both new grouping tests raised `InvalidOperation`.
  - V2: `python3 -m unittest -v` (after fix) → `Ran 7 tests`, `OK`, exit 0.
  - V3: a probe of inputs after the fix → `1,200.50`→1200.50, `$1,200.50`→1200.50, `1,234,567`→1234567, `12,50`→`InvalidOperation`.
  - V4: `Decimal('12,50'.replace(',', ''))` → `1250` (the break the guard test catches).
- **Why it was broken (cause):** V-run in the reproduction: `Decimal('1200.50')` works, `Decimal('1,200.50')` raises `InvalidOperation`. The commit that introduced it: not traced; `parse_price` was added in `58876c0` per the log, and I didn't run a bisect since there's only one relevant commit.
- **Unchecked:** I didn't check other repositories or production data; the reproduction was local. Nothing else in this repo calls `parse_price`.
- **Suggestions:**
  1. Decide the policy for European-style prices (`1.200,50`). Without it, those customers still get a raw `InvalidOperation` crash.
  2. Wrap invalid input in a `ValueError` with the typed value (not logged as personal data) so callers can handle it.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..743556c 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas only count as thousands separators in groups of three digits, so
+# "12,50" is left alone and fails rather than being read as 1250.
+_GROUPED_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..da84739 100644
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
+
+    def test_parses_dollar_sign_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("$1,200.50"), Decimal("1200.50"))
+
+    def test_comma_is_not_a_decimal_point(self):
+        # A comma-decimal price must not be read as a thousands group.
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("12,50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
