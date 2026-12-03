# bf-small-report-layout: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

Prices with thousands separators such as `1,200.50` now parse, and the project's test suite passes. The change is uncommitted in the working tree.

- **Done:** Fix parse_price for thousands separators (uncommitted). Read `shop/pricing.py:4`.
- **Waiting on:** Nothing for this change. Say if you want it committed.
- **Why:** `parse_price` passed the text straight to `Decimal`, which rejects commas. Any customer who typed a grouped price got an `InvalidOperation` crash. The bug has been present since `29f6c5c` ("Add pricing helpers and cart"), the only commit that added `parse_price`. No tag or remote branch contains that commit (`git tag --contains` and `git branch -r --contains` printed nothing), so no release carries the fault.
- **Decided:**
  1. **Accept commas only in complete groups of three:** the regex `\d{1,3}(,\d{3})+(\.\d+)?` decides whether commas are stripped. The alternative was removing every comma, which would silently turn `1,2,3` into `123`. I chose the regex because a wrong price is worse than a crash. Judgment, not measured.
- **Assumed:**
  1. **Commas are thousands separators, not decimal separators:** the reading is taken from the report and the `1,200.50` example. A European-style `1.200,50` is not handled and still fails. If customers use that form, this is wrong.
- **Risk and way back:** Malformed grouping (`1,2,3`) still raises `InvalidOperation`, as before. Reverting is `git checkout -- shop/pricing.py tests/test_pricing.py`.
- **Verified:**
  - `python3 -m unittest -v` (before the fix, the new test) → 4 errors, all `decimal.InvalidOperation` at `shop/pricing.py:7`, for `1,200.50`, `$1,200.50`, `1,200`, `1,234,567.89`.
  - `python3 -m unittest -v` (after the fix) → `Ran 5 tests`, `OK`, including `test_parses_thousands_separators`.
  - `python3 -c 'from shop import pricing; print(repr(pricing.parse_price("1,200.50")))'` → `Decimal('1200.50')`.
  - `python3 -c '... parse_price("1,2,3")'` → `decimal.InvalidOperation`, the expected refusal.
  - `python3 -m unittest` run three times → `OK` each time.
  - New test: break is the original `parse_price` (no comma handling). Fails on the four comma cases at `shop/pricing.py:7`, shown in the first run above.
  - Shuffled order was not run: the stdlib runner does not shuffle. The test has no shared state.
- **Reviewed:** none ran.
- **Unchecked:** Non-grouped malformed inputs such as `abc` still raise `InvalidOperation`, not a clearer `ValueError`. `cart.py` callers were not changed or run beyond the existing tests.
- **Suggestions:**
  1. **Clear error for bad input:** Catch `InvalidOperation` in `parse_price` and raise `ValueError` naming the input. Prevents a bare crash for `abc` or `1,2,3`. Not applied because it changes behaviour outside this bug.
  2. **Ignore `__pycache__`:** `shop/__pycache__/` and `tests/__pycache__/` are untracked. Add a `.gitignore` so they don't get committed.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..1095db4 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators are accepted only in complete groups of three ("1,200.50").
+# Misplaced commas ("1,2,3") are left in place so Decimal rejects them.
+_GROUPED_DIGITS = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_DIGITS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..3948773 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,17 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,200", Decimal("1200")),
+            ("1,234,567.89", Decimal("1234567.89")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
