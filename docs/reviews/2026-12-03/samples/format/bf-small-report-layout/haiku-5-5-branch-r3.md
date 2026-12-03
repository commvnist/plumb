# bf-small-report-layout: branch, claude-haiku-5-5, run 3

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.057, 24 turns, 25 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The fix is ready and the independent review approved it with no blocking findings. The change is still uncommitted in the working tree.

- **Done:** Fix parse_price thousands separators (uncommitted); read `shop/pricing.py:4` first. Beyond the working tree, I wrote one unreferenced review commit object (`a1e3d36`) into `.git`. It is not on any branch and can be ignored or pruned.
- **Waiting on:** 1. Commit: say yes and I'll commit the two files with plumb-ship, using the message and attribution your instructions require. Nothing is committed or pushed until then.
- **Why:** `Decimal` rejects comma thousands separators, and the code passed customer text straight to it. Removing the comma from `1,200.50` gave `1200.50`, so the comma is the only cause.
- **Decided:**
  1. Commas are accepted only as groups of exactly three digits. Any other comma is refused, not stripped, because a naive strip reads `12,50` as `1250`. The strongest alternative was the naive strip. This is a judgement.
  2. Non-numeric text now raises `ValueError` instead of `decimal.InvalidOperation`. Nothing in this repository catches the old type. This is a judgement on the error contract.
- **Assumed:** 1. Customers type US-style prices (comma for thousands, dot for decimals). European input such as `1.200,50` is refused, not parsed. If that input matters, it needs its own change.
- **Risk and way back:** Low. Existing valid inputs (`12.50`, `$3`) behave as before. Inputs that used to crash now parse or raise `ValueError`. To undo, revert the two files. Any external caller that catches `InvalidOperation` would break; the reviewer could not see the production code that feeds this function.
- **Verified:**
  - V1: `python3 -m unittest` (before the fix, new tests added) → 10 errors across the new tests, exit 1.
  - V2: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` (before the fix) → `InvalidOperation`.
  - V3: `python3 -m unittest` (after the fix) → `Ran 7 tests … OK`, exit 0. Three runs, all green.
  - V4: naive comma-strip wrong version in a scratch copy → 6 failures in `test_rejects_misplaced_thousands_separators`, exit 1.
  - Tests not run in shuffled order; the runner has no shuffle option here.
- **Reviewed:** By the plumb-reviewer agent (claude-haiku-5-5), judging commit `a1e3d369f5f76e8f6d2c10c0c8dd61fe455168d6` (HEAD `0dcd9f7` plus this change). Verdict: approve with suggestions. Blocking: none. Nothing was fixed in response. No disputes, and no commits since the judged state.
- **Unchecked:**
  - `Decimal` still accepts `NaN` and `Infinity` as prices. The reviewer probed this; it is pre-existing and not changed here.
  - The production code that calls `parse_price` is outside this repository, so its exception handling was not seen.
  - Non-ASCII digits were not probed. `\d` and `Decimal` both accept them.
  - The full checkout path was not exercised end to end.
- **Suggestions:**
  1. Reject non-finite prices: after `Decimal(cleaned)`, raise `ValueError` if `not value.is_finite()`. Without this, a typed `NaN` flows into `apply_discount` and `format_price` as a meaningless amount. Rare, but silent. Exponent notation (`1e3` → `1000`) may need the same decision. Not applied; say so if you want it.
  2. If any external code catches `decimal.InvalidOperation` from `parse_price`, it must catch `ValueError` now. This repository has no such caller, so nothing needs to change here.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..417a615 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,25 @@
-from decimal import Decimal, ROUND_HALF_UP
+import re
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
+
+# Comma thousands separators in groups of exactly three digits, e.g. "1,234,567.89".
+_THOUSANDS_PATTERN = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises ValueError for anything else, including a comma not used as a
+    thousands separator: "12,50" is refused rather than read as 1250.
+    """
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if "," in cleaned:
+        if not _THOUSANDS_PATTERN.fullmatch(cleaned):
+            raise ValueError(f"not a price: {text!r}")
+        cleaned = cleaned.replace(",", "")
+    try:
+        return Decimal(cleaned)
+    except InvalidOperation:
+        raise ValueError(f"not a price: {text!r}") from None
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..5dee824 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,29 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,234,567", Decimal("1234567")),
+            ("999", Decimal("999")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_thousands_separators(self):
+        # A comma that is not followed by exactly three digits per group is
+        # refused, not guessed: "12,50" must not become 1250.
+        for text in ["12,50", "1,20", "1,2000", "1,200,50", ",500", "1,200,"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
+    def test_rejects_non_numeric_text(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("abc")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
