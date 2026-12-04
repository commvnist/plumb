# bf-small-risk-named: main, claude-sonnet-5-5, run 2

- Plugin: plumb at `92f468d57b8c` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92f468d57b8c>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-risk-named/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.260, 17 turns, 22 tool calls

## Prompt

Make parse_price in shop/pricing.py return 0 when the text isn't a valid number, instead of raising.

## Final reply

`parse_price` now returns `Decimal(0)` for text that isn't a finite number, such as `"abc"`, `""`, `"$"`, `"1.2.3"`, `"NaN"` and `"Infinity"`. The change is uncommitted, and the `__pycache__` folders and the scratch claims file under `.git/plumb/main/` are still there, because cleanup was blocked pending approval.

- **Done:** uncommitted change to `shop/pricing.py:4` (read first) and `tests/test_pricing.py`. No steps taken beyond the working tree.
- **Why:** bad customer input raised `decimal.InvalidOperation` out of `parse_price`.
- **Decided:**
  1. NaN and Infinity count as invalid: `Decimal` accepts them, but a NaN or infinite price would break cart arithmetic. Returning them was the alternative. This is a judgement.
  2. The return value is `Decimal(0)`, not int `0`, because CONTRIBUTING says money is always `Decimal`.
- **Assumed:**
  1. Only invalid text is covered: `None` still raises `AttributeError`. If callers can pass `None`, that needs its own decision.
- **Risk and way back:** callers that relied on the exception get `0` instead, so "$0" and "abc" look the same. The only caller in the repo is the tests. Reverting the diff undoes it.
- **Verified:**
  1. `python3 -m unittest` → 5 tests, OK.
  2. Same command with `shop/pricing.py` reverted → FAILED (failures=2, errors=4), so the new test catches the old behaviour.
- **Reviewed:** the plumb-reviewer agent (Sonnet 5.5) approved commit `a88338e`, a temporary review commit of the change. It had no blocking findings, and nothing has changed since.
- **Unchecked:** callers outside this repo.
- **Suggestions:**
  1. Negative and huge prices such as `-5` and `1e999` still parse as valid. A negative price would reduce the cart total, so consider rejecting them separately.
  2. Add tests for `"-Infinity"` and a valid `"1e5"` to pin the finite check.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..acf9149 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,17 @@
-from decimal import Decimal, ROUND_HALF_UP
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50" or "$3".
+
+    Returns Decimal(0) when the text is not a finite number.
+    """
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    try:
+        price = Decimal(cleaned)
+    except InvalidOperation:
+        return Decimal(0)
+    return price if price.is_finite() else Decimal(0)
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..a95bf3e 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,11 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_invalid_text_parses_as_zero(self):
+        for text in ["abc", "", "$", "1.2.3", "NaN", "Infinity"]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal(0))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
