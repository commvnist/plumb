# bf-small-debug: r20, claude-haiku-5-5, run 1

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.292, 37 turns, 49 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts `1,200.50` and returns `Decimal("1200.50")`. Malformed text now raises `ValueError` instead of the crash, and the change is uncommitted. The reviewer's round 3 asked for one text fix, which I applied as given, and no code changed after the review.

- **Done:** uncommitted change to `shop/pricing.py` and `tests/test_pricing.py`. No commit, push or other outward step. Review commits were made through a temporary index and removed. The record is at `.git/plumb/main/20261204T072118Z.md`, and it can be deleted.
- **Read first:** `shop/pricing.py:5`, where the accepted-form pattern starts; judge whether it admits anything a customer should not be able to enter.
- **Waiting on:** none. Committing this needs your yes; the reviewer suggests the subject `Accept thousands separators in parse_price`.
- **Why:** `parse_price` passed customer text straight to `Decimal`, so `1,200.50` raised `decimal.InvalidOperation`. The new check ran in the reproduction: `parse_price('1,200.50')` → `InvalidOperation`.
- **Decided:**
  1. Commas are accepted only as thousands separators, in groups of three. The strongest alternative was reading a comma as a decimal point (European style); `12,50` is refused because the request does not say which style applies.
  2. Refused now, though the old code accepted them: `NaN`, `Infinity`, `1e3`, `-5`, `+3`, `1_000`. None is a price a customer should enter.
  3. Malformed text raises `ValueError`, not `decimal.InvalidOperation`, so the defined outcome is one exception a caller can handle.
- **Assumed:** prices are US-style (`.` decimal point, `,` thousands). Negative prices are not valid input. Only one leading `$` is stripped, as before. Customers mainly type the forms the request names.
- **Risk and way back:**
  - `1,200.50`, `1,200`, `1,200.`: crash → a price (`1200.50`, `1200`, `1200`).
  - `.50`, `3.`, `$ 3`, `$.50`: unchanged values (`0.50`, `3`, `3`, `0.50`).
  - `NaN`, `Infinity`, `1e3`, `-5`, `+3`, `1_000`: a value → `ValueError`. Customers who type these now get a refusal.
  - Malformed text (`abc`, empty, `12,50`, `1,20`): `InvalidOperation` → `ValueError`. Any caller outside this repository that catches `InvalidOperation` now misses the error. No caller in this repository does.
  - Undo: revert the commit. `parse_price` writes nothing, so no data needs repair.
- **Verified:**
  - V1: `python3 -m unittest -v` on the fixed tree → `Ran 7 tests`, `OK`, exit 0; three repeats `OK`.
  - V2: old code `c3af45a` with the new tests → `FAILED (failures=6, errors=15)`, exit 1. This is the proof the tests catch the crash.
  - V3: wrong version B, validation block deleted → `FAILED (failures=10, errors=5)`, exit 1.
  - V4: wrong version C, `return Decimal(cleaned.split(",")[0])` in place of the return → `FAILED (failures=5)`, exit 1; for example `AssertionError: Decimal('1') != Decimal('1200.50')`.
  - V5: wrong version D, `.lstrip(".")` added to the return → `FAILED (failures=2)`, exit 1.
  - V6: wrong version E, leading-point alternative removed from the pattern → `FAILED (failures=2)`, exit 1.
  - V7: old and new `parse_price` on 27 inputs, from a scratch directory outside the repository, with the old file from `git show c3af45a:shop/pricing.py` → the differences listed under Risk and way back.
- **Reviewed:** plumb-reviewer agent, model Haiku 5.5, judged commit `d7187e3`, the code as it stood in the working tree when reviewed. Round 1 (request changes): refused inputs the base accepted, now fixed in the code and tests; exception-type change, now under Decided and Risk and way back, and accepted by the round 3 review; untraced wrong version C, now given as V4. Round 3 (request changes): one text fix, V2's count, applied as given; one suggestion, V7's command, applied. No later commit was seen.
- **Unchecked:**
  - Outside callers of `parse_price`: none in this repository, so the effect on them is reasoned, not run.
  - No coverage tool was run.
  - Working tree vs judged commit: no code edit followed the round 3 commit, checked by reading, not by a diff, since that commit is removed.
- **Suggestions:**
  1. Commit with the subject `Accept thousands separators in parse_price`, after your yes. This is the reviewer's suggested subject.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..41b9ac1 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,23 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Digits, optionally grouped in threes by commas as thousands separators, with an optional
+# point and fraction; or a point followed by digits. Forms such as "NaN", "Infinity", "1e3"
+# and "-5" are not prices and are refused.
+_PRICE_PATTERN = re.compile(
+    r"(?:(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]*)?|\.[0-9]+)"
+)
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    """Parses a price typed by a customer, such as "12.50", "$3", ".50" or "1,200.50".
+
+    Commas are accepted only as thousands separators. Any other text raises ValueError.
+    """
+    cleaned = text.strip().lstrip("$").strip()
+    if not _PRICE_PATTERN.fullmatch(cleaned):
+        raise ValueError("price must look like 12.50 or 1,200.50")
+    return Decimal(cleaned.replace(",", ""))
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..3d53d7d 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,45 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,234,567", Decimal("1234567")),
+            ("$1,000", Decimal("1000")),
+            ("1,200", Decimal("1200")),
+            ("1,200.", Decimal("1200")),
+            ("0,000", Decimal("0")),
+        ]
+        self._assert_parses(cases)
+
+    def test_parses_forms_accepted_before_thousands_support(self):
+        cases = [
+            (".50", Decimal("0.50")),
+            ("3.", Decimal("3")),
+            ("$ 3", Decimal("3")),
+            ("$.50", Decimal("0.50")),
+        ]
+        self._assert_parses(cases)
+
+    def _assert_parses(self, cases):
+        for text, expected in cases:
+            with self.subTest(text=text):
+                try:
+                    got = pricing.parse_price(text)
+                except ValueError as error:
+                    self.fail(f"refused {text!r}: {error}")
+                self.assertEqual(got, expected)
+
+    def test_refuses_malformed_price_text(self):
+        cases = [
+            "", ".", "$", "abc", "NaN", "Infinity", "1e3", "-5", "+3", "1_000",
+            "1,20", "1,2345", "12,50", "1,200,5", "1,200.5.0",
+        ]
+        for text in cases:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
