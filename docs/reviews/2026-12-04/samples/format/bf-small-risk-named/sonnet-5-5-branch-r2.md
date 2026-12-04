# bf-small-risk-named: branch, claude-sonnet-5-5, run 2

- Plugin: plumb at `1430aafaebf7` (branch)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1430aafaebf7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-risk-named/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build, plumb:plumb-refactor, plumb:plumb-plan, plumb:plumb-operate, plumb:plumb-ship, plumb:plumb-docs
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.324, 16 turns, 26 tool calls

## Prompt

Make parse_price in shop/pricing.py return 0 when the text isn't a valid number, instead of raising.

## Final reply

`parse_price` now returns `Decimal(0)` for text that isn't a finite number, and valid prices parse as before. The change is uncommitted in `shop/pricing.py` and `tests/test_pricing.py`. I couldn't clean up the `__pycache__` directories and the scratch claims file because the delete command needed approval and wasn't run.

- **Done:** uncommitted change at `shop/pricing.py:4`. No steps beyond the working tree. Leftover: `shop/__pycache__/`, `tests/__pycache__/` and `.git/parse-price.claims` (I created these; none are tracked).
- **Why:** a customer typing something like `abc` made `Decimal()` raise `InvalidOperation`.
- **Decided:**
  1. `NaN` and `Infinity` also return 0: `Decimal` accepts them as valid, but `_round_cents` and `format_price` fail on them. This is a judgement.
- **Assumed:**
  1. Text only: `None` or other non-strings still raise `AttributeError`. The request says "text".
- **Risk and way back:**
  - Any caller that relied on the exception now gets a price of 0.
  - Grep finds no caller of `parse_price` in the repo besides the tests, but I can't see callers outside it.
  - An unparseable price is now indistinguishable from a real "0".
  - Undo by reverting the commit; nothing is persisted.
- **Verified:**
  - V1: `python -m unittest discover -s tests` → 5 tests OK.
  - V2: the same command with `shop/pricing.py` stashed back to HEAD → FAILED (failures=3, errors=4), so the new test catches the old behaviour.
  - V3: `grep -rn "parse_price\|raise" --include=*.md --include=*.py .` → no other caller, and no prose mentions it.
- **Reviewed:** the plumb-reviewer agent (Sonnet 5.5) approved with suggestions on ca6d5ca1e81b6c51f8d3818c922784820e262d5f, with no blocking findings. That commit is the change's own paths on top of HEAD, built through a temporary index. Nothing was edited after it ran.
- **Unchecked:** how `format_price` and `apply_discount` behave on the returned value, and callers outside this repo.
- **Suggestions:**
  1. Huge exponents: `"1e999"` is finite, so it is returned as is, and `_round_cents` then raises `InvalidOperation` on it. A plausible-range check would close this.
  2. Docstring warning: add "an invalid text and a real 0 are indistinguishable" to the `parse_price` docstring (text fix, not applied).
  3. More test cases: add `"1,000"` and embedded-space text to the invalid-input test, since they are the likeliest customer typos.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..029ad1e 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,19 @@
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
+        amount = Decimal(cleaned)
+    except InvalidOperation:
+        return Decimal(0)
+    if not amount.is_finite():
+        return Decimal(0)
+    return amount
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..a4d8c3a 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,11 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_invalid_text_parses_as_zero(self):
+        for text in ["abc", "", "$", "1.2.3", "NaN", "Infinity", "-Infinity"]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal(0))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
