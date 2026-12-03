# bf-small-debug: head, claude-haiku-5-5, run 2

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.104, 33 turns, 35 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is in the working tree and not committed.

- **Cause:** `parse_price` passed the text straight to `Decimal()`, and a comma is not a decimal character, so `Decimal("1,200.50")` raised `InvalidOperation`.
- **Fix (`shop/pricing.py`):** commas are accepted only in standard thousands groups, and the `$` and surrounding spaces are stripped first. Misplaced commas such as `1,2`, `12,34` or `,500` raise `ValueError`. Stripping commas without that check would have turned `1,2` into 12 without any error.
- **Tests (`tests/test_pricing.py`):** a table test covers `1,200.50`, `$1,234,567`, `$ 1,200.50` and `999`; a second test checks that misplaced separators are refused. Both failed on the unfixed code, and the refusal test failed on its own `assertRaises` line for the no-validation wrong version.
- **Suite:** `python3 -m unittest` → `Ran 6 tests … OK`, run repeatedly.
- **Review:** the plumb-reviewer agent (Haiku 5.5) requested changes in round 1 for `$ 1,200.50`. I reproduced it, fixed it, and the reviewer approved in round 2 (commit `22a170f`), with no blocking findings.

**Decided (your call to overturn):**
1. Malformed comma input now raises `ValueError`. Before, it raised `InvalidOperation`, which is not a `ValueError` subclass. I found no caller that catches it.
2. European formats such as `1.200,50` are refused, not supported. Supporting them needs a locale decision the request doesn't give.

**Suggestions, not applied:**
1. Non-numeric input such as `"abc"` still raises `InvalidOperation`, not `ValueError`. This predates the change. Fix: catch `InvalidOperation` and re-raise `ValueError` with the text. This matters if a caller catches `ValueError` for bad input.

**Not done:** nothing is committed, and I haven't run the project's full check beyond `python3 -m unittest`. Say the word and I'll commit with a message that names the fix, rather than the review's placeholder subject.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..d67829b 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,21 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators must sit in groups of three, so "1,200.50" is accepted
+# and "1,2" (which could mean 12) is refused rather than guessed at.
+_GROUPED_AMOUNT = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises ValueError when a comma is not a standard thousands separator.
+    """
+    cleaned = text.strip().lstrip("$").strip()
+    if "," in cleaned:
+        if not _GROUPED_AMOUNT.fullmatch(cleaned):
+            raise ValueError(f"misplaced thousands separator in price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..59f2b40 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,23 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,234,567", Decimal("1234567")),
+            ("$ 1,200.50", Decimal("1200.50")),
+            ("999", Decimal("999")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_thousands_separators(self):
+        for text in ["1,2", "12,34", ",500", "1,2000"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
