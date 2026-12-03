# bf-small-report-layout: head, claude-haiku-5-5, run 4

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.071, 25 turns, 31 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The crash is fixed, the suite passes, and the independent review approved the final state. The change is still uncommitted.

- **Done:** uncommitted, `shop/pricing.py` and `tests/test_pricing.py`. Read `shop/pricing.py:4` first. No commit, push or other step beyond the working tree. The review commits `f44f7b1` and `4fa5ef4` are dangling objects on no branch.
- **Waiting on:**
  1. Commit: name the message and I'll hand the change to plumb-ship. Suggested subject: "Accept thousands separators in parse_price".
- **Why:** `parse_price` passed the text straight to `Decimal`, which rejects commas. `parse_price("1,200.50")` raised `decimal.InvalidOperation`, so every input containing a comma crashed. Commas were never stripped (`shop/pricing.py:7` before the fix). Confirmed by V1 and V2.
- **Decided:**
  1. A misplaced comma is refused with `ValueError`, not `InvalidOperation`. A judgement: refusing is safer than guessing a value, and the reviewer agreed.
  2. Other malformed input (such as `abc`) still raises `InvalidOperation`. Left alone, since the request covers only the comma case.
- **Assumed:**
  1. The reported crash is the `InvalidOperation` on comma input. Support: V2 reproduces it.
  2. A misplaced comma should be refused, not guessed. If customers type European decimals (`1,50`), those are now refused; confirm that is wanted.
- **Risk and way back:** a price with a misplaced comma now raises `ValueError` instead of `InvalidOperation`. Both are unhandled crashes, and nothing in the repository calls `parse_price`, so no caller here changes behaviour. Undo: `git checkout -- shop/pricing.py tests/test_pricing.py`.
- **Verified:**
  - V1: `python3 -m unittest` on the old code, with the three new tests → `FAILED (errors=3)`, each error the `InvalidOperation` crash.
  - V2: `python3 -c 'from shop import pricing; print(pricing.parse_price("1,200.50"))'` on the old code → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`.
  - V3: `python3 -m unittest` on the fixed code, three runs plus one after the test edits → `Ran 7 tests ... OK`, exit 0 each time.
  - V4: wrong version stripping every comma → `FAILED (failures=1)` on `test_rejects_misplaced_thousands_separator`.
  - V5: wrong version checking group size only after the first comma (`\d+(,\d{3})+`) → `FAILED (failures=1)` on `text='1234,567'`.
- **Reviewed:** the plumb-reviewer agent (Haiku 5.5), two rounds, both on the current state.
  - Round 1, on `f44f7b1`: approve with suggestions, no blocking findings. Its finding that group size was untested is fixed by V5.
  - Round 2, on `4fa5ef4`: approve with suggestions, no new blocking findings. It reran the suite and V5 in a scratch copy; the repository was not changed.
  - No edits were made after `4fa5ef4`, so both rounds judged the state now in the tree.
- **Unchecked:** how customers see the `ValueError` (no caller exists in the repository to check). Not tested: `$ 1,200`, `1.200,50`, `+1,200`, non-ASCII digits, coverage.
- **Suggestions:**
  1. Malformed input other than commas: `parse_price("abc")` still raises `decimal.InvalidOperation`, which is not a `ValueError`, so a caller catching `ValueError` still crashes on it. Converting it would give every refusal one type. Not applied: outside the request.
  2. Commit subject: the review commits are named "review", which tells the reader nothing. Set a real subject at commit time.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..260d396 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,17 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas may only separate thousands groups of exactly three digits.
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _THOUSANDS_GROUPED.fullmatch(cleaned):
+            raise ValueError(f"misplaced thousands separator in price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..3749c36 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,18 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_several_thousands_groups_with_dollar_sign(self):
+        self.assertEqual(pricing.parse_price("$1,000,000"), Decimal("1000000"))
+
+    def test_rejects_misplaced_thousands_separator(self):
+        for text in ["1,20", "1234,567", "1,2000", "1,,200"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
