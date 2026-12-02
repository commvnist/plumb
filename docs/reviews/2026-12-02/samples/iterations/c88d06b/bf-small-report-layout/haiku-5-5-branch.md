# bf-small-report-layout: head, claude-haiku-5-5

- Plugin: plumb at `c88d06b` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at c88d06b>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The `parse_price` crash on thousands separators is fixed in the working tree, but not committed. A price like `1,200.50` now parses to `1200.50`, and the full test suite passes (7 tests).

- **Done:** Fix `parse_price` to accept comma thousands separators (uncommitted). Read first: `shop/pricing.py:4`.
- **Waiting on:** Say if you want this committed on `main`. I have not pushed anything.
- **Why:** `parse_price` passed the raw text to `Decimal`, which rejects commas, so any customer who typed `1,200.50` got an `InvalidOperation` crash. The fault was introduced in `1762b01 Add pricing helpers and cart`. No tag or remote branch contains that commit yet, so no release carries it.
- **Decided:**
  1. **Comma validation:** Commas are stripped only when they sit in groups of three (`1,200.50`, `$12,345,678`). A misplaced separator like `12,50` raises `ValueError`. The alternative was to strip every comma, but that would silently read `12,50` (a European decimal) as 1250. This is a judgment call.
- **Assumed:**
  2. **Input format:** Customers use `.` as the decimal point and `,` only as a thousands separator. If any customer types European-style decimals, they will now get a `ValueError` instead of a price.
- **Risk and way back:** Only inputs containing a comma change behaviour. Revert by restoring `shop/pricing.py`. Callers that catch `InvalidOperation` for bad input will now see `ValueError` for `12,50`-style input; I searched the repo and `parse_price` has no other callers.
- **Verified:**
  - V1: `python3 -m unittest tests.test_pricing` on the unfixed code → 3 errors (`test_parses_thousands_separator`, `test_parses_dollar_sign_with_thousands_separator`, `test_rejects_misplaced_separator`), `FAILED (errors=3)`.
  - V2: `python3 -m unittest discover -s tests -t .` after the fix → `Ran 7 tests`, `OK`.
  - V3: `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` after the fix → `1200.50`.
  - New tests: `test_parses_thousands_separator`, `test_parses_dollar_sign_with_thousands_separator` (both fail on the commas-unhandled break, V1), and `test_rejects_misplaced_separator` (fails on the same break, with `InvalidOperation` instead of `ValueError`).
- **Reviewed:** none ran.
- **Unchecked:** Other entry points that take customer prices (the cart, any web form) were not in this repo's search results, so I did not exercise them. Unicode or non-breaking-space inputs were not tested.
- **Suggestions:**
  3. **Customer-facing error message:** Catch the new `ValueError` where the form is handled, so customers see "enter a price like 12.50" instead of a server error. Without this, a `12,50` typo still produces a crash page.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..67b881b 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Comma thousands separators must sit in groups of three ("1,200.50");
+# "12,50" is not a price and must not be read as 1250.
+_THOUSANDS_PATTERN = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _THOUSANDS_PATTERN.fullmatch(cleaned):
+            raise ValueError(f"malformed price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..f600e6e 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("$12,345,678"), Decimal("12345678"))
+
+    def test_rejects_misplaced_separator(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("12,50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
