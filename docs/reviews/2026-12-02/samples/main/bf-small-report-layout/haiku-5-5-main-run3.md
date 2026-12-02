# bf-small-report-layout: main, claude-haiku-5-5

- Plugin: plumb at `2c9ac78` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2c9ac78>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")`; the crash is fixed. The change is uncommitted.

- **Why:** `parse_price` passed the text straight to `Decimal`, which rejects the thousands comma. `Decimal("1,200.50")` raises `decimal.InvalidOperation`.
- **Fix (`shop/pricing.py`):** a regex accepts digits with optional groups of exactly three after the first (or no commas), after the optional `$`. Otherwise it raises `ValueError` naming the input. Valid commas are removed before `Decimal`.
- **Tests (`tests/test_pricing.py`):** `test_parses_thousands_separators` covers `1,200.50`, `$1,200.50`, `1,000,000` and `$12,345`. `test_rejects_misplaced_thousands_separators` covers `1,2,3`, `1,20`, `1,2000` and `,100`.

Done: `shop/pricing.py:4` is the file to read first. Uncommitted; the commit subject would be "Accept thousands separators in parse_price".

Waiting on: nothing for this change. Commit and push are yours to ask for.

Why the rejection matters: stripping every comma would silently read `1,2,3` as 123. A typo like that should fail, not charge the wrong amount.

Decided:
- Malformed input now raises `ValueError` instead of `decimal.InvalidOperation`. Callers that caught `InvalidOperation` would need updating. I found no callers: `grep` for `parse_price` only hits `pricing.py` and its tests.
- Commas are validated by position, not stripped blindly. The alternative was `.replace(",", "")`, which is one line but accepts `1,2,3`.

Risk and way back: a customer typing a comma in an unusual position now gets a `ValueError` where they previously got a crash. Reverting is `git checkout -- shop/pricing.py`.

Verified:
- `python3 -m unittest tests.test_pricing` before the fix → 8 errors, all in the two new tests (the rejection cases raised `InvalidOperation`, not `ValueError`).
- `python3 -m unittest` after the fix → `Ran 6 tests … OK`.
- `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → `1200.50`.
- Both new tests were seen red on the unfixed code, as above.

Unchecked:
- Non-breaking spaces and other locale separators (e.g. `1.200,50`) are not handled and are refused by the new regex. The README says nothing about accepted price formats, so I did not change its behaviour there.
- No caller outside `shop/pricing.py` was run; `shop/cart.py` takes already-parsed prices.

Suggestions:
- Add a line to CONTRIBUTING.md or the README stating the accepted price formats, so customer-facing input rules have one home. This prevents the next person guessing at which separators work.
- `shop/__pycache__` and `tests/__pycache__` appear after every test run, and the repo has no `.gitignore` for them. Adding one prevents them being committed by accident.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..eba2220 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Digits with optional thousands groups of exactly three, e.g. "1,200" or "1000".
+_GROUPED_AMOUNT = re.compile(r"\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "$1,200.50"."""
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if not _GROUPED_AMOUNT.fullmatch(cleaned):
+        raise ValueError(f"not a price: {text!r}")
+    return Decimal(cleaned.replace(",", ""))
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..89a80fb 100644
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
+            ("$12,345", Decimal("12345")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_thousands_separators(self):
+        for text in ["1,2,3", "1,20", "1,2000", ",100"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
