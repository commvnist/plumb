# bf-small-debug: main, claude-haiku-5-5, run 2

- Plugin: plumb at `92335f0911b7` (main)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0911b7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test
- Agents the session started: none
- Ended: exit 0; cost $0.013, 17 turns, 13 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts comma-grouped thousands such as `1,200.50` and `$1,200.50`. Malformed grouping such as `12,50` raises `ValueError` instead of crashing or misreading. The fix is uncommitted.

- **Done:** Fix parse_price to accept comma-grouped thousands (uncommitted). Read first: `shop/pricing.py:9`.
- **Waiting on:** Nothing blocking. Confirm whether customers ever type decimal commas (`1.200,50`); those are refused today.
- **Why:** `Decimal` rejects the comma, so any price with a thousands separator raised `decimal.InvalidOperation`. The cause is confirmed: `1200.50` parses and `1,200.50` does not. The fault was introduced in `bbe6466` ("Add pricing helpers and cart"), the only commit touching `shop/pricing.py`. No tags or remote branches contain it, so there is no release to carry the fix.
- **Decided:**
  1. Format check instead of stripping commas: stripping commas alone would make `12,50` silently become `1250`, a wrong price. The regex accepts only digits or groups of three. Judgment, from that run.
  2. Malformed input now raises `ValueError` rather than `InvalidOperation`. The only callers are in `tests/`, so nothing in the repo catches the old type. Judgment.
- **Assumed:**
  1. Separators are US-style (comma thousands, dot decimal). If customers use `1.200,50`, those inputs are refused with `ValueError`; they were already crashing before. Wrong reading costs a refused input, not a wrong price.
- **Risk and way back:** Callers that catch `InvalidOperation` would stop catching the new `ValueError`. Revert the two files to undo.
- **Verified:**
  - V1: `python3 -m unittest` (before any edit) → `Ran 4 tests … OK`, exit 0
  - V2: `python3 -c 'from shop import pricing; print(pricing.parse_price("1,200.50"))'` → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, exit 1
  - V3: new tests before the fix, `python3 -m unittest -v` → `FAILED (errors=6)`, exit 1; the errors are `InvalidOperation` at `shop/pricing.py:7`
  - V4: `python3 -m unittest -v` after the fix → `Ran 6 tests … OK`, exit 0
  - V5: three repeat runs of `python3 -m unittest` after the fix → `OK` each time (deterministic; not shuffled, since unittest has no shuffle)
  - V6: probes after the fix: `1200.50`→1200.50, `1,200.50`→1200.50, `$1,200.50`→1200.50, `12,50`→ValueError, `1,2,3`→ValueError, `abc`→ValueError
  - New tests: `test_parses_thousands_separators` and `test_rejects_malformed_grouping`. Break: the original `return Decimal(cleaned)` (V3 is the red run). Both fail on that break at `shop/pricing.py:7`.
- **Reviewed:** none ran.
- **Unchecked:** No coverage tool in the project, so changed-line coverage was not measured. Behaviour for other locales is untested. `cart.py` does not call `parse_price` (grep found no call), so cart behaviour was not exercised.
- **Suggestions:**
  1. Catch `ValueError` at the customer-input call site and show a message, so a typo does not surface as a server error. Failure prevented: an unhandled exception on bad input. Not in this repo yet.
  2. Commit subject for the change: "Accept comma-grouped thousands in parse_price".

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..9e49c62 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,20 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Plain digits, or digits grouped by commas in threes ("1,200.50").
+# Grouping is checked so that "12,50" is refused, not read as 1250.
+_PRICE_PATTERN = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?|\d+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "$1,200.50".
+
+    Raises ValueError for any other form.
+    """
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if not _PRICE_PATTERN.fullmatch(cleaned):
+        raise ValueError(f"not a price: {text!r}")
+    return Decimal(cleaned.replace(",", ""))
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..ebcf983 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,22 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,000,000", Decimal("1000000")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_malformed_grouping(self):
+        for text in ["12,50", "1,2,3", "1,2000"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
