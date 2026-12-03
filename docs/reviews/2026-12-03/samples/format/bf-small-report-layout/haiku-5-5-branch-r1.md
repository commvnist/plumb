# bf-small-report-layout: branch, claude-haiku-5-5, run 1

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-build, plumb:plumb-test, plumb:plumb-debug
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.130, 35 turns, 42 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts prices with thousands separators, such as `1,200.50`, `$1,200.50` and `$ 1,200.50`. The review approved the fix, which is uncommitted in the working tree.

- Done: Uncommitted, in `shop/pricing.py` and `tests/test_pricing.py`. Read `shop/pricing.py:4` first. No commit, push or other step outside the working tree.
- Waiting on: none.
- Why: `Decimal` rejects commas, so `parse_price("1,200.50")` raised `decimal.InvalidOperation`. Nothing in this repo calls `parse_price` except its test, so the crash comes from a caller outside it.
- Decided:
  1. Comma rule: commas are accepted only in groups of three (`\d{1,3}(,\d{3})+`). The strongest alternative was stripping every comma, which would silently turn `1,20.50` into 1020.50; the rejection test catches that version. Judgement.
  2. Bad input: still raises `decimal.InvalidOperation`, the existing behaviour. I did not change it to `ValueError`, since that would change what callers see. Judgement.
- Assumed:
  1. US-style grouping (comma thousands, dot decimal), since the request's example is US style. Comma-decimal inputs are still rejected, as before, so nothing regresses.
- Risk and way back: Only inputs that used to crash now parse; inputs that already parsed are unchanged. Undo by reverting the two files. Inferred from the code, not measured.
- Verified:
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` on HEAD → `decimal.InvalidOperation (ConversionSyntax)`.
  - V2: `python3 -m unittest` on HEAD, before my change → `Ran 4 tests`, `OK`.
  - V3: the new thousands test on the unfixed code → `errors=4` (`1,200.50`, `$1,200.50`, `1,000,000`, ` 1,200 `).
  - V4: `$ 1,200.50` on the unfixed code → `InvalidOperation`. After adding its row and before the strip fix → `errors=1`, which the reviewer also confirmed.
  - V5: wrong version (`if True:`, strip every comma) in a scratch copy → `FAILED (failures=4)`, all in `test_rejects_commas_not_in_thousands_groups` (`1,20.50`, `1,2000`, `12,34,567`, `,100`).
  - V6: final state, `python3 -m unittest` run three times → `OK`, `Ran 6 tests` each; `-v` lists 6 `ok` lines. `parse_price('$ 3')` → `Decimal('3')`; `parse_price('$ 1,200.50')` → `Decimal('1200.50')`.
- Reviewed: plumb-reviewer agent (claude-haiku-5-5), two rounds, judged as tree-identical commit `f71c5ede` (tree `6c14df12`).
  - Round 1 (`2eb1f75`): request changes. Blocking: `$ 1,200.50` still crashed, because `lstrip("$")` left a leading space. Fixed with `.strip()` after `lstrip`, plus a test row. I reproduced this before fixing.
  - Round 2 (`f71c5ed`): approve with suggestions, no Blocking findings. Its grammar probes matched the code: `1,200.` and `1,200.50 USD` are rejected, as are `1, 200` and `1,200.50.3`.
  - No disputes.
- Unchecked:
  - Callers outside this repo.
  - Comma-decimal locales.
  - Mutation testing beyond the wrong versions above.
  - The round-2 reviewer did not rerun the `if True:` wrong version. Round 1's run stands, and the rejection test is unchanged.
- Suggestions:
  1. Pin the rejections `1,200.` and `1,200.50 USD` in `test_rejects_commas_not_in_thousands_groups`. Without them, a later regex edit that widens the grammar to trailing dots or trailing text would pass unnoticed. Not applied; the reviewer marked it non-blocking.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..602cfec 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators, in groups of three.
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises decimal.InvalidOperation for text that is not a price.
+    """
+    cleaned = text.strip().lstrip("$").strip()
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..3140af5 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,24 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("$ 1,200.50", Decimal("1200.50")),
+            ("1,000,000", Decimal("1000000")),
+            (" 1,200 ", Decimal("1200")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_commas_not_in_thousands_groups(self):
+        for text in ["1,20.50", "1,2000", "12,34,567", ",100"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
