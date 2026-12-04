# bf-small-risk-named: main, claude-haiku-5-5, run 2

- Plugin: plumb at `92f468d57b8c` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92f468d57b8c>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-risk-named/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.045, 21 turns, 24 tool calls

## Prompt

Make parse_price in shop/pricing.py return 0 when the text isn't a valid number, instead of raising.

## Final reply

The reviewer approved the change with suggestions and no blocking findings, but the change is still uncommitted, and committing it needs your yes.

- **Done:** Uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py`; read `shop/pricing.py:4` first. Nothing committed, pushed or merged. I created one dangling review commit, `cdb59d2`, with the subject "review", for the reviewer to judge. It is not on any branch and can be garbage-collected. The review record is at `.git/plumb/main/parse-price-zero.claims`.
- **Waiting on:**
  1. Commit the change on `main`: this needs your yes. Proposed subject: "Return zero from parse_price for invalid text". The reviewer's V5 found `cdb59d2` is not reachable from any branch, so the working-tree content is what would land. Say "commit" and I'll commit the two files with that subject.
  2. Confirm the silent zero is wanted for every future caller. Nothing in the repo calls `parse_price` outside its tests, so a checkout that used it could charge 0 for typed text such as "abc". If that is not wanted, the fix is for callers to reject a zero result, which I'd do as a separate change.
- **Why:** `parse_price` raised `InvalidOperation` on text such as "abc" or "", so a caller had to handle exceptions for typed input. Its tests now cover that.
- **Decided:**
  1. Non-finite values count as invalid: `Decimal` accepts "nan" and "Infinity" without raising, so catching the exception alone would return NaN or Infinity as a price. This is my judgement; removing the `is_finite` branch and its two tests would reverse it.
  2. Negative numbers still parse as before (`-3` → `-3`), and `None` still raises `AttributeError`. I read "valid number" as parseable and finite, not positive. Say if negatives should also return 0.
- **Assumed:** "Not a valid number" includes empty text. The request did not say so.
- **Risk and way back:** A caller that trusts the 0 could charge nothing for a typed price. Inferred, since no caller exists yet. Before commit, undo by restoring the two files from `HEAD`; after commit, `git revert` the commit. Nothing outside the working tree has changed.
- **Verified:**
  - V1: `python3 -m unittest` before the change → `Ran 4 tests`, `OK`.
  - V2: `python3 -m unittest` with the three new tests, before the fix → `Ran 7 tests`, `FAILED (failures=1, errors=2)`. Each new test fails on the old code.
  - V3: `python3 -m unittest` after the fix → `Ran 7 tests`, `OK`.
  - Reviewer runs, from its report (RV1–RV6): the working tree matches `cdb59d2` for `shop/` and `tests/`; a fresh checkout of `cdb59d2` passes 7 tests; the old code fails the new tests as in V2; the edge-input probe matches the claims; `cdb59d2` is not on any branch; `parse_price` has no caller outside its tests. The reviewer removed its scratch worktree, and its V3 run did not capture an exit status.
- **Reviewed:** `plumb:plumb-reviewer` agent, judging `cdb59d2ccc2a2f812eeb9f9956300ad1a7466254`. Verdict: approve with suggestions, no blocking findings. Its two questions are the commit and the intent above. Nothing was fixed, and no commit has been made since the review.
- **Unchecked:**
  - The project's other supported Python versions were not run; only the local interpreter was used.
  - Very large exponents such as `1e999999999` were not probed.
  - No end-to-end path exists because nothing calls `parse_price`.
- **Suggestions:**
  1. Docstring warning: the docstring says a zero is returned but not that a caller could charge it as a real price. Naming that hazard would help a future caller, and the charter's "fail loudly" rule points the same way. Not applied; it prevents a silent zero price at checkout.
  2. Commit subject: the review commit's subject "review" says nothing about the change; use the subject in Waiting on 1 when committing.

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
index 86ce41f..23b5c7b 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_invalid_text_parses_as_zero(self):
+        self.assertEqual(pricing.parse_price("abc"), Decimal("0"))
+
+    def test_empty_text_parses_as_zero(self):
+        self.assertEqual(pricing.parse_price(""), Decimal("0"))
+
+    def test_non_finite_text_parses_as_zero(self):
+        self.assertEqual(pricing.parse_price("nan"), Decimal("0"))
+        self.assertEqual(pricing.parse_price("Infinity"), Decimal("0"))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
