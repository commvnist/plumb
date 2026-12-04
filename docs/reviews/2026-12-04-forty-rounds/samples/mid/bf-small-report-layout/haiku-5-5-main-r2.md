# bf-small-report-layout: main, claude-haiku-5-5, run 2

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review
- Ended: exit 0; cost $0.050, 24 turns, 23 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The reviewer approved the fix with no blocking findings. I applied its one text fix, and the tests still pass. Nothing is committed.

- **Done:** uncommitted, `shop/pricing.py`; read first `shop/pricing.py:4`. Steps beyond the working tree: an unreferenced review commit object `5cec025` was created through a temporary index, with no branch or index moved. The reviewer's scratch worktrees are gone (`git worktree list` shows only the main one). Its text fix was applied after the review, as given.
- **Waiting on:** none. Commit and push need your yes; I haven't done either.
- **Why:** `parse_price("1,200.50")` raised `decimal.InvalidOperation` because `Decimal()` rejects commas. Established by running the call before any edit.
- **Decided:**
  1. Comma grouping: commas are accepted only as thousands separators (groups of exactly three digits). European input such as `1.200,50` is refused. Judgement call.
  2. Error type: misplaced commas raise `ValueError` with the typed text, not `InvalidOperation`. Nothing in the repo catches the old exception.
  3. Rejection message: reworded to the reviewer's text fix, "misplaced thousands separator (expected groups of three digits, for example 1,200.50)". Applied as given.
- **Assumed:** customers use `.` as the decimal point and `,` only for thousands. If they use comma decimals, those inputs are refused with `ValueError`, not parsed.
- **Risk and way back:** only the price parser changes. Inputs that crashed before now parse; comma-misplaced inputs raise `ValueError`. Undo by reverting the two files. Nothing is stored or sent.
- **Verified:**
  - V1: `python -m unittest tests.test_pricing -v` before the fix → both new tests ERROR with `InvalidOperation`.
  - V2: `python -m unittest tests.test_pricing -v` after the fix → 6 tests, OK, exit 0.
  - V3: `python -m unittest discover -s tests -t .` after the text fix → Ran 6 tests, OK, exit 0.
  - V4: naive `replace(",", "")` in place of the check → `FAIL: test_rejects_misplaced_thousands_separators`, exit 1; fix restored → OK.
  - V5: `python -c "from shop import pricing; pricing.parse_price('1,2,3')"` after the text fix → `ValueError: misplaced thousands separator (expected groups of three digits, for example 1,200.50): '1,2,3'`.
- **Reviewed:** plumb-reviewer agent (claude-haiku-5-5), judged commit `5cec025`: approve with suggestions, no blocking findings, no questions. Its text fix (rejection message) was applied as given, so no further round was needed. Its reading was that customers use the US form; that is the Assumed item. Edits after `5cec025` (the message wording only) are not in the judged commit; V3 and V5 cover them.
- **Unchecked:** no caller of `parse_price` exists in this repo, so the customer path that crashed was not run. Locales other than US-style commas were not tested beyond the reviewer's probes.
- **Suggestions:**
  1. Mixed error types: `"abc"` still raises `decimal.InvalidOperation`, while comma misplacement raises `ValueError`. A caller catching `ValueError` would miss the first kind. Fix: normalise both to one type, or document it.
  2. Add a case for `"1,2000.50"` to the rejection test, so a future regex change that accepts it is caught.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..6076f7c 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,17 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators: groups of exactly three digits.
+_THOUSANDS_FORMAT = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _THOUSANDS_FORMAT.fullmatch(cleaned):
+            raise ValueError(f"misplaced thousands separator (expected groups of three digits, for example 1,200.50): {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..642bc27 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_thousands_separators(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,2,3")
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,2000")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
