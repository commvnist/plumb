# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `b903135` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b903135>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` no longer crashes; it returns `Decimal("1200.50")`. The fix is uncommitted in `shop/pricing.py`, with three new tests in `tests/test_pricing.py`. Start reading at `shop/pricing.py:4`.

- **Done:** Fix `parse_price` to accept thousands separators. Uncommitted. Read `shop/pricing.py:4` first.
- **Waiting on:** Your yes on the one judgment call under Decided (malformed commas now raise `ValueError`). Commit, if you want it.
- **Why:** `parse_price` passed the raw text to `Decimal`, which rejects commas. A customer typing `1,200.50` got `decimal.InvalidOperation`. Nothing else in the repo calls `parse_price` (`grep parse_price` finds only the module and its tests), so the only exposure is wherever the customer-facing form calls it from outside this repo.
- **Decided:**
  - Commas are stripped only when they sit in groups of three (`1,200`, `1,000,000`). The alternative was to strip every comma, but that would silently read `12,50` as `1250`, a 100× error. Rejecting it with `ValueError` was chosen instead. Judgment call.
  - I assumed the dot is the decimal point, as the existing docstring and tests already do. Comma-decimal input is not supported.
- **Assumed:** Customers use US-style formatting. If the form also takes European input like `12,50`, it will now get a `ValueError`, not a price. Costly to be wrong: a wrong guess here means wrong charges, so confirm this before relying on it.
- **Risk and way back:** Behaviour changes only for inputs with commas, which used to crash. Revert the commit to undo. Callers outside this repo must handle `ValueError` for malformed input; I can't see them.
- **Verified:**
  - V1: `cd work && python3 -m unittest tests.test_pricing` before the fix → `ERROR` ×3 (`decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`), `FAILED (errors=3)`
  - V2: same command after the fix → `Ran 7 tests`, `OK`
  - V3: `python3 -m unittest discover -s tests -t .` after the fix → `Ran 7 tests`, `OK`
  - V4: `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → `1200.50`
  - New tests and their breaks: `test_parses_thousands_separator` and `test_parses_dollar_sign_with_thousands_separators` fail on the original `parse_price` (V1, the same `InvalidOperation`). `test_rejects_misplaced_separator` fails on the original as well, because the original raises `InvalidOperation`, not `ValueError`. It guards the new rejection path, so it also fails on any version that strips all commas and returns `1250` (not run).
- **Reviewed:** none ran.
- **Unchecked:** The customer-facing caller outside this repo. Whether the form shows the `ValueError` message to the customer. Whether any stored prices were already written from the old comma-stripping path (the old code never wrote, since it crashed).
- **Suggestions:**
  - Catch `ValueError` where `parse_price` is called from the form and show the customer a message, so bad input doesn't become a 500. Prevents the same crash reappearing as a different error.
  - Decide whether to accept comma-decimal input for non-US customers before launch. Prevents a silent 100× price error if that input arrives.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..5ae612c 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,21 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators in groups of three, e.g. "1,200.50" or "1,000,000".
+_GROUPED_AMOUNT = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators; anything else with a
+    comma (e.g. "12,50") raises ValueError.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED_AMOUNT.fullmatch(cleaned):
+            raise ValueError(f"invalid price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..e9dfe48 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("$1,000,000"), Decimal("1000000"))
+
+    def test_rejects_misplaced_separator(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("12,50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
