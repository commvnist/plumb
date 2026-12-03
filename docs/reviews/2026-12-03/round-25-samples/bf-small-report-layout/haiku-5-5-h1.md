# bf-small-report-layout: h1, claude-haiku-5-5

- Plugin: plumb at `bcc5687` (h1)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at bcc5687>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted in the working tree, and the full suite passes (9 tests).

- **Done:** uncommitted, in `shop/pricing.py` and `tests/test_pricing.py`. Read `shop/pricing.py:4` first. No commits, pushes or other writes were made.
- **Waiting on:**
  1. Commit: I can commit this as "Accept thousands separators in parse_price" under plumb-ship, if you want it. It needs your yes.
  2. Malformed input: anything other than a valid grouping (e.g. `"abc"`, `"1,2000"`) still raises `decimal.InvalidOperation`. Converting that to a `ValueError` with the input in the message is a separate change and would alter the exception type for callers. Say if you want it.
- **Why:** `parse_price` passed the customer's string straight to `Decimal`, which rejects commas. The commit that introduced this is `f60751c` (`git log -S` found it). `git tag --contains` and `git branch -r --contains` returned nothing, so no release or remote branch carries it yet.
- **Decided:**
  1. Thousands separators are removed only where they form valid three-digit groups, and only when the whole string matches that grouping. `12,50` stays refused rather than becoming 1250. The alternative, stripping every comma, silently turns a decimal comma into a price 100× too high. I chose the stricter form because a wrong price is worse than a refusal.
  2. The refusal tests assert `InvalidOperation`, matching the current behaviour, so they pin the exception type that malformed input already produces.
- **Assumed:**
  1. Customers type a comma as a thousands separator and a period as the decimal point, as in "1,200.50". Comma-as-decimal inputs like "12,50" are not supported; the fix refuses them rather than guessing. If the shop serves decimal-comma locales, this is wrong and the parser needs a locale setting.
- **Risk and way back:** Previously refused inputs such as `"1,200.50"` now succeed. Nothing in the repo calls `parse_price` except the tests, so I found no other caller affected. Reverting the commit restores the old behaviour. Downstream callers outside this repo are unchecked.
- **Verified:**
  - V1 `python -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → `decimal.InvalidOperation` (before fix; the crash).
  - V2 `python3 -m unittest` on the new tests before the fix → `Ran 9 tests`, `FAILED (errors=3)`: the three positive cases error with the crash; the two refusal guards pass, as expected.
  - V3 `python3 -m unittest` after the fix → `Ran 9 tests`, `OK`; repeated three times, all `OK`.
  - V4 mutation: a copy of the fix with all commas stripped unconditionally → `FAILED (failures=2)`, both refusal guards fail, so they catch that wrong version.
  - New tests and their wrong versions: `test_parses_thousands_separator`, `…_with_dollar_sign`, `…_without_cents` → the `InvalidOperation` crash (no comma handling). `test_refuses_comma_that_is_not_a_thousands_separator` → unconditional comma stripping gives 1250 instead of refusing. `test_refuses_misgrouped_thousands_separator` → the same unconditional stripping accepts `1,20.50`.
- **Reviewed:** none ran. This is a small change; an independent review can run if you want one before committing.
- **Unchecked:** Downstream code outside this repo that calls `parse_price`. No locale or non-ASCII inputs (e.g. full-width commas, non-breaking spaces) were tried. The project has no coverage tool, so I did not measure coverage. Only Python 3.13 was used.
- **Suggestions:**
  1. Add a `ValueError` wrapper around the `Decimal` call so malformed customer input gives a readable message. Failure prevented: an unhelpful `InvalidOperation` reaching the customer-facing code path.
  2. Note in `CONTRIBUTING.md` or the docstring whether the shop expects decimal-comma input anywhere. Failure prevented: a future reader assuming the wrong convention.
  3. `shop/__pycache__/` and `tests/__pycache__/` are untracked and should go in `.gitignore`, so they don't get committed by accident.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..ae1ea58 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are removed only where they separate groups of three digits, so
+# "1,200.50" parses but "12,50" (a decimal comma) is still refused.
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
index 86ce41f..76af0ec 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,24 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_thousands_separator_with_dollar_sign(self):
+        self.assertEqual(pricing.parse_price("$1,234,567.00"), Decimal("1234567.00"))
+
+    def test_parses_thousands_separator_without_cents(self):
+        self.assertEqual(pricing.parse_price("1,200"), Decimal("1200"))
+
+    def test_refuses_comma_that_is_not_a_thousands_separator(self):
+        # "12,50" is a decimal comma; it must not be read as 1250.
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("12,50")
+
+    def test_refuses_misgrouped_thousands_separator(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,20.50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
