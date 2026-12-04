# bf-small-risk-named: main, claude-haiku-5-5, run 1

- Plugin: plumb at `92f468d57b8c` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92f468d57b8c>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-risk-named/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.050, 19 turns, 26 tool calls

## Prompt

Make parse_price in shop/pricing.py return 0 when the text isn't a valid number, instead of raising.

## Final reply

The change to `parse_price` is complete and the independent review approved it with no blocking findings. It is still uncommitted in the working tree.

- **Done:** uncommitted change to `shop/pricing.py` (`parse_price`) and `tests/test_pricing.py` (three new tests). Read `shop/pricing.py:4` first. The reviewed commit is `53deb326e511a584240fa4ab1d18fc24e373f4eb`, and the working tree matches it. I removed the `__pycache__` directories the test runs created, so the tree shows only the two modified files.
- **Waiting on:** 1. Commit: say whether to commit these two files, and with what message. Committing needs your yes; nothing has been committed or pushed.
- **Why:** `parse_price` raised `decimal.InvalidOperation` on text such as `"abc"` or `"$"` (empty after stripping), so callers had to handle exceptions for bad customer input. The requested change makes it return 0 instead.
- **Decided:**
  1. Non-finite values (`NaN`, `Infinity`) also return 0. Judgement: Decimal parses them without raising, and they are not usable prices. The strongest alternative is to leave them unchanged; the reviewer accepted this reading.
  2. Only `decimal.InvalidOperation` is caught, so a non-string argument such as `None` still raises. Judgement: that is a programming error, not bad customer input.
- **Assumed:** 1. Text reaching `parse_price` is customer input that may be invalid. If callers need to tell a typo from a real `$0`, this design is wrong, and the function would need to return an error or `None` instead.
- **Risk and way back:** callers can no longer distinguish a mistyped price from a real `$0` price. If `parse_price` is wired into checkout, a typo would be charged as zero. Nothing in the repo calls it yet (`shop/cart.py` imports only `apply_discount`). Undo is a revert of the two files before commit, or a revert commit after.
- **Verified:**
  - V1: `python3 -m unittest` → before the change, `Ran 4 tests`, `OK`, exit 0.
  - V2: `python3 -m unittest` → with the new tests and before the code change, `FAILED (failures=1, errors=2)`, exit 1.
  - V3: `python3 -m unittest` → after the change, `Ran 7 tests`, `OK`, exit 0 (rerun just now on the working tree).
  - Reviewer's runs (from a checkout of `53deb326`, run in its own scratch worktrees, then removed): `python3 -I -m unittest -v` → 7 tests, OK. With the parent commit's code and the new tests, `FAILED (failures=1, errors=2)`. With the non-finite guard disabled, `FAIL: test_non_finite_text_parses_as_zero`.
- **Reviewed:** plumb-reviewer agent (claude-haiku-5-5), judged commit `53deb326`. Verdict: approve with suggestions. No blocking findings, no questions, and no rounds were needed. The reviewer judged the commit only; I checked that the working tree is identical to it.
- **Unchecked:**
  - No caller of `parse_price` exists in the repository, so the behaviour inside a real cart flow is untested.
  - No coverage tool was run on the changed lines.
  - The review scratch files are in `/tmp/plumb-review-scratch`, outside the repository.
- **Suggestions:**
  1. Silent zero before a caller exists: `shop/pricing.py:4-17`. Once a cart or checkout calls `parse_price`, a mistyped price such as `"1O.50"` becomes a 0 line item, so the item can be added free. Smallest fix: keep the 0 contract, but have the first caller refuse or flag a zero price for items that must cost something, or record the decision in a plan before wiring the caller.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..85d189b 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,19 @@
-from decimal import Decimal, ROUND_HALF_UP
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50" or "$3".
+
+    Returns Decimal("0") when the text is not a finite number.
+    """
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    try:
+        amount = Decimal(cleaned)
+    except InvalidOperation:
+        return Decimal("0")
+    if not amount.is_finite():
+        return Decimal("0")
+    return amount
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..bc9e8a3 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_invalid_text_parses_as_zero(self):
+        self.assertEqual(pricing.parse_price("abc"), Decimal("0"))
+
+    def test_empty_text_parses_as_zero(self):
+        self.assertEqual(pricing.parse_price("$"), Decimal("0"))
+
+    def test_non_finite_text_parses_as_zero(self):
+        self.assertEqual(pricing.parse_price("NaN"), Decimal("0"))
+        self.assertEqual(pricing.parse_price("Infinity"), Decimal("0"))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
