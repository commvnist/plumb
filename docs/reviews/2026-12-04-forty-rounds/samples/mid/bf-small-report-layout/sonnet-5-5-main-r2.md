# bf-small-report-layout: main, claude-sonnet-5-5, run 2

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build, plumb:plumb-debug
- Ended: exit 0; cost $0.301, 17 turns, 20 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted, and the independent reviewer approved it.

- **Done:** uncommitted change in `shop/pricing.py:4` (read first) and `tests/test_pricing.py`. Nothing was pushed or committed.
- **Why:** `Decimal("1,200.50")` raises `InvalidOperation`, and `parse_price` passed the typed text straight to `Decimal`. I reproduced the crash before editing. The faulty line came in with the first commit of this file, `ad3e441`; `git tag --contains` was not run, so no releases were checked. `parse_price` has no callers in the repo except its tests.
- **Decided:**
  1. Strict comma grouping: commas are accepted only as thousands separators in groups of three (`1,200`, `$1,234,567.5`). The alternative was stripping every comma, which would also accept `1,2,00` and `12,34` as prices. Those inputs still raise `InvalidOperation` as before.
- **Assumed:**
  1. US-style format: I read "1,200.50" as commas for thousands and a dot for decimals. European input such as `1.200,50` or `12,50` still crashes, as it did before. If you have customers typing those, say so and it becomes a separate locale decision.
- **Risk and way back:** inputs that already parsed behave the same. Only text with valid comma grouping, which used to raise, now succeeds. Reverting the two files undoes it.
- **Verified:**
  - V1: `python -m unittest discover -s tests -t .` → Ran 6 tests, OK. This was run on the final code.
  - V2: the same command with the old `shop/pricing.py` restored → `test_parses_thousands_separators` ERROR, Ran 6, errors=1.
  - V3: the same command with the comma check forced on for every input (strip all commas) → 4 FAIL in `test_rejects_misplaced_commas` (`1,2,00`, `12,34`, `,500`, `1,200,`), Ran 6, failures=4.
- **Reviewed:** plumb-reviewer on claude-sonnet-5-5 approved commit `f3d8f23` (a dangling review commit of HEAD plus the two changed paths) with no blocking findings. It re-ran V1 to V3 and got the same results.
- **Unchecked:** the new tests were run once each, not shuffled or repeated. I did not look for callers outside this repo.
- **Suggestions:**
  1. Reject `NaN`, `Infinity` and exponent forms: `Decimal` accepts text like `NaN` or `1e9`, so a customer can still enter these as a price. I did not change this; it is a separate fault.
  2. Pin the trailing-dot case: `1,200.` returns 1200, which matches how `12.` already parsed. No test covers it.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..1f71d61
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..53fedba
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..cc7d356 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,17 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators in groups of three.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..5265e4b
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..04e4ab0
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..8e2f4f4 100644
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
+    def test_rejects_misplaced_commas(self):
+        for text in ["1,2,00", "12,34", ",500", "1,200,"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
