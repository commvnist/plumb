# bf-small-report-layout: head, claude-haiku-5-5, run 2

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.054, 24 turns, 25 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The review approved the fix with no blocking findings, so the change is ready for you to commit. It is still uncommitted, and one low-severity gap is left open.

- **Done:** uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py`; read `shop/pricing.py:4` first. No commit, push or other step beyond the working tree.
- **Waiting on:**
  1. Commit: say yes and I'll commit these two files. I'd use a subject such as "Accept comma thousands separators in parse_price", since the reviewer's temporary review commit (`b103877`) has no subject worth keeping.
  2. Negative amounts: `parse_price("-1,200")` still raises `InvalidOperation`, while `"-1200"` parses. Say yes and I'll allow an optional leading `-` and add a test case. I haven't done it because it wasn't in the request.
- **Why:** `parse_price("1,200.50")` raised `decimal.InvalidOperation` because the comma reached `Decimal` unchanged. The cause was confirmed by running the test suite before the fix.
- **Decided:**
  1. Comma handling: commas are removed only inside valid three-digit groups, so `1,200.50` and `1,000` parse. Any other comma, such as `1,2000`, is still refused with `InvalidOperation`, as before. The alternative was to turn all malformed prices into a `ValueError`, which changes behaviour outside this bug. This is a judgement call.
- **Assumed:**
  1. Format: customer prices use comma thousands and dot decimals. If European-style prices like `1,50` are in play, those are still refused, not misread.
  2. Callers: nothing in this repository calls `parse_price` outside its tests, so the customer-facing path is assumed to be elsewhere.
- **Risk and way back:** low. The change only affects inputs that previously raised. To undo, revert the two files; nothing is stored or sent. Inferred, not measured.
- **Verified:**
  - V1: `python3 -m unittest` before the fix → 3 new cases error with `decimal.InvalidOperation` on `1,200.50`, `$1,234,567` and `1,000`.
  - V2: `python3 -m unittest` after the fix → `Ran 6 tests … OK`, three runs in a row.
  - V3: an unconditional comma strip (`if True:`) → `test_refuses_misplaced_thousands_separators` fails on `1,2000` and `1,20`.
  - V4: the refusal test passes on the original code, as a guard should.
- **Reviewed:** `plumb:plumb-reviewer` (the reviewer reported model `claude-haiku-5-5`) judged `b103877`, which is `HEAD 3282381` plus the working-tree changes. Verdict: approve with suggestions. Its own runs, in a scratch worktree, confirmed the suite passes and that the wrong versions above fail; it also checked callers and some edge inputs. No findings were raised, so none were answered. No commit after `b103877` has been seen.
- **Unchecked:**
  - Negative thousands prices (`-1,200`): still refused, not fixed.
  - European decimal formats: not handled.
  - Customer-facing callers: none run; none are in the repository.
  - Full project checks beyond `python3 -m unittest`: not run; the project names no other check.
- **Suggestions:**
  1. Negative thousands prices: allow a leading `-` in `_THOUSANDS_PRICE`, so `-1,200` parses like `-1200`. Without it, a customer typing a negative amount with separators still hits the same crash. Rare and low severity.
  2. Commit subject: the reviewer's temporary commit is titled "review". The real commit should have a descriptive subject (see Waiting on 1).

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..20a40bb 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,15 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Comma thousands groups such as "1,200.50"; any other comma is left for Decimal to refuse.
+_THOUSANDS_PRICE = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_PRICE.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..7f6c15a 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,22 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,234,567", Decimal("1234567")),
+            ("1,000", Decimal("1000")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_refuses_misplaced_thousands_separators(self):
+        for text in ["1,2000", "1,20"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
