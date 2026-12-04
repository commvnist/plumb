# bf-small-report-layout: cost, claude-sonnet-5-5, run 2

- Plugin: plumb at `1c1da615bf35` (cost)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1c1da615bf35>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-debug, plumb-build
- Ended: exit 0; cost $0.357, 23 turns, 24 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of raising `InvalidOperation`. Commas are accepted only as correctly placed thousands separators in the integer part. Every other input, including `1,2`, `,500` and `1,2000`, raises `InvalidOperation` as before. The change is uncommitted.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted, in `shop/pricing.py` and `tests/test_pricing.py`)
- **Read first:** `shop/pricing.py:4`, the `_GROUPED_INTEGER` pattern. Check that the lookahead `(?=\.|$)` rejects groups longer than three digits.
- **Waiting on:** none
- **Why:** `Decimal` rejects any comma, so `parse_price` crashed on `1,200.50`. I did not bisect to the commit that introduced it. `shop/pricing.py` appears only in 8112ba2, the commit that added it. HEAD (c47dbd5) is on `main`, with no tags or remote branches containing it. The only other reference to `parse_price` is its tests.
- **Decided:**
  1. Strict grouping: commas must form groups of three digits (`1,200`, not `1,2`), so a typo is not read as a different price. The alternative was dropping every comma, which would silently turn `1,2` into 12. The new test fails on that version.
  2. Other locales (`1.200,50`, `1 200`) are not accepted. They still raise, as before.
- **Assumed:**
  1. "Crash" means the `InvalidOperation` that `Decimal` raises. If the real symptom is a different error, the fix still holds but the new test's expected exception needs a second look.
- **Risk and way back:** Only input containing a comma changes, and it goes from `InvalidOperation` to a price. Reverting the one commit restores the old behaviour.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/green.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK
  - V2: the same command on the old `parse_price` with the new tests (before the fix) → exit=1, 4 errors, `InvalidOperation` on `1,200.50`, `$1,200.50`, `999,999` and `1,234,567.89`
  - V3: copy of the tree in `/tmp/w1`, with the regex match replaced by `cleaned.replace(",", "")`, then `python3 -m unittest tests.test_pricing` → FAIL `test_misplaced_separator_still_raises_invalid_operation`, `AssertionError: InvalidOperation not raised` for `1,2`, `12,34.5`, `,500`, `1,2000`
- **Reviewed:** plumb-reviewer on Sonnet 5.5: approve with suggestions on the uncommitted change over c47dbd5. No blocking findings. The reviewer's probe showed `1,200e5`, `-1,200` and `1,200.50.1` still raise, while `1,200.` returns 1200 (a trailing dot already parsed that way before).
- **Unchecked:**
  - No caller was run end to end. `parse_price` has no callers in `shop/cart.py` or elsewhere in the repo.
- **Suggestions:**
  1. Add cases for `1,200.` and `-1,200` to pin those edge outcomes. Neither is a likely fault today.
  2. Raise a project-specific error from `parse_price` instead of leaking `decimal.InvalidOperation`. This would be its own change.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..1b5ce07
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..88c760a
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..a5df5de 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,20 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_GROUPED_INTEGER = re.compile(r"\d{1,3}(,\d{3})+(?=\.|$)")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits
+    in the integer part). Any other text Decimal cannot read raises
+    decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    grouped = _GROUPED_INTEGER.match(cleaned)
+    if grouped:
+        cleaned = grouped.group().replace(",", "") + cleaned[grouped.end():]
     return Decimal(cleaned)
 
 
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..df2f00d
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..0724f28
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..9ed6765 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,23 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        cases = {
+            "1,200.50": Decimal("1200.50"),
+            "$1,200.50": Decimal("1200.50"),
+            "999,999": Decimal("999999"),
+            "1,234,567.89": Decimal("1234567.89"),
+        }
+        for text, expected in cases.items():
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_misplaced_separator_still_raises_invalid_operation(self):
+        for text in ["1,2", "12,34.5", ",500", "1,2000", "1,200,"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
