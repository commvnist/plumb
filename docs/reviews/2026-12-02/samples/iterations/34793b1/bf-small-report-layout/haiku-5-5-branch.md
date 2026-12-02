# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `34793b1` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 34793b1>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` no longer crashes. It returns `Decimal("1200.50")`, and comma placements that aren't thousands separators (like `"12,5"`) now raise `ValueError`. The change is uncommitted.

- **Done:** Accept thousands separators in `parse_price`; uncommitted. Read `shop/pricing.py:4` first.
- **Waiting on:** A yes to commit, if you want that. Nothing was pushed.
- **Why:** `parse_price` passed the text straight to `Decimal`, which rejects commas with `InvalidOperation`. Customers typing `1,200.50` got a crash. Cause established by `git log --oneline --all -- shop/pricing.py` (only `58876c0` touches it) and the reproduction in V2. The fault has no tags or remote branches to carry it (`git tag --contains HEAD` and `git branch -r --contains HEAD` returned nothing).
- **Decided:**
  1. Refuse misplaced commas rather than strip every comma: stripping all commas would read the European decimal `"12,5"` as `125`, a silent wrong price. Judgment; the strip-all alternative is one line but wrong for that input.
  2. Failure type: `ValueError` for bad comma placement, matching the existing `apply_discount` contract. No caller in this repo catches `InvalidOperation` (`grep` for `parse_price` found only the module and its tests).
- **Assumed:**
  1. Customer input uses comma as thousands separator and dot as decimal, as the existing `"12.50"` test implies. If a locale uses `"12,50"`, it is now refused with `ValueError` instead of being misread; that is the one case where behaviour changes for a valid-looking input.
- **Risk and way back:** Only the comma path changed; plain and `$`-prefixed inputs behave as before. A caller outside this repo that catches `InvalidOperation` for comma input will now see `ValueError`. Undo with `git checkout -- shop/pricing.py tests/test_pricing.py`.
- **Verified:**
  - V1: `python3 -m unittest` (before any edit) → `Ran 4 tests … OK`
  - V2: `python3 -c "...parse_price('1,200.50')..."` → `InvalidOperation` (reproduces deterministically; the same run with `'1200.50'` → `1200.50`, so the comma is the difference)
  - New tests before the fix: `python3 -m unittest` → `Ran 6 tests … FAILED (errors=7)`, all seven subcases erroring on the cause above
  - After the fix: `python3 -m unittest -v` → all 6 `ok`, `Ran 6 tests … OK`
  - Repeated three times: `python3 -m unittest` → `OK` ×3
  - Post-fix probe: `'1,200.50'`→`1200.50`, `'$1,200.50'`→`1200.50`, `'1,200'`→`1200`, `'12,5'`/`'1,2,3'`/`'1,2000'`→`ValueError`
  - Tests added: `test_parses_thousands_separators` (table: `1,200.50`, `$1,200.50`, `1,000,000`, `999`) and `test_refuses_misplaced_thousands_separators` (`12,5`, `1,2,3`, `1,2000`, `1,200,5.00`). Each fails on the pre-fix code as V2's cause shows.
- **Reviewed:** none ran.
- **Unchecked:**
  - Non-numeric input such as `"abc"` still raises `InvalidOperation`, not `ValueError` (unchanged, not in this bug).
  - Tests were not run in shuffled order (stdlib `unittest` has no shuffle).
  - No coverage tool in the project, so changed-line coverage was not measured.
  - Other repositories that call `parse_price` were not searched.
- **Suggestions:**
  1. Make every unparseable price raise `ValueError` from `parse_price`, so `InvalidOperation` never reaches a caller; this prevents the same crash class on `"abc"`. Also `Decimal` accepts `"NaN"` and `"1e3"`, which a price field should probably refuse; not examined here.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..c912f71 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,22 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators: groups of three digits
+# after a first group of one to three digits, as in "1,200.50".
+_GROUPED_AMOUNT = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises ValueError when a comma is not a valid thousands separator, so
+    "12,5" (a decimal comma) is refused rather than read as 125.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED_AMOUNT.fullmatch(cleaned):
+            raise ValueError(f"misplaced thousands separator in price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..0d9d47c 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,23 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,000,000", Decimal("1000000")),
+            ("999", Decimal("999")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_refuses_misplaced_thousands_separators(self):
+        for text in ["12,5", "1,2,3", "1,2000", "1,200,5.00"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
