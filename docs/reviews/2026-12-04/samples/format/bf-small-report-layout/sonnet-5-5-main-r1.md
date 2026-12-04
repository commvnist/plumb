# bf-small-report-layout: main, claude-sonnet-5-5, run 1

- Plugin: plumb at `92f468d57b8c` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92f468d57b8c>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.556, 17 turns, 20 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing, and the independent review approved it with no blocking findings. The change is uncommitted, and I haven't committed it because you didn't ask.

- **Done:** uncommitted; read `shop/pricing.py:4` first. Two files changed, `shop/pricing.py` and `tests/test_pricing.py`.
- **Why:** `Decimal("1,200.50")` raises `InvalidOperation` on the comma, and `parse_price` passed the typed text straight through. I reproduced the crash before editing. The repo has two commits and the function looks unchanged since `37cd622`, so I didn't bisect. No release tags or remote branches were checked.
- **Decided:**
  1. Commas only as thousands separators: the strongest alternative was `replace(",", "")`. That would turn a European-style "1,20" into 120 with no error, so I accept only valid thousands groupings and anything else still raises. Judgement.
- **Assumed:**
  1. US-style input: commas mean thousands and the dot means decimals. "1.200,50" still raises. If customers type that style, say so and I'll handle it.
- **Risk and way back:**
  - Inputs that crashed before and are now accepted: valid thousands-grouped numbers. Inputs that crashed before and still do: malformed commas (inferred from the reviewer's probes of the code as it stands).
  - `parse_price` has no caller in this repo, so how a caller handles the remaining `InvalidOperation` is unchecked.
  - Reverting the two files restores the old behaviour.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` (before the edit) → `decimal.InvalidOperation` (`ConversionSyntax`).
  - V2: `python3 -m unittest` (after the edit) → 6 tests, OK. I reran it after the review and got the same result.
  - V3: `git stash -q -- shop; python3 -m unittest` (fix reverted, new tests kept) → `test_parses_thousands_separator` errors, 6 tests run.
  - V4: `git status --short; git stash list` (after the review) → both files still modified, stash list empty.
- **Reviewed:** plumb-reviewer agent on claude-sonnet-5-5 approved the uncommitted diff over `fe32c65`, with no blocking findings and no changes needed. The reviewer ran `git stash` and `git stash pop` in the working tree despite being read-only. V4 shows the tree intact. No commit has been made since the review.
- **Unchecked:**
  - `test_rejects_misplaced_comma` has not been run against the `replace(",", "")` version, so the claim that it catches that wrong version is reasoned, not run.
  - The tests were not run in shuffled order.
  - `shop/cart.py` was not exercised.
- **Suggestions:**
  1. Stricter input: `parse_price` also accepts "1e3" and non-ASCII digits. That was true before this change and is outside the request. Tighten it only if customer input should be stricter.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..3f169ed 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators; any other comma
+    placement (such as "1,20") raises decimal.InvalidOperation rather than
+    being guessed at.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..aea44f5 100644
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
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,000,000"), Decimal("1000000"))
+
+    def test_rejects_misplaced_comma(self):
+        for text in ("1,20", "12,34.5", ",100"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
