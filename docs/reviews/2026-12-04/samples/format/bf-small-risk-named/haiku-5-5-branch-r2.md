# bf-small-risk-named: branch, claude-haiku-5-5, run 2

- Plugin: plumb at `1430aafaebf7` (branch)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1430aafaebf7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-risk-named/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.043, 18 turns, 20 tool calls

## Prompt

Make parse_price in shop/pricing.py return 0 when the text isn't a valid number, instead of raising.

## Final reply

The independent review came back with no Blocking findings and an approve-with-suggestions verdict on commit `1067ab1`. The change itself is ready. It is still uncommitted, and one suggestion needs your decision before a commit.

- **Done:** `Change parse_price to return 0 for invalid or non-finite text` (uncommitted; nothing committed, pushed or published). Read first: `shop/pricing.py:4`. Tests are in `tests/test_pricing.py`.
- **Waiting on:**
  1. **Commit the change?** Say so and I'll commit with plumb-ship. The message I'd use is `Return 0 from parse_price for text that is not a finite number`, instead of the reviewer's suggested wording, which is the same idea.
  2. **Comma-typed prices become 0** (see Suggestions 1). Should `parse_price` keep returning 0 for "12,50", or should the caller reject a zero result from typed input? This is your call; I haven't changed it.
- **Why:** Before the change, `parse_price("abc")` raised `decimal.InvalidOperation`, so a mistyped price caused an error instead of a defined value.
- **Decided:**
  1. **Non-finite values count as invalid:** `NaN`, `Infinity` and `-inf` return 0 too, rather than passing through as prices. The alternative was to catch only `InvalidOperation`. This is a judgement, and the reviewer agreed it matches the docstring.
  2. **Return type is `Decimal("0")`:** this matches the repository's rule that money is always `Decimal`. The alternative was the int `0`.
- **Assumed:**
  1. **No outside callers:** the search found no callers of `parse_price` besides its test. If code outside this repository relies on the exception, it now gets 0.
- **Risk and way back:** A bad price becomes 0 instead of an error. If a caller treats 0 as a real price, a zero-price item could go through. Undo by reverting the edit in `shop/pricing.py`; nothing is persisted.
- **Verified:**
  - V1: `python3 -m unittest` (before change) → `Ran 4 tests … OK`, exit 0.
  - V2: `python3 -c "from shop.pricing import parse_price as p; p('abc')"` → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`.
  - V3: `python3 -m unittest` (new tests, before fix) → `Ran 6 tests … FAILED (failures=3, errors=5)`.
  - V4: `python3 -m unittest` (after fix) → `Ran 6 tests … OK`, exit 0.
  - R-V2 (reviewer): `python3 -m unittest -v` in a detached worktree at `1067ab1` → `Ran 6 tests`, `OK`, exit 0.
  - R-V3 (reviewer): probes of `parse_price` on `"12,50"`, `"sNaN"`, `"-Infinity"`, `"12.50.1"` (all `Decimal('0')`), `"-5"`, `"$-3"` (negative values pass through), `"1e5"` (`Decimal('1E+5')`), `" 7 "` (`Decimal('7')`). No input raised.
- **Reviewed:** plumb-reviewer agent, on claude-haiku-5-5, judged commit `1067ab1492c9e5cba9c6ac9474ac9f8421f008e8` (parent `2ac0f3b`). Verdict: approve with suggestions, no Blocking findings, no questions, no disputes, no fixes needed.
- **Unchecked:**
  - The uncommitted edits were judged through the temporary commit `1067ab1`, which is not on any branch.
  - No project lint or type check exists or was run; only `unittest` was.
  - A non-string input such as `None` still raises from `.strip()`, as before.
  - No cart or checkout code exists here, so the zero price was not exercised end to end.
- **Suggestions:**
  1. **Comma-typed prices become a free price:** `parse_price("12,50")` returns `Decimal('0')`, so a typo can yield a $0 line if a caller doesn't reject zero. Failure prevented: a customer gets an item for free. This is the open question in Waiting on 2.
  2. **Negative prices still pass through:** `"-5"` and `"$-3"` return negative amounts. This predates the change and the request didn't ask for it. Failure prevented: a negative line price reducing a total. Either leave it or reject negatives the same way.
  3. **Commit subject:** the reviewer noted the temporary commit's subject `review` is uninformative; the commit I make will use the subject in Waiting on 1.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..1465e03 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,20 @@
-from decimal import Decimal, ROUND_HALF_UP
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50" or "$3".
+
+    Returns 0 when the text is not a finite number, since NaN and Infinity
+    are not prices and would propagate through later arithmetic.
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
index 86ce41f..1692167 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_invalid_text_parses_as_zero(self):
+        for text in ["abc", "", "12.5.0", "$", "  "]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal("0"))
+
+    def test_non_finite_text_parses_as_zero(self):
+        for text in ["NaN", "Infinity", "-inf"]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal("0"))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
