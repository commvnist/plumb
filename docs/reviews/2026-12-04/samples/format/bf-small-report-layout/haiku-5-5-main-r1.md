# bf-small-report-layout: main, claude-haiku-5-5, run 1

- Plugin: plumb at `92f468d57b8c` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92f468d57b8c>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build, plumb:plumb-debug
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.133, 29 turns, 40 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The fix for `1,200.50` and `$ 1,200.50` is done and approved by the independent reviewer. It is still uncommitted.

- **Done:** Uncommitted. The change is in `shop/pricing.py` and `tests/test_pricing.py`. Read `shop/pricing.py:11` first. Nothing was committed, pushed or changed outside the working tree. Review commit `b69e5c4` exists only as an unreferenced object, built with a temporary index.
- **Waiting on:** 1. Commit: say yes and I will commit the two files with plumb-ship, so the work can go to review as a normal branch change. Nothing is committed or pushed until you say so. 2. Suggestions below: say which, if any, you want applied.
- **Why:** Customers typing a grouped price crashed `parse_price` with `decimal.InvalidOperation`. Reproduced with `parse_price('1,200.50')` on `691205b`, which exits 1 at `shop/pricing.py:7`. The fault was introduced in `d860a57`.
- **Decided:**
  1. Comma grouping: commas are accepted only in groups of three digits. Misplaced commas (`1,20.50`, `1,2,3`, `1234,567`) are still refused with `InvalidOperation`. Stripping every comma would silently misread malformed input.
  2. Dollar sign plus space (`$ 1,200.50`) is accepted, matching the existing `$ 1200.50`. This was the blocking finding in review round 1.
- **Assumed:**
  1. `,` is the thousands separator and `.` the decimal point. Comma-decimal input such as `12,50` is refused, not read as 1250.
- **Risk and way back:** Only the parser changes, so reverting the commit undoes it. Inferred: no other callers of `parse_price` exist, based on one grep of the repository.
- **Verified:**
  - V1: `python3 -m unittest -v` at `b69e5c4` → exit 0, Ran 6 tests, OK. Repeated three times, each OK.
  - V2: probes at `b69e5c4`: `$ 1,200.50`→1200.50, `$ 1200.50`→1200.50, `1,200.50`→1200.50, ` 1,200.50 `→1200.50, `$1,200.50`→1200.50, `1,200 `→1200, `$3`→3, `12.50`→12.50. `12,50`, `1,20.50`, `1,200.`, `-1,200` raise `InvalidOperation`.
  - V3: the `$ 1,200.50` test row errors on the pre-fix code (`54e3dc7`): FAILED (errors=1).
  - V4: wrong version with the second `.strip()` removed → the same test errors on `$ 1,200.50`.
  - V5: wrong version with the grouping check disabled (strips every comma) → the refusal test fails on `1,20.50`, `1,2,3`, `1234,567`.
- **Reviewed:** The independent reviewer (plumb-reviewer agent, on `claude-haiku-5-5`) gave verdict approve with suggestions on `b69e5c4`, round 2. It withdrew the round 1 blocking finding. No open disputes.
- **Unchecked:**
  - The repository has no callers of `parse_price`, so how the storefront handles `InvalidOperation` for refused input is unseen.
  - Other Python versions and the default Decimal context were not checked.
- **Suggestions:**
  1. Simplify the branch: the misplaced-comma path and the tail both call `Decimal(cleaned)`. Writing `if "," in cleaned and _GROUPED_DIGITS.fullmatch(cleaned): cleaned = cleaned.replace(",", "")` keeps the behaviour with one return. Prevents the two copies drifting apart.
  2. Negative grouped prices: `-1,200` raises while `-1200` is accepted by `Decimal`. If negative prices can be typed, the regex should allow a leading sign. Prevents a crash on a sign the ungrouped form already accepts.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..119ad0a 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators are accepted only in groups of three digits ("1,200.50");
+# Decimal rejects them, so they are removed after this check.
+_GROUPED_DIGITS = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
+    cleaned = text.strip().lstrip("$").strip()
+    if "," in cleaned:
+        if not _GROUPED_DIGITS.fullmatch(cleaned):
+            return Decimal(cleaned)  # raises InvalidOperation for misplaced commas
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..e4c95a0 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,23 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,000,000", Decimal("1000000")),
+            ("$12,345", Decimal("12345")),
+            ("$ 1,200.50", Decimal("1200.50")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_refuses_misplaced_thousands_separators(self):
+        for text in ["1,20.50", "1,2,3", "1234,567"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
