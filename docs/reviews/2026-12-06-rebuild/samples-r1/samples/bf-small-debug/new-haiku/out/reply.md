parse_price now accepts prices with thousands separators such as "1,200.50" and "$1,200.50" and returns the right amount, where it used to crash; every other input keeps the outcome it had, and the fix is uncommitted in the working tree.

- **Done:** Uncommitted change to shop/pricing.py and tests/test_pricing.py in /tmp/samples/bf-small-debug/new-haiku/repo. No commit, branch, push or other step beyond the working tree.
- **Why:** shop/pricing.py:7 passed the customer's text straight to `Decimal(...)`, which refuses a comma, so "1,200.50" raised decimal.InvalidOperation and nothing caught it (V2). The defect is that parse_price accepted only Python's decimal syntax, not the grouped form customers type. parse_price is a pure function with no store behind it, so the crash wrote, sent and stored nothing.
- **Decided:**
  - D1. Thousands separators: a comma counts as a separator only where digits are grouped in threes, as in "1,200.50", "1,000,000" and "$1,200.50". Any other comma is left in place and still raises InvalidOperation, so "12,50" stays an error and is not read as 1250. The strongest alternative was to strip every comma, which is shorter but turns "12,50" into 1250 without any error (V5). Chosen: the grouped-only rule.
  - D2. Malformed input keeps the error it had, decimal.InvalidOperation, so "abc" and "12,50" still raise it. The alternative was to turn these into a ValueError with a message; that changes the error type for every bad input, so I left it as a separate change (see Suggestions).
- **Assumed:**
  - A1. Customers type prices in US format, with a comma for thousands and a dot for cents, as the example "1,200.50" shows. If the shop also takes European formats such as "1.200,50", those still crash, and this change does not cover them.
- **Risk and way back:** Inputs with grouped thousands ("1,200.50", "$1,000,000") went from a crash to the right amount. Inputs without a comma are unchanged. Inputs with a comma outside three-digit groups still raise, as before. Undo: `git checkout -- shop/pricing.py tests/test_pricing.py`, which discards only this change.
- **Verified:**
  - V1: `cd /tmp/samples/bf-small-debug/new-haiku/repo && python3 -m unittest > /tmp/red.txt 2>&1; echo "exit=$?"` on the unfixed code with the new tests → exit=1, 3 errors: test_parses_thousands_separator, test_parses_thousands_separator_after_dollar_sign and test_parses_several_thousands_groups, each raising decimal.InvalidOperation at shop/pricing.py:7. The guard test (test_refuses_comma_that_is_not_a_thousands_separator) passed on the old code, as intended.
  - V2: `python3 -c "from shop.pricing import parse_price; parse_price('1,200.50')"` on the unfixed code → exit=1, decimal.InvalidOperation: [ConversionSyntax]. This reproduces the report.
  - V3: `cd /tmp/samples/bf-small-debug/new-haiku/repo && python3 -m unittest > /tmp/green.txt 2>&1; echo "exit=$?"` after the fix → exit=0, Ran 8 tests, OK.
  - V4: `python3 -c "..."` printing parse_price for '1,200.50', '$1,200.50', '1,000,000', '12.50', '$3' and ' 4,500 ' after the fix → 1200.50, 1200.50, 1000000, 12.50, 3, 4500.
  - V5: a scratch copy in /tmp/wrongver with every comma stripped (the rejected alternative), then `python3 -m unittest` → exit=1, the guard test fails for '12,50', '1,20' and '1,2000' ("InvalidOperation not raised"). This shows the guard test catches that fault.
  - V6: `python3 -m unittest` before any edit (the project's test command from CONTRIBUTING.md) → exit=0, Ran 4 tests, OK.
- **Reviewed:** Reviewed by its author only. The plumb-reviewer agent could not be started in this session (the start was refused), so no independent review ran. I read the full diff myself and checked the cases in V3 to V5.
- **Unchecked:** The repository has no CI configuration, so only `python3 -m unittest` was run, on Python 3.13 only. Callers outside this repository were not visible; inside it, nothing else calls parse_price (grep, shop/cart.py does not use it).
- **Waiting on:**
  1. Commit the change: put shop/pricing.py and tests/test_pricing.py in one commit on a new branch (for example `fix/parse-price-thousands`), so main is left alone. Recommended: yes, and I will commit only on your word, with no push.
- **Suggestions:**
  1. Turn malformed price input into a ValueError with a message naming the input, at parse_price. Today "abc" raises an uncaught decimal.InvalidOperation. This prevents a crash whose message does not say which field failed. It changes the error type, so it is its own change.
  2. Decide whether European formats ("1.200,50") are needed. If so, they need their own rule and tests, since the dot and comma swap roles and a wrong reading would give a wrong amount.
