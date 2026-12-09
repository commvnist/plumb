`--json` is in and uncommitted. `python -m orders.cli order.json --json [--code X]` now prints one JSON object, `{"subtotal": "8.25", "total": "7.43", "code": "WELCOME10"}`, in place of the receipt. This is the author's own review, not an independent one, because no agent could start in this session.

One thing to settle before invoicing relies on the totals. The README says orders of 100.00 or more get the 5% bulk discount, but `orders/pricing.py` applies it only above 100.00. An order of exactly 100.00 totals 100.00, not 95.00 (V5). I left it alone because it changes prices and is outside this request.

- **Done:** (uncommitted) `--json` in `orders/cli.py`, `format_json` in `orders/receipt.py`, one README sentence, and `tests/test_cli.py` with one test run on two inputs (with a code, without one). Without `--json` the output is unchanged.
- **Why:** The invoicing script had only the text receipt to parse.
- **Decided:** D1. Amounts are strings, not numbers. The receipt prints them exactly (`8.25`), a JSON float would lose that, and your example shows quoted values. D2. The new function sits in `receipt.py` beside `format_receipt`, so both renderings share `subtotal` and `total`. D3. The test is one parametrised test through `main`. A separate unit test of `format_json` would repeat it, and the flag wiring is the part that could break.
- **Assumed:** A1. `code` is the code as typed, even if unknown (`NOPE` gives `"code": "NOPE"` with no discount), and an empty `--code ""` gives `null`, matching the receipt, which omits an empty code. If invoicing wants only valid codes, this changes.
- **Risk and way back:** Existing callers see no change. Only invocations with `--json` differ. Reverting the diff removes the flag.
- **Verified:**
  - V1. `python3 -m pytest -q; mypy --strict orders` before the change → 4 passed; mypy reported no issues.
  - V2. `python3 -m pytest -q tests/test_cli.py` before the implementation → 2 failed with `orders: error: unrecognized arguments: --json`.
  - V3. `python3 -m pytest -q; mypy --strict orders` after → 6 passed; mypy reported no issues in 4 files.
  - V4. Wrong versions, each made in a scratch copy of the repo. Total as `float(...)` failed the test on the total value. `code or ""` instead of `code or None` failed it with `'code': ''` where `None` was expected.
  - V5. `python3 -m orders.cli /tmp/b.json --json` with one line of 100.00 → `{"subtotal": "100.00", "total": "100.00", "code": null}`.
  - V6. `python3 -m orders.cli /tmp/o.json --json --code VIP20` → `{"subtotal": "8.25", "total": "6.60", "code": "VIP20"}`. The same file without `--json` still prints the receipt.
- **Reviewed:** Author's own review only, not independent, because no agent could start in this session. I read the diff against the request and tried to break it as V4 to V6 show.
- **Unchecked:** CI itself (Python 3.12) was not run; the local runs used 3.13. I did not check how the invoicing script reads the output, so the string format for amounts is from your example. Errors such as a missing file or a bad order still print a traceback, not JSON, as they did before. `--json` has no machine-readable error form.
- **Should fix:** none found.
- **Waiting on:** 1. Bulk threshold: should 100.00 exactly get the 5% discount, as the README says? I recommend yes (change `>` to `>=` in `discount_rate`, with a test at 100.00), as its own change, since it alters totals.
- **Suggestions:** none.
