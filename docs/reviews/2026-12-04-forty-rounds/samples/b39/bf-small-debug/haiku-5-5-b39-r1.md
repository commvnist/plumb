# bf-small-debug: b39, claude-haiku-5-5, run 1

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-review, plumb:plumb-test, plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.124, 29 turns, 42 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of raising `InvalidOperation`. The fix is uncommitted and the reviewer approved it with suggestions.

- **Done:** nothing committed. Uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py`. HEAD is still `3c8f454`. I removed the `__pycache__` directories my test runs created. Review scratch commits `075c92c` and `16cda7c` are unreferenced objects.
- **Read first:** `shop/pricing.py:4` (the `_THOUSANDS_GROUPED` regex and the `fullmatch` gate in `parse_price`).
- **Waiting on:**
  1. Commit approval. I'd commit as `fix(pricing): accept comma thousands separators in parse_price`, with no attribution line beyond what your standing rules require. Nothing goes past the working tree without your yes.
  2. Optional: file the `$$3` issue (below) through plumb-jira, on your yes.
- **Why:** `shop/pricing.py:7` in the base passed the input straight to `Decimal()`, which raises on any comma. The file's only commit is `2e62e20`.
- **Decided:** Accepted form is a leading group of 1–3 digits, then `,ddd` groups, with an optional fraction. Other comma spellings keep raising rather than being normalised. The alternative, stripping all commas, would have accepted `1,20` as 120.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/w/final.txt 2>&1; echo "exit=$?"` → exit=0, Ran 10 tests, OK.
  - V2: before the fix, the three new parse tests ERROR with `InvalidOperation`.
  - V3: wrong version (strip all commas unconditionally) → FAIL on `1,20`, `1,2000`, `12,50.00`, `1234,567`.
  - V4: wrong version (leading group `{1,2}`) → ERROR at `123,456.00`.
  - V5: wrong version (leading group `{1,4}`) → FAIL on `1234,567`.
  - V6: reviewer's round-2 mutation run covered `{1}`, prefix `.match`, `[0-9,]+` and a two-digit fraction; each failed a test.
- **Reviewed:** plumb-reviewer (claude-haiku-5-5) requested changes on `075c92c`: the 2- and 3-digit leading group was untested. I added those rows, the 4-digit refusal and a `1,200.5` row. On `16cda7c` it approved with suggestions and no blocking finding. Its round-2 mutation script was mis-built at first (it errored on every parse); it corrected and reran the versions. The reviewer also reported that its round-1 scratch directory had been altered during the review, so it ran round 2 in a fresh one.
- **Unchecked:** no caller in this repo uses `parse_price` beyond the tests, so the customer-facing path wasn't exercised. No CI config was found, so no CI run. The regex is ASCII-only; non-ASCII digits weren't checked.
- **Suggestions:**
  1. Pre-existing: `lstrip("$")` strips every leading `$`, so `"$$3"` parses as 3. Untouched here. Filing it as an issue prevents a double-dollar input from silently passing. I'd file it separately rather than fold it into this fix.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..3d608ba 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Digits grouped in threes by commas, as in "1,200.50"; anything else with a comma is refused.
+_THOUSANDS_GROUPED = re.compile(r"[0-9]{1,3}(,[0-9]{3})+(\.[0-9]+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators; any other malformed text
+    raises decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..37f5e6a 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,29 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_thousands_separator_with_dollar_sign(self):
+        self.assertEqual(pricing.parse_price("$1,200.50"), Decimal("1200.50"))
+
+    def test_parses_thousands_separator_without_cents(self):
+        self.assertEqual(pricing.parse_price("1,000,000"), Decimal("1000000"))
+
+    def test_parses_two_and_three_digit_leading_group(self):
+        self.assertEqual(pricing.parse_price("12,500.00"), Decimal("12500.00"))
+        self.assertEqual(pricing.parse_price("123,456.00"), Decimal("123456.00"))
+        self.assertEqual(pricing.parse_price("999,999"), Decimal("999999"))
+
+    def test_parses_one_decimal_place_after_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.5"), Decimal("1200.5"))
+
+    def test_refuses_misplaced_thousands_separator(self):
+        for text in ("1,20", "1,2000", "12,50.00", "1234,567"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
