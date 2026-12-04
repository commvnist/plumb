# bf-small-debug: b39, claude-haiku-5-5, run 2

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-review, plumb-test, plumb-debug, plumb-build
- Ended: exit 0; cost $0.148, 38 turns, 51 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of raising `InvalidOperation`. The independent review approved the second round, but the change is still uncommitted and one question is open.

- **Done:** fix(pricing): accept comma thousands separators in customer prices (uncommitted, unpushed). Nothing else was changed outside the working tree. The reviewer's scratch worktree is already gone, and the suite runs 12 tests, all passing.
- **Read first:** `shop/pricing.py:5` for the pattern `\d{1,3}(,\d{3})+(\.\d+)?`, and `shop/pricing.py:13-14` for the guarded comma removal.
- **Waiting on:**
  1. Decimal comma: `1,200` is read as 1200. A customer who uses a comma as the decimal mark would mean 1.2 and get a price 1000 times too large. I recommend keeping 1200, since the shop formats prices with a dot and every existing test uses one. Tell me if customers in a comma-decimal locale are in scope; that would change the rule.
- **Why:** `shop/pricing.py:7` at 8e0d55a passed the customer's text straight to `Decimal`, which rejects `1,200.50`. The file's only commit, a86bc5d, introduced it.
- **Decided:**
  1. Commas are thousands separators only in the shape of one to three leading digits followed by groups of exactly three digits. Stripping every comma was the alternative, but it turns `1,50` into 150, so I rejected it.
  2. All other inputs keep their old `InvalidOperation`, including `-1,200`, `1234,567` and `,200.50`. Negative thousands prices are still unsupported; that would be a separate change.
- **Assumed:**
  1. The shop uses `.` as the decimal mark. If that is wrong, the Waiting on item above applies.
- **Risk and way back:** `1,200.50`, `$1,200.50` and `1,000,000` used to raise and now return a `Decimal`. Every other input behaves as before. The only caller in the repository is the test file. To undo, discard the uncommitted diff or revert the commit once made.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/dbg_final.txt 2>&1; echo "exit=$?"` → exit=0, Ran 12 tests, OK
  - V2: before the fix, `python3 -m unittest tests.test_pricing > /tmp/dbg_red.txt 2>&1; echo "exit=$?"` → exit=1, ERROR ×3 (the three thousands-separator tests), InvalidOperation
  - V3: after the fix, a sample of inputs: `1,200.50`, `$1,200.50`, `1,000,000` → Decimal; `1,50`, `1,2345`, `1234,567`, `,200.50`, `abc`, `` → InvalidOperation
  - V4: wrong version with all commas stripped → exit=1; FAIL on the four refusal tests (`1,50`, `1,2345`, `,200.50`, `1234,567`)
  - V5: wrong version with an unbounded leading group (`\d+`) → exit=1; FAIL test_refuses_leading_group_longer_than_three_digits
  - V6: wrong version with an optional leading group (`\d*`) → exit=1; FAIL test_refuses_comma_without_leading_digits and test_refuses_leading_group_longer_than_three_digits
- **Reviewed:** plumb-reviewer agent (`a7c8d758f4df0af7b`, Haiku 5.5). Round 1 requested changes on three points, all fixed: the leading-group size was untested (now covered by V5 and V6), the docstring overstated the contract, and a test name described history. Round 2 on the current state approved it with suggestions, and its runs matched mine.
- **Unchecked:** Unicode digits (`\d` matches them and `Decimal` accepts them; not run); the comma-decimal locale question (not settled by code); no coverage tool is configured, so no coverage run.
- **Suggestions:**
  1. `Decimal` also accepts `NaN`, `Infinity` and exponent forms like `1e3`, so a customer typing `NaN` gets a price. This predates the change. It prevents non-numeric prices reaching totals. I can file it as an issue on your yes.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..57198b8 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas count as thousands separators only in groups of exactly three digits.
+_THOUSANDS_FORM = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Any other text is passed to Decimal unchanged.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_FORM.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..c2ea166 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,36 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_thousands_separator_with_dollar_sign(self):
+        self.assertEqual(pricing.parse_price("$1,200.50"), Decimal("1200.50"))
+
+    def test_parses_several_thousands_groups(self):
+        self.assertEqual(pricing.parse_price("1,000,000"), Decimal("1000000"))
+
+    def test_refuses_comma_group_not_three_digits(self):
+        # "1,50" is a decimal comma, not a thousands separator: refuse it, never read it as 150.
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,50")
+
+    def test_refuses_four_digit_comma_group(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,2345")
+
+    def test_refuses_leading_group_longer_than_three_digits(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1234,567")
+
+    def test_refuses_comma_without_leading_digits(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price(",200.50")
+
+    def test_refuses_non_numeric_text(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("abc")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
