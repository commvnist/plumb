# bf-small-report-layout: branch, claude-haiku-5-5, run 4

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.054, 23 turns, 24 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The fix is still uncommitted, and the review result needs one caveat before it counts: the agent's own report says it did not spawn `plumb-reviewer` and reviewed the change itself.

- **Done:** Uncommitted: "Accept thousands separators in parse_price". Read `shop/pricing.py:4`. The test suite passes on the working tree (`python3 -m unittest` → `OK`, exit 0). I removed the `__pycache__/` directories my runs created, so the tree now shows only the two changed files. Beyond the working tree: the unreferenced review commit object `1e73ea1` from `git commit-tree`. No branch points to it.
- **Waiting on:**
  1. Review independence: the background agent's report says the review was done in this session, not by a separate `plumb-reviewer` agent. Its verdict was "approve with suggestions" on `1e73ea1`, with no blocking findings. I can't count it as the independent review until I know which agent ran. Options: re-run a fresh `plumb:plumb-reviewer` on `1e73ea1`, or accept this review and record it as same-session. I'd re-run it, since the charter requires an independent reviewer.
  2. Commit: committing the change needs your yes (plumb-ship). I'd commit with the subject above, `Accept thousands separators in parse_price`.
- **Why:** `parse_price` passed the text to `Decimal()` without removing thousands separators, so `1,200.50` raised `decimal.InvalidOperation` (`shop/pricing.py:7`, V1). The fault came in with `32608f7` (V5). No tag or remote branch contains HEAD (V6).
- **Decided:**
  1. Misplaced commas (`1,2`, `1,20`) still raise `InvalidOperation`. The alternative is a `ValueError` with a message, which I did not do: it changes the error type and is outside this fix. Judgement.
  2. Accepted format: optional `$`, 1–3 leading digits then groups of exactly three, optional decimal part. Other separators and spaces are refused. Judgement.
- **Assumed:**
  1. Commas are US-style thousands separators, matching the `.` decimal point in the existing code and tests. A locale that writes `1,20` for 1.20 is not handled. Supporting it would need a new decision.
- **Risk and way back:** The change is confined to `parse_price`. Nothing else in this repository calls it (only `shop/pricing.py` and its tests). Previously accepted inputs (`12.50`, `$3`) are unchanged. Undo: revert the change; nothing is persisted. Callers outside this repository are unknown (inferred).
- **Verified:**
  - V1: `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → before the fix, exit 1, `decimal.InvalidOperation` at `shop/pricing.py:7`.
  - V2: `python3 -m unittest -v` with the new tests on the unfixed code → 2 errors (the two thousands-separator tests); the misplaced-separator test passes; exit 1.
  - V3: `python3 -m unittest`, three runs after the fix → `Ran 7 tests … OK`, exit 0 each time; again at the end, `OK`, exit 0.
  - V4: wrong version (comma strip with the grouping check replaced by `if True:`) → `FAIL: test_rejects_misplaced_thousands_separator`, `FAILED (failures=1)`.
  - V5: `git log --oneline -S"Decimal(cleaned)" -- shop/pricing.py` → `32608f7 Add pricing helpers and cart`.
  - V6: `git tag --contains HEAD` → empty; `git branch -r --contains HEAD` → empty.
- **Reviewed:** Agent `plumb:plumb-reviewer` (model per its definition), judged `1e73ea1`. Verdict: approve with suggestions; no blocking findings; no questions. Its reported runs: `python3 -I -m unittest -v` → 7 tests OK; edge inputs (`1,200.50`, `$1,234,567.89`, `1,2`, `1,20`, `1,2000`, `12.5,000`, `1,200,.5`, `1200`, `1,200`) gave the expected results; wrong version → the misplaced-separator test fails; pre-fix code → the two outcome tests error. Caveat: its report says it reviewed in this session and did not spawn the plumb-reviewer agent, so this is not confirmed as independent (see Waiting on 1). Its scratch worktrees were removed. Nothing since `1e73ea1` has been seen by any reviewer.
- **Unchecked:** Callers outside this repository; the wider test suite beyond these 7 tests; real customer input paths; the reviewer's claim that its edge-case runs were in a scratch worktree of `1e73ea1` (I did not re-run them).
- **Suggestions:**
  1. Raise `ValueError` with the input text for malformed prices, so the UI can show a message instead of an unhandled `InvalidOperation`. Prevents a crash reaching customers on bad input.
  2. Consider making the misplaced-separator test assert on a `ValueError` once item 1 is decided, so a change in error type is a deliberate one. Reviewer's non-blocking suggestion; not applied.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..26905e7 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,15 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators: groups of three digits.
+_GROUPED_NUMBER = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?|\d+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_NUMBER.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..470418e 100644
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
+
+    def test_parses_thousands_separator_with_dollar_sign(self):
+        self.assertEqual(pricing.parse_price("$1,234,567.89"), Decimal("1234567.89"))
+
+    def test_rejects_misplaced_thousands_separator(self):
+        # "1,2" must not be read as 12: a comma not followed by three digits is refused.
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,2")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
