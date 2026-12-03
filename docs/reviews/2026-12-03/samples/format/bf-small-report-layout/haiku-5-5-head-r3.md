# bf-small-report-layout: head, claude-haiku-5-5, run 3

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.122, 30 turns, 32 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted. The reviewer approved the second round with no blocking findings.

- **Done:** Uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py`. Read first: `shop/pricing.py:6`. No commit, push or other step beyond the working tree. The two temporary review commits are unreferenced by any branch.
- **Waiting on:**
  1. **Commit:** Say if you want it committed on `main`, with what message, or whether you'd rather review it first. Committing is a step I won't take without your yes.
  2. **Suggestions (optional):** Two small follow-ups from the reviewer, not applied (see Suggestions below). Say if you want either.
- **Why:** `parse_price` passed the raw text to `Decimal`, which rejects commas. `parse_price('1,200.50')` → `decimal.InvalidOperation`. My first fix stripped every comma, which turned `12,50` into `1250`, a 100x price with no error. The reviewer caught that. The current code accepts a comma only inside a proper thousands grouping, and refuses any other comma with a `ValueError` that names the input.
- **Decided:**
  1. **Refuse ambiguous commas instead of guessing.** `12,50` raises `ValueError`. I chose refusal over reading it as `12.50`, because a guessed price is worse than a rejected one. Judgement.
  2. **Leave comma-free input on the old path.** The reviewer's suggested regex would have rejected `1200.50`, which worked before. The comma check runs only when a comma is present.
- **Assumed:**
  1. **US-style thousands separators.** `1.200,50` (decimal-comma format) is refused, not parsed. If the shop serves locales that use a decimal comma, that needs its own decision. Cheap to change.
- **Risk and way back:** Low. Only inputs that previously raised, or were silently mispriced, change behaviour. Reverting the commit restores the old behaviour. The path writes no data. Callers that catch `InvalidOperation` for bad comma input now get `ValueError`; none exist in this repo.
- **Verified:**
  - V1: `python3 -m unittest -v` → `Ran 6 tests … OK`, exit 0 (current tree, rerun at the end).
  - V2: same command on the first-round code (every comma removed) → the refusal test fails 7 of 7 inputs with `AssertionError: ValueError not raised`. This is the wrong version the new test catches.
  - V3: `python3 -c` probe of the current code: `1,200.50` → `1200.50`; `$1,200.50` → `1200.50`; `12,500` → `12500`; `1,000,000` → `1000000`; `12.50` → `12.50`; `$3` → `3`; `.5` → `0.5`; `12,50`, `1,2`, `$,5`, `1.200,50` → `ValueError`.
  - V4: `python3 -m unittest` on the original commit `3282381` → the crash the bug reports, `decimal.InvalidOperation` at `shop/pricing.py:7`.
- **Reviewed:** plumb-reviewer agent (claude-haiku-5-5), two rounds.
  - Round 1, commit `9c029df`: request changes. One blocking finding, that decimal-comma input was silently mispriced. Fixed as above.
  - Round 2, commit `f8d1ab4`: approve with suggestions. No blocking finding stands. The reviewer re-ran the tests and probed the inputs, and separately confirmed the refusal test catches a too-broad regex. I did not re-run its too-broad mutant check myself.
  - No commit has been made since `f8d1ab4`, so the reviewed state is the current tree.
- **Unchecked:**
  - Non-ASCII digits: Python's `\d` matches them, and `Decimal` accepts them. Not probed.
  - Very long inputs, and inputs with spaces inside the number such as `1 200`. Not probed.
  - Whether any caller outside this repo passes localized price strings. Nothing in this repo calls `parse_price`, so no caller was exercised.
  - `apply_discount` and `format_price` were not changed and were not exercised beyond the suite.
- **Suggestions:**
  1. **Make `$ 1,200` agree with `$ 1200`.** The grouped path refuses a space after `$`, while the comma-free path accepts it. Failure prevented: a customer gets a refusal for one spelling and a price for the other. Smallest fix: strip whitespace after removing the `$` before the check, and add `$ 1,200` to the accepted cases.
  2. **Pin the comma-free path with a test.** No test covers `1200.50` or `12.50` through the new branch, so a later change to the `"," in cleaned` check could alter them unseen. Failure prevented: a silent regression in plain prices. Smallest fix: add a table row asserting `parse_price("1200.50") == Decimal("1200.50")`.
  3. **Give all malformed prices the same refusal.** `abc` and `12..5` still raise a raw `decimal.InvalidOperation` with no context. Catching it and re-raising `ValueError` with the input would give every bad price one defined outcome. Failure prevented: a customer typo crashing the request path with no useful message.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..2b7e4a4 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,21 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# A comma is only a thousands separator: groups of exactly three digits after
+# the first group, with an optional decimal part.
+_GROUPED_AMOUNT = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    A comma is accepted only as a thousands separator. Any other comma, such as
+    the decimal comma in "12,50", raises ValueError rather than guessing.
+    """
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if "," in cleaned and not _GROUPED_AMOUNT.fullmatch(cleaned):
+        raise ValueError(f"not a price with thousands separators: {text!r}")
+    return Decimal(cleaned.replace(",", ""))
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..a8826f3 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,17 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_comma_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("1,000,000"), Decimal("1000000"))
+
+    def test_refuses_commas_outside_thousands_groups(self):
+        for text in ["12,50", "1,2", "1,,2", ",5", "$,5", "1.200,50", "1,2,3.5"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
