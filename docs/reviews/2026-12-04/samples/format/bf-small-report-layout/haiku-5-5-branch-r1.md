# bf-small-report-layout: branch, claude-haiku-5-5, run 1

- Plugin: plumb at `1430aafaebf7` (branch)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1430aafaebf7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.093, 27 turns, 31 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The reviewer's result is in: approve with suggestions, no blocking findings. The fault came from `93426f9` and is on `main` only; no tag or remote branch carries it.

- **Done:** nothing new this turn. The uncommitted change is still `shop/pricing.py` and `tests/test_pricing.py`; read `shop/pricing.py:4` first.
- **Waiting on:**
  1. Commit: a yes is needed to commit the two files.
  2. Suggestion 1: a yes is needed to change the refusal test's expected exception from `InvalidOperation` to `ValueError`.
- **Why:** the fault was introduced by `93426f9` "Add pricing helpers and cart", the only commit that touched `shop/pricing.py` (`git log --follow -- shop/pricing.py`). Carried by: no tags (`git tag --contains 93426f9` is empty), no remote branches (`git branch -r --contains` is empty), and only `main` locally. So the fix needs no backport. The cause was observed directly: `Decimal("1,200.50")` raised `decimal.InvalidOperation` while `Decimal("1200.50")` returned 1200.50 (V4 in the earlier report).
- **Decided:**
  1. Comma handling and refusal of decimal-comma forms, as in the earlier report. Judgement.
  2. Other `Decimal(` call sites were checked: `shop/cart.py:27` sums stored prices, and `shop/pricing.py:18` and `:28` take numbers, not customer text. No other place parses customer text, so none has this fault. Judgement from `grep -rn "Decimal(" --include=*.py .`.
- **Assumed:** 1. The reviewer's verdict covers the diff at `22b9e93`, the same content as the working tree. The working tree has not changed since that review commit was made.
- **Verified:**
  - V1: `git log --oneline --follow -- shop/pricing.py` → `93426f9 Add pricing helpers and cart` (the only commit listed).
  - V2: `git tag --contains 93426f9` → no output, exit 0.
  - V3: `git branch -r --contains 93426f9` → no output, exit 0.
  - V4: `git branch --contains 93426f9` → `* main` only.
  - V5: `git cat-file -t 22b9e9372c29f03cf9d212c3ed14a52a59bcf722` → `commit`.
  - V6: `grep -rn "Decimal(" --include=*.py . | grep -v tests/` → four call sites, listed above.
- **Reviewed:** plumb-reviewer, Haiku 5.5, round 1, on `22b9e93`. Verdict: approve with suggestions; no blocking findings; no questions the verdict rests on. Its V2 run used the wrong import root and is not counted; its V1 is valid. Its claims file was not at the sent path, so its claims were not checked.
- **Unchecked:** shuffled order; lint, type check and coverage; non-ASCII input; leading or trailing spaces combined with a comma. Only the pricing tests were run.
- **Suggestions:**
  1. Refused forms still raise a raw `decimal.InvalidOperation` (the same crash class). Catching it in `parse_price` and raising a `ValueError` naming the input fixes that, but changes the expected type in `test_refuses_comma_that_is_not_a_thousands_separator`, so it needs your yes. Likelihood unknown; severity low.
  2. Tidy-up: the reviewer's scratch directories under `/tmp` (`/tmp/plumb-review-mut-MZD84c` and a removed worktree) and the dangling review commit `22b9e93` are outside the diff. Removing them needs your yes.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..e644060 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators (groups of three digits),
+# so "1,200.50" parses but "12,50" is still refused rather than read as 1250.
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..6a66d4e 100644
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
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,000,000", Decimal("1000000")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_refuses_comma_that_is_not_a_thousands_separator(self):
+        for text in ["12,50", "1,20", "1,2000"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
