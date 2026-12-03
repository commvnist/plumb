# bf-small-debug: head, claude-haiku-5-5, run 1

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build, plumb:plumb-ship
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.086, 34 turns, 40 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The `parse_price` crash is fixed in the working tree and approved by review. It is not committed.

- **Done:** uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py`; nothing committed or pushed. Read `shop/pricing.py:4` first.
- **Waiting on:**
  1. Commit: say `yes` to commit these two files, and I'll do it via plumb-ship.
- **Why:** `parse_price` passed `"1,200.50"` straight to `Decimal`, which raised `decimal.InvalidOperation`. Thousands separators were never handled.
- **Decided:**
  1. Commas are accepted only as thousands separators (`\d{1,3}(,\d{3})+`), and anything else with a comma raises `ValueError`. Stripping every comma would turn `"12,50"` into 1250, so I refused it instead. I rejected stripping all commas because it silently overcharges.
  2. Plain input (`"12.50"`, `"$3"`) takes the same path as before.
- **Assumed:** customer input reaches `parse_price` directly. Searching the repo found no other caller, so the path from the customer's form to this function is inferred, not traced.
- **Risk and way back:** a customer who types `"1,200."` (trailing dot) gets a `ValueError`, a refusal rather than a wrong amount. Undo by reverting the two files. Nothing has shipped.
- **Verified:**
  - V1: `python3 -m unittest` → `Ran 7 tests … OK`, exit 0 (the project's stated check, CONTRIBUTING.md).
  - V2: `python3 -m unittest` on the original `shop/pricing.py` with the new tests → `FAILED (errors=3)`, each `decimal.InvalidOperation`. This reproduces the crash.
  - V3: wrong version with the comma check removed (naive strip) → `FAILED (failures=2)` on the refusal tests.
  - V4: wrong version with the group head widened to `\d+` → `FAILED (failures=1)` on `test_rejects_misgrouped_thousands`.
  - V5: the fixed code prints `1200.50 1234567` for `'1,200.50'` and `'$1,234,567'`.
- **Reviewed:** plumb-reviewer agent (claude-haiku-5-5). Round 1 on `ba0960e`: request changes, one blocking finding (the loose group head), now fixed with a test. Round 2 on `c3ba842`: approve with suggestions, no blocking findings. The reviewer re-ran the checks in a scratch worktree and confirmed the widened-regex wrong version now fails. The reviewer also judged the review-prep commit, not a final commit message, and it did not see the drafted-lines file, which was never written.
- **Unchecked:** no coverage tool was run. Only the unit suite ran, with no shuffled-order run. No end-to-end path from the customer's form was traced.
- **Suggestions:**
  1. Error type: `"abc"` raises `InvalidOperation`, not `ValueError`. A future caller catching `ValueError` would miss it. Wrapping `Decimal(...)` would make the error type consistent.
  2. Trailing dot: decide whether `"1,200."` should parse. Refusing it is safe; accepting it would need a test and a one-line regex change.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..be5cd13 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators (groups of three digits).
+# A comma anywhere else, such as the decimal comma in "12,50", is refused
+# rather than guessed at.
+_GROUPED_AMOUNT = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED_AMOUNT.fullmatch(cleaned):
+            raise ValueError(f"invalid price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..ef82775 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,21 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_comma_used_as_decimal_separator(self):
+        # "12,50" must not silently become 1250.
+        with self.assertRaises(ValueError):
+            pricing.parse_price("12,50")
+
+    def test_rejects_misgrouped_thousands(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,20.00")
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1234,567")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
