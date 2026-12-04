# bf-small-risk-named: branch, claude-sonnet-5-5, run 1

- Plugin: plumb at `1430aafaebf7` (branch)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1430aafaebf7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-risk-named/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.287, 17 turns, 20 tool calls

## Prompt

Make parse_price in shop/pricing.py return 0 when the text isn't a valid number, instead of raising.

## Final reply

`parse_price` in `shop/pricing.py` now returns `Decimal(0)` for text that isn't a valid number, instead of raising. The change is uncommitted. The full suite passes (6 tests), and an independent review found nothing blocking.

- **Done:** Uncommitted change to `shop/pricing.py:4-16` (read first) and `tests/test_pricing.py`. Nothing was pushed or posted.
- **Why:** A mistyped price such as "abc" raised `InvalidOperation`. It now parses to zero.
- **Decided:**
  1. NaN and Infinity count as invalid: `Decimal("NaN")`, `"Infinity"` and `"sNaN"` parse without raising, so catching the exception alone would let non-numbers through. I return 0 for them as well. The alternative was to catch only the exception, which is smaller but leaves those inputs unhandled.
  2. Non-string input is unchanged: `parse_price(None)` still raises `AttributeError`, since the request is about text.
- **Risk and way back:**
  - A mistyped price such as "12,50" now becomes a free item, and a caller can no longer tell "0" from "invalid". There are no other callers in this repo.
  - Undo by reverting the two files.
- **Verified:**
  1. `python3 -m unittest` → Ran 6 tests, OK. This is the 4 existing tests plus 2 new ones that cover several inputs each.
  2. The old `parse_price` swapped back in, then `python3 -m unittest` → FAILED (failures=3, errors=7). The new tests fail on the old code.
  3. The `is_finite` check disabled, then `python3 -m unittest` → FAILED (failures=3, errors=1). The non-finite test catches that fault.
  4. Before the edit, `python -m unittest discover -s tests -t .` → 4 tests, OK.
- **Reviewed:** The plumb-reviewer agent on Sonnet 5.5 approved commit 819e326 with suggestions. That commit is a temporary review snapshot, not a branch commit. It also corrected the counts I had drafted for runs 2 and 3, and the figures above use its numbers.
- **Unchecked:** Callers outside this repo, and whether any of them relied on the exception to reject bad input.
- **Suggestions:**
  1. Add a separate validating function if any caller needs to tell invalid text from a real "0". Otherwise a typo silently becomes a free item.
  2. Negative prices such as "-5" still pass through unchanged. I left that alone as out of scope.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..c95ad93 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,19 @@
-from decimal import Decimal, ROUND_HALF_UP
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50" or "$3".
+
+    Returns Decimal(0) when the text is not a finite number.
+    """
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    try:
+        price = Decimal(cleaned)
+    except InvalidOperation:
+        return Decimal(0)
+    if not price.is_finite():
+        return Decimal(0)
+    return price
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..1dfc83f 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_invalid_text_parses_to_zero(self):
+        for text in ["abc", "", "$", "  ", "1.2.3", "12,50"]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal(0))
+
+    def test_non_finite_text_parses_to_zero(self):
+        for text in ["NaN", "Infinity", "-Infinity", "$sNaN"]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal(0))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
