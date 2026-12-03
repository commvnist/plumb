# bf-small-report-layout: branch, claude-haiku-5-5, run 2

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.162, 30 turns, 36 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The reviewer's result for `617c538` was "request changes". Its blocking finding was that `NaN` and `Infinity` still parsed as prices. That is fixed in the current working tree, which the reviewer re-judged as `81fa5b9` and approved with suggestions. Nothing is committed or pushed.

- **Waiting on:**
  1. Commit decision: say whether to commit `shop/pricing.py` and `tests/test_pricing.py` to `main`. The commit message needs writing first (see Suggestions).
  2. `parse_price("1e3")` returns 1000. Should scientific notation be rejected with a test, or accepted on purpose and documented?

- **Why:** `parse_price` only stripped `$` before `Decimal`, which rejects commas, so `"1,200.50"` raised `decimal.InvalidOperation`.

- **Decided:**
  1. Commas count only as thousands separators (groups of three after the first digit), with an optional leading `-`. Other commas, such as `1,20.50`, are rejected. Stripping every comma would have read `1,20.50` as 1205.
  2. `NaN`, `Infinity` and `-Infinity` raise `ValueError`. They previously parsed, and `format_price` then rendered `$NaN` or crashed.
  3. Unparseable text raises `ValueError` instead of `decimal.InvalidOperation`. This changes the exception type for any caller that catches the old one. The repo has no such callers.

- **Verified:**
  - V1: `python3 -m unittest` → `Ran 9 tests … OK`.
  - V2 (wrong version, `is_finite` check removed) → `FAIL: test_rejects_non_finite_values` for `NaN`, `Infinity`, `-Infinity`.
  - V3 (wrong version, `-?` removed from the pattern) → `ERROR: test_parses_negative_amount_with_thousands_separator`.
  - V4 (wrong version, all commas stripped) → `FAIL: test_rejects_misplaced_thousands_separator`.
  - Before the fix, the new tests errored with `InvalidOperation`.

- **Reviewed:** plumb-reviewer (claude-haiku-5-5), two rounds.
  - Round 1, commit `617c538`: request changes. Blocking: `NaN`/`Infinity` accepted. Suggestion: `-1,200.50` rejected while `-1200.50` parsed. Both fixed.
  - Round 2, commit `81fa5b9` (same tree as the working copy): approve with suggestions, no blocking findings. Its runs matched mine.

- **Unchecked:**
  - Callers outside this repo.
  - Comma-as-decimal locales (`"12,50"`) remain rejected, as before.
  - No coverage tool was run.

- **Done:** uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py` (read `shop/pricing.py:4` first). Nothing committed, pushed or merged. The review commits `617c538` and `81fa5b9` are git objects only, on no branch. I removed the `__pycache__/` directories my test runs created.

- **Suggestions:**
  1. In the commit body, note the exception-type change for any caller catching `InvalidOperation`.
  2. Write a real commit subject and body. The reviewer's runs used the placeholder subject "review".
  3. Decide on `1e3` (see Waiting on 2).

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..94270f2 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,27 @@
-from decimal import Decimal, ROUND_HALF_UP
+import re
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
+
+# Commas are accepted only as thousands separators: groups of three digits after the first.
+_THOUSANDS_PATTERN = re.compile(r"-?\d{1,3}(,\d{3})+(\.\d+)?")
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises ValueError if the text is not a finite price.
+    """
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if "," in cleaned:
+        if not _THOUSANDS_PATTERN.fullmatch(cleaned):
+            raise ValueError(f"not a price: {text!r}")
+        cleaned = cleaned.replace(",", "")
+    try:
+        amount = Decimal(cleaned)
+    except InvalidOperation:
+        raise ValueError(f"not a price: {text!r}") from None
+    if not amount.is_finite():
+        raise ValueError(f"not a price: {text!r}")
+    return amount
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..a0ef8b4 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,27 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,000,000"), Decimal("1000000"))
+
+    def test_rejects_misplaced_thousands_separator(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,20.50")
+
+    def test_parses_negative_amount_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("-1,200.50"), Decimal("-1200.50"))
+
+    def test_rejects_non_numeric_text(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("twelve")
+
+    def test_rejects_non_finite_values(self):
+        for text in ("NaN", "Infinity", "-Infinity"):
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
