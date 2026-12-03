# bf-small-debug: head, claude-sonnet-5-5, run 2

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb, plumb:plumb-review, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.460, 17 turns, 18 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted in `shop/pricing.py` and `tests/test_pricing.py`.

- **Done:** uncommitted fix in `shop/pricing.py:4`; the new tests are in `tests/test_pricing.py`.
- **Why:** `parse_price` passed the typed text straight to `Decimal`, which rejects commas, so any price with a thousands separator raised `decimal.InvalidOperation`. I reproduced this on the old code (V1). History has no earlier version: both commits predate the fault, so the first commit introduced it. No tags or release branches exist.
- **Decided:**
  1. Commas accepted only as thousands grouping: a comma is removed only when the whole string is correctly grouped (`1,200.50`, `$1,234,567`). The alternative was stripping every comma. That would silently turn a European-style "1,50" into 150, a wrong price with no error, so such input still raises as before.
- **Assumed:**
  1. US-style separators: I read customers' input as US-style (comma for thousands, dot for decimal). If you need "1.200,50" or "1,50" to parse, that is a separate locale change.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` on the old code → `decimal.InvalidOperation: ConversionSyntax`.
  - V2: `git stash push shop/pricing.py -q && python3 -m unittest` → Ran 6 tests, FAILED (errors=1). This is the new tests against the old code.
  - V3: `python3 -m unittest` with the fix → Ran 6 tests, OK. The baseline before my edits was 4 tests, OK.
  - V4: `python3 -c "from shop import pricing as p; print(p.parse_price('1,200.50'))"` → `1200.50`.
- **Reviewed:** the plumb-reviewer agent (Sonnet 5.5) approved the uncommitted diff over 5cb3598 with no blocking findings. Its probes found nothing wrong, and it found no other callers in the repo.
- **Unchecked:** callers outside this repo, and the dead-input fix: whether the crash customers saw came from an external caller I can't see. I did not measure what the crash already did (step 4): nothing in this repo stores or logs parsed prices.
- **Suggestions:**
  1. Handle bad input at the caller: a customer who types "1,50" or "1.200,50" still gets an unhandled `InvalidOperation`. Catching it where the input is read, and showing a message, avoids another crash.
  2. Pin the trailing-dot case: "1,200." is accepted today and no test covers it. Add one only if that behaviour is intended.
  3. Ignore `__pycache__/`: untracked `__pycache__/` directories appeared from running the tests. A `.gitignore` entry would keep them out of commits; I left it out as a separate change.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..c55b146 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators; any other use, such as
+    "1,50", raises decimal.InvalidOperation rather than reading as 150.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..98287f0 100644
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
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_comma_that_is_not_thousands_separator(self):
+        for text in ("1,50", "12,34.5", ",500", "1,2000"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
