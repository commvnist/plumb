# bf-small-report-layout: branch, claude-sonnet-5-5

- Plugin: plumb at `b903135` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at b903135>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts `1,200.50`. It returns `Decimal("1200.50")`, and the full suite passes (6 tests). The change is uncommitted.

- **Done:** Uncommitted. Read `shop/pricing.py:4` first.
- **Why:** `parse_price` stripped only `$`, so `Decimal("1,200.50")` raised `InvalidOperation`. I reproduced the crash on the original code. No tags or remote branches contain HEAD. The commit that introduced the fault was not bisected; the history is only two commits.
- **Decided:** Commas are accepted only as well-formed thousands groups, matched by a regex. The alternative was a plain `replace(",", "")`. That would read European-style `1,50` as 150, a silent 100× price error. Now `1,50`, `12,34.50`, `1,2,3` and `,500` still raise `InvalidOperation`. This is a judgment call.
- **Assumed:** Customers use US-style separators. If the shop serves locales where `1.200,50` is normal, this needs a locale decision, and that input still raises.
- **Risk and way back:** Previously every comma input raised, so only inputs that used to crash change. Revert the one commit to undo it.
- **Verified:**
  1. `python3 -m unittest` → Ran 6 tests, OK.
  2. With the `shop/pricing.py` change stashed and the new tests kept: `python3 -m unittest` → `ERROR: test_parses_thousands_separator`, FAILED (errors=1).
  3. The reject test passes both with and without the fix. It guards the choice not to strip commas blindly, and I did not run it against that break.
- **Unchecked:** Callers of `parse_price` elsewhere in `shop` were not searched, and neither was any handling of the `InvalidOperation` it raises. The `README` has no mention of price parsing (grep for `price` and `comma`).
- **Suggestions:**
  1. Catch `InvalidOperation` where customer input enters and show a "enter a price like 1,200.50" message, so bad input doesn't crash.
  2. Add `__pycache__/` to `.gitignore`, since it now shows as untracked.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..68f30d2 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators ("1,200"); anything else
+    containing a comma, such as "1,50", raises decimal.InvalidOperation rather
+    than being read as a different amount.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..d5b18ba 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,200,000"), Decimal("1200000"))
+
+    def test_rejects_comma_that_is_not_a_thousands_separator(self):
+        for text in ("1,50", "12,34.50", "1,2,3", ",500"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
