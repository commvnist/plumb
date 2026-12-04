# bf-small-report-layout: branch, claude-sonnet-5-5, run 2

- Plugin: plumb at `1430aafaebf7` (branch)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1430aafaebf7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-debug, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.589, 23 turns, 26 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing, and a comma anywhere other than a proper thousands position is still rejected. The change is uncommitted. I did not send the tightened version back to the reviewer; its last read was of the first version.

- **Done:** uncommitted fix at `shop/pricing.py:4`, with tests in `tests/test_pricing.py`.
- **Waiting on:** 1. Commit: say if you want me to commit the change.
- **Why:** `parse_price` passed the text straight to `Decimal`, which rejects commas, so any price with a thousands separator raised `InvalidOperation`. The function has had this code since its first commit, `1e3d96e`; there are no tags and no other branches to carry the fix to.
- **Decided:**
  1. Strict comma handling: commas are accepted only as proper thousands groups (`1,200`, `1,234,567.89`). Input like `12,50` still raises `InvalidOperation`, because stripping every comma would turn `12,50` into 1250 and charge a customer the wrong amount without any error.
  2. Reviewer's blocking finding: my first version only checked the part before the decimal point, so `1,200.5,5` was read as `1200.55`. I anchored the match to the whole string and added those inputs to the test.
- **Assumed:** 1. US-style grouping (comma for thousands, period for decimals), as in your example. A shop that also takes `1.200,50` would need a separate change. 2. Callers handle `InvalidOperation` for malformed input, as they did before.
- **Risk and way back:** Previously crashing inputs now parse; inputs that parsed before behave the same. Reverting the one change restores the old behaviour.
- **Verified:**
  - V1: `python3 -m unittest` with the first version of the tests, before the fix → `FAILED (errors=1)`, from `test_parses_thousands_separator` raising `InvalidOperation`.
  - V2: `python3 -m unittest` with the extra malformed inputs, against the first fix → `FAILED (failures=2)`, for `1,200.5,5` and `1,200.5,00`.
  - V3: `python3 -m unittest` against the final code → `Ran 6 tests`, `OK`.
- **Reviewed:** the plumb-reviewer agent (Sonnet 5.5) read the first version and asked for changes on the comma-after-decimal case. I fixed it and V2 and V3 cover it, but the agent has not seen the final code. The agent also ran `git stash` in this tree to reproduce the bug; `git status` after showed the same two modified files, so nothing was lost.
- **Unchecked:** Whether the code that takes customer input catches `InvalidOperation`; I did not trace it. `parse_price` doesn't round, so an input like `1,200.500` keeps its extra digit. I didn't probe `NaN`, `Infinity` or exponent forms, which `Decimal` accepts and which predate this change.
- **Suggestions:**
  1. Add a `.gitignore` for `__pycache__/`; two untracked directories of it are sitting in the tree.
  2. Add boundary cases to the tests: `1,000`, `999` and `$ 1,200.50`.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..ab68338 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_GROUPED_NUMBER = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits);
+    anything else, such as "12,50", raises decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_NUMBER.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..6d12e6c 100644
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
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_separator(self):
+        # "12,50" must not silently become 1250.
+        for text in ("12,50", "1,20", ",100", "1,2000", "1,200.5,5", "1,200.5,00", "1,200,"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
