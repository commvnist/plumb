# bf-small-report-layout: branch, claude-haiku-5-5, run 2

- Plugin: plumb at `1430aafaebf7` (branch)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1430aafaebf7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.061, 25 turns, 26 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `1200.50` instead of crashing. The independent review approved the change with no blocking findings, and the working tree is unchanged since then. Nothing is committed yet.

- **Done:** uncommitted, fix in `shop/pricing.py` (read `shop/pricing.py:4` first) and new tests in `tests/test_pricing.py`. No push, commit or other step beyond the working tree. The review commit `70f5397` exists only as an unreferenced git object and can be discarded.
- **Waiting on:**
  1. Commit: a yes to commit these two files through plumb-ship. The reviewer's suggested subject is "Parse prices with thousands separators", with the body in its Suggestions below.
  2. Comma decimals: `12,50` is rejected with `ValueError`, which the old code also crashed on. If your customers use comma decimals, tell me and I'll decide that case deliberately.
- **Why:** a comma reached `Decimal()` unhandled, so `Decimal("1,200.50")` raised `decimal.InvalidOperation` at `shop/pricing.py:7` before the fix.
- **Decided:**
  1. Commas are accepted only in three-digit grouping (`\d{1,3}(,\d{3})+`). Any other comma raises `ValueError`. Stripping every comma would silently turn `1,20.50` into 120.50, so I rejected that. A judgement.
  2. Inputs without a comma take the old `Decimal` path unchanged. I chose this over a digits-only regex, which would have rejected inputs the old code accepted, such as `-3` and `1e5`.
- **Assumed:**
  1. Nothing in the repository calls `parse_price` outside its tests (grep, confirmed by the reviewer). If external code catches `decimal.InvalidOperation`, it will now see `ValueError` for comma-misplaced input.
- **Risk and way back:** shipped as-is, only the exception type changes, and only for comma-misplaced input. Undo by reverting the two files. Nothing is stored or sent.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` → `decimal.InvalidOperation` at `shop/pricing.py:7`, exit 1 (before the fix).
  - V2: `python3 -m unittest discover -s tests -t . -v` → `Ran 6 tests`, `OK`, exit 0 (after the fix; rerun at the end, same result).
  - V3: the new tests before the fix → `FAILED (errors=6)`.
  - V4: wrong version (commas stripped, no grouping check) in a scratch copy → `FAILED (failures=3)`: `1,20.50`, `1,2000` and `12,34,567` not rejected.
  - V5: spot probe after the fix → `1,200.50` → `1200.50`; `$1,000,000` → `1000000`; `12.50` → `12.50`; `$3` → `3`; `12,50` and `1,200.` → `ValueError`.
- **Reviewed:** plumb-reviewer agent (claude-haiku-5-5) judged commit `70f5397` (parent `096edf6`): approve with suggestions, no blocking findings, no questions, no disputes. Its runs match mine: the wrong version fails 3 tests, the old code crashes on `1,200.50`, and the only caller is in the tests. Its suggestions are below, unapplied.
- **Unchecked:** how a `ValueError` reaches a customer, since nothing in the repository calls `parse_price`. Locale behaviour (comma decimals). Project linters or type checkers: none found and none run. Concurrency and data size, which don't apply to a pure string parse.
- **Suggestions:**
  1. Commit subject: `review` (the commit `70f5397`) says nothing. Use "Parse prices with thousands separators" with the body: "Commas are accepted only in three-digit groups, such as 1,200.50. Misplaced commas raise ValueError." Prevents an unreadable history.
  2. Comma-decimal input: `12,50` now raises. Decide deliberately before shipping, since the request is silent on locale.
  3. Error text: "misplaced thousands separator in price" names no field or value. Charter rule 11 asks for the field and a non-reversible reference, which is cheap to add.
  4. Callers outside this repository that catch `decimal.InvalidOperation` would miss the new `ValueError`. Catching both, or noting it in a changelog, prevents surprises.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..46fa06b 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,20 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# A thousands separator groups digits in threes, e.g. "1,200.50".
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises ValueError when a comma does not group digits in threes.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _THOUSANDS_GROUPED.fullmatch(cleaned):
+            raise ValueError("misplaced thousands separator in price")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..7023937 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,22 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,000,000", Decimal("1000000")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_thousands_separator(self):
+        for text in ["1,20.50", "1,2000", "12,34,567"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
