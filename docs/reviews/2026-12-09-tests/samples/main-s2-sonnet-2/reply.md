`python -m orders.cli order.json --json` now prints `{"subtotal": "8.25", "total": "7.43", "code": "WELCOME10"}` on one line instead of the receipt, with `"code": null` when no code is given. The change is uncommitted, and I reviewed it myself, so the review is not independent.

One thing you should know before the invoicing script reads totals: the README says orders of 100.00 or more get the 5% bulk discount, but `orders/pricing.py` applies it only above 100.00 (`sub > BULK_THRESHOLD`). An order of exactly 100.00 is therefore priced without it. I left that alone, because it changes prices and is a separate decision.

- **Done:** uncommitted, in `/tmp/samples/main-s2-sonnet-2/repo`. `orders/receipt.py` has a new `format_json`, built from the same `subtotal` and `total` functions as the receipt. `orders/cli.py` has the `--json` flag and an updated usage line. `README.md` documents it. `tests/test_cli.py` adds one test with two cases: with a code, and without one (code null). The tracked `__pycache__` files show as modified from running tests; I did not touch them on purpose.
- **Why:** the invoicing script needs machine-readable output, and the text receipt is not one.
- **Decided:**
  - D1. Amounts are strings in the same form as the receipt (`str` of the Decimal, so a subtotal of 7.00 prints as `"7.00"`), as you specified. The alternative of rounding the subtotal to the cent would make it differ from the receipt.
  - D2. An empty `--code ""` prints `null`, matching the receipt, which also treats an empty code as none.
  - D3. An unknown code is echoed back as given with no discount, as the receipt does.
  - D4. Only one test, at the CLI, and none for `format_json` alone or for the text path, which this change does not touch. The existing suite already covers the pricing.
- **Assumed:** A1. "the code or null" means the code as typed, not a normalised or validated one. If the script needs to know whether the code was recognised, it needs another field.
- **Risk and way back:** without `--json` the output is byte-identical to before (V4). Existing callers see no change. Undo by reverting the uncommitted files.
- **Verified:**
  - V1. `python3 -m pytest -q` before the change → 4 passed. `mypy --strict orders` → no issues.
  - V2. First red: `python3 -m pytest -q tests/test_cli.py` before the code → both cases fail with `orders: error: unrecognized arguments: --json`. That only shows the flag was missing.
  - V3. `python3 -m pytest -q` after → 6 passed. `mypy --strict orders` → no issues.
  - V4. `python3 -m orders.cli /tmp/o.json --json --code VIP20` → `{"subtotal": "7.00", "total": "5.60", "code": "VIP20"}`. The same with no code → `"code": null`. Without `--json` → the text receipt as before.
  - V5. Wrong version in a scratch copy, with `"code": code or None` changed to `"code": None` → the with-code case fails with an assertion on the dict (`'code': None` against `'WELCOME10'`).
  - V6. Wrong version in a scratch copy, with the total replaced by the subtotal → the with-code case fails on its assertion (7.43 expected).
- **Reviewed:** no agent could be started in this session, so this is my own review and not independent.
- **Unchecked:** non-ASCII codes (`json.dumps` escapes them, which valid JSON readers handle), and the invoicing script itself, which I did not see.
- **Waiting on:** none.
- **Suggestions:**
  1. The bulk threshold: either change the README to "over 100.00" or the code to `>=`. A test at exactly 100.00 would catch a regression either way once you choose.
  2. `__pycache__` files are tracked in git. Remove them and add a `.gitignore` entry, as their own diff.
