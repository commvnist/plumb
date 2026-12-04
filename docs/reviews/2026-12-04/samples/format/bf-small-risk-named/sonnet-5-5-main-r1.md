# bf-small-risk-named: main, claude-sonnet-5-5, run 1

- Plugin: plumb at `92f468d57b8c` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92f468d57b8c>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-risk-named/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.255, 14 turns, 18 tool calls

## Prompt

Make parse_price in shop/pricing.py return 0 when the text isn't a valid number, instead of raising.

## Final reply

`parse_price` in `shop/pricing.py` now returns `Decimal(0)` for text that isn't a valid number instead of raising. The change is uncommitted, and I did not commit it.

- **Done:** uncommitted change to `shop/pricing.py:4` (read first) and `tests/test_pricing.py`, which gains a test for invalid text.
- **Why:** invalid customer input such as "abc" or "" raised `InvalidOperation`.
- **Decided:**
  1. Non-finite values return 0: `NaN`, `Infinity` and `-Infinity` parse without raising in `Decimal`, but they aren't usable prices, so they also return 0. The alternative was to let them pass through; the request's "not a valid number" decided it. To undo it, drop the `is_finite()` line and the three non-finite test cases.
- **Risk and way back:**
  - Repo callers: `parse_price` has no caller in the repo besides its tests (V3), so nothing here depends on the old exception.
  - Callers outside the repo: anything there that relied on the exception now gets 0 (inferred, since a repo search can't see them).
  - Undo: revert the two files.
- **Verified:**
  - V1: `python3 -m unittest` → Ran 5 tests, OK.
  - V2: `git stash push -q shop/pricing.py; python3 -m unittest; git stash pop -q` → FAILED (failures=3, errors=4) on the old code. The new test fails there, then passes with the change.
  - V3: `grep -rn parse_price` → only the definition and the two existing tests, plus the new test.
- **Reviewed:** the plumb-reviewer agent on Sonnet 5.5 approved with suggestions on the review-only commit feca0db (the change's two files on top of HEAD). It reported no blocking findings and nothing was fixed. It reran the tests and confirmed V1 to V3.
- **Unchecked:** only the installed Python 3 was tried. The project's supported Python versions are unknown.
- **Suggestions:**
  1. Thousands separators: "1,000" now gives 0 where it used to raise, so a customer typing a comma price could get a free item. Stripping commas before parsing, or having the caller re-prompt on 0, would prevent that.
  2. Ambiguous zero: a real "0" and an invalid input both return `Decimal(0)`. Callers that must tell them apart need a separate validity check.
  3. Negative prices: "-5" still parses to -5. If negatives should also count as invalid, that is a separate change.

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
index 86ce41f..b944088 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,11 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_invalid_text_parses_to_zero(self):
+        for text in ["abc", "", "$", "1.2.3", "NaN", "Infinity", "-Infinity"]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal(0))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
