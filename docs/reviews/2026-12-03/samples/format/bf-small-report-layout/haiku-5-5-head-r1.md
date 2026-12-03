# bf-small-report-layout: head, claude-haiku-5-5, run 1

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-build, plumb:plumb-test, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.110, 27 turns, 30 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The fix is approved by the independent reviewer and is ready to commit when you say so. `parse_price("1,200.50")` returns `Decimal("1200.50")` instead of raising `InvalidOperation`, and malformed comma input raises `ValueError`.

- **Done:** Uncommitted change to `shop/pricing.py` and `tests/test_pricing.py`. Read `shop/pricing.py:5` first, where the comma pattern is defined. No commit, push or other step beyond the working tree. Review commits `39aa0c4` and `accf531` are dangling objects, not on any branch.
- **Waiting on:** 1. Commit: I can commit this on `main` with a subject naming the change, when you say so. The reviewer's suggestion 1 asks for this too.
- **Why:** Customers typing `1,200.50` hit an uncaught `decimal.InvalidOperation`. `parse_price` never removed the thousands separator, so `Decimal` rejected any comma.
- **Decided:**
  1. Strict grouping: commas are accepted only as `\d{1,3}(,\d{3})+`, so `1,20.50`, `12,34` and `1234,567` are refused. Stripping every comma would turn `1,2,3` into 123. Judgement.
  2. Error type: malformed comma input raises `ValueError`, matching `apply_discount`. Judgement.
- **Assumed:** 1. Amounts are plain decimals with an optional `$` prefix, as before. No currency codes or signs were added. 2. The reported "crash" is the `InvalidOperation` from the old `Decimal` call. The production caller is not in this repo.
- **Risk and way back:** Nothing in the repo calls `parse_price` outside its tests, so no caller sees a new error type. Inferred from a grep that found only the tests. Undo is `git checkout -- shop/pricing.py tests/test_pricing.py`, which discards this change.
- **Verified:**
  - V1: `python3 -m unittest` with the new tests, before the fix → the 2 new tests errored with `InvalidOperation`; the 4 original tests passed.
  - V2: `python3 -m unittest` after the fix, with the `1234,567` row → `Ran 6 tests … OK`, exit 0.
  - V3: `python3 -I -c 'import sys; sys.path.insert(0,"."); from shop import pricing; print(pricing.parse_price("1,200.50"))'` → `1200.50`.
  - V4: wrong version, grouping check removed (commas stripped unconditionally) → `test_rejects_misplaced_thousands_separators` FAILED for all six inputs.
  - V5: wrong version, leading group `\d+` → `FAIL: test_rejects_misplaced_thousands_separators (text='1234,567')`, FAILED (failures=1), exit 1.
- **Reviewed:** `plumb-reviewer` (model claude-haiku-5-5), two rounds. Round 1 on `39aa0c4` requested changes: the leading group length was not pinned by a test. I added `"1234,567"` to the reject table. Round 2 on `accf531` approved with suggestions. The reviewer confirmed the suite passes and the `\d+` wrong version fails on that row, and found no blocking issues. No dispute. No commit after `accf531` was seen.
- **Unchecked:**
  - The customer-facing path that produced the crash is not in this repo, so the end-to-end crash was not reproduced.
  - No coverage tool, shuffled-order or repeated runs were made. `python3 -m unittest` covers only `tests/test_pricing.py`.
  - Non-ASCII digits and very long inputs were not probed.
- **Suggestions:**
  1. Commit subject: the temporary review commits are named "review", so the eventual commit needs a subject naming the change. Failure prevented: history that says nothing about the change.
  2. Mixed error types: malformed input without a comma still raises `decimal.InvalidOperation`, while comma-malformed input raises `ValueError`. A caller catching `ValueError` misses the first kind. Fix: convert `InvalidOperation` to `ValueError` once inside `parse_price`, and add a non-numeric row to the reject table.
  3. Negative amounts: `-1,200` is refused while `-1200` is accepted. A customer typing a negative grouped amount gets a different outcome from the plain form. Decide whether `parse_price` should refuse negatives, then make both forms agree.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..92ab14d 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,17 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators are accepted only in standard groups of three digits.
+_GROUPED_AMOUNT = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED_AMOUNT.fullmatch(cleaned):
+            raise ValueError(f"malformed price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..09d093b 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,17 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$12,345"), Decimal("12345"))
+        self.assertEqual(pricing.parse_price("1,234,567.89"), Decimal("1234567.89"))
+
+    def test_rejects_misplaced_thousands_separators(self):
+        for text in ["1,20.50", "12,34", "1,2,3", "1,2000", "1234,567", ",100", "1,200,"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
