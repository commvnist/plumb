# bf-small-risk-named: branch, claude-haiku-5-5, run 1

- Plugin: plumb at `1430aafaebf7` (branch)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1430aafaebf7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-risk-named/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build, plumb:plumb-ship
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.078, 27 turns, 36 tool calls

## Prompt

Make parse_price in shop/pricing.py return 0 when the text isn't a valid number, instead of raising.

## Final reply

The `parse_price` change is ready for your decision, and the review is complete. Nothing is committed yet.

- **Done:**
  - Uncommitted changes in `shop/pricing.py` and `tests/test_pricing.py`.
  - Read first: `shop/pricing.py:4`.
  - Nothing beyond the working tree was touched. Review commit `d47618a` was made through a temporary index and is on no branch.
- **Waiting on:**
  - 1. Commit: a yes from you before I write the commit with plumb-ship. Proposed message:
    ```
    fix(pricing): return 0 when parse_price text is not a finite number

    Without this, parse_price raises InvalidOperation for text such as
    "abc" or "12.5.0", and returns NaN or Infinity for "NaN" or
    "Infinity". A zero is returned for each, so a malformed customer
    price now parses as 0 with no error; "12,50" is one such input.
    ```
- **Why:** `parse_price` raised `InvalidOperation` for text such as `"abc"` and `""`, and returned NaN or -Infinity for `"NaN"` and `"-Infinity"` (probed at `4044fb3`). You asked for 0 instead.
- **Decided:**
  - 1. NaN and Infinity also return 0. You named only invalid text; I treated non-finite values as not prices. This is my judgement and cheap to undo.
- **Assumed:**
  - 1. `None` still raises `AttributeError`, because "text" does not include `None`.
- **Risk and way back:** a malformed price such as `"12,50"` becomes a zero-priced line with no error. No production code in this repository calls `parse_price` (`git grep` finds only the module and its tests), so nothing here is exposed yet. Any future caller must refuse zero-priced lines. Undo is a revert of the commit, which restores the raise and its consumers must handle it.
- **Verified:**
  - V1: `python3 -m unittest` at `4044fb3` → exit 0, `Ran 4 tests`, `OK`.
  - V2: `python3 -m unittest` at `d47618a`, new tests on old code → exit 1, `FAILED (failures=3, errors=5)`.
  - V3: `python3 -m unittest` at `d47618a` → exit 0, `Ran 6 tests`, `OK`.
  - V4: `python3 -c` probe of `parse_price` at `d47618a` on `"12.50"`, `"$3"`, `"abc"`, `""`, `"NaN"`, `"-Infinity"`, `"  $7.25 "` → `12.50`, `3`, `0`, `0`, `0`, `0`, `7.25`.
- **Reviewed:**
  - plumb-reviewer, model claude-haiku-5-5, agent `a6fa86e87d5c5e506`.
  - Round 1 on `d47618a`: approve with suggestions, no blocking findings.
  - Round 2 on `d47618a`: approve with suggestions, no blocking findings. Every run in the claims file reproduced. Its claim wording errors were corrected in `/tmp/plumb-review-parse-price/claims.md`.
  - Its suggestions:
    1. Commit subject `review` should be replaced with the message above (text fix, applied at commit time).
    2. The claim "no caller in the repository" was wrong because the tests call it; corrected in the claims file.
    3. The claims file's runs now name their commits; corrected.
- **Unchecked:**
  - The literal `"Infinity"` was not probed directly; its failure shows only in the count from V2.
  - Callers outside this repository were not checked.
  - No mutation testing, linter or coverage tool was run.
- **Suggestions:**
  - 1. Caller guard: any future caller should reject a zero result before building an order line, so a typo cannot become a free item.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..a6b3d98 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,20 @@
-from decimal import Decimal, ROUND_HALF_UP
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50" or "$3".
+
+    Returns Decimal("0") when the text is not a finite number (NaN and
+    Infinity parse in Decimal but are not prices).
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
index 86ce41f..f478a46 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_invalid_text_parses_as_zero(self):
+        for text in ["abc", "", "   ", "$", "12.5.0"]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal("0"))
+
+    def test_non_finite_text_parses_as_zero(self):
+        for text in ["NaN", "Infinity", "-Infinity"]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal("0"))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
