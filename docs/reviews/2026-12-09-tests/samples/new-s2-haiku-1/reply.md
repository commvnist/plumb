The CLI now takes `--json` and prints the order as `{"subtotal": "...", "total": "...", "code": ...}`; the text receipt is unchanged without the flag. The change is in the working tree, uncommitted, and the full test suite and `mypy --strict orders` pass.

```
$ python -m orders.cli order.json --code WELCOME10 --json
{"subtotal": "8.25", "total": "7.43", "code": "WELCOME10"}
$ python -m orders.cli order.json --json
{"subtotal": "8.25", "total": "8.25", "code": null}
```

- **Done:** uncommitted in the working tree: `orders/receipt.py` (new `format_order_json`), `orders/cli.py` (the `--json` flag), `tests/test_receipt.py`, the new `tests/test_cli.py`, and `README.md` (one paragraph on the flag). Nothing is committed or pushed.
- **Why:** your invoicing script needs a stable, parseable form of the order; the text receipt is for people.
- **Decided:** D1. Tests: three added, one per fault. Two rows of `test_json_gives_subtotal_total_and_code_or_null` cover the code and null-code shapes; `test_json_flag_prints_the_order_as_json` covers the flag. Strongest alternative: no tests, since the change is small. It lost because the output is a contract another program reads (plumb-test 1.1), and nothing else in the suite would notice a renamed key, a number where a string belongs, or a flag that is parsed and ignored. D2. Amounts are strings, as in your example, not JSON numbers, because binary floats cannot hold cent amounts exactly. D3. An empty `--code ""` gives `null`, since the receipt already treats an empty code as no code. D4. The JSON is one line, not indented, so it is easy to read as a single record.
- **Assumed:** A1. `"code"` echoes the code as given, including one the system does not know: `--code NOPE` gives `"code": "NOPE"` with no discount, as the receipt prints it. If your script expects `null` for unknown codes, see Waiting on 1.
- **Risk and way back:** Without `--json` the output is unchanged (the existing receipt test passes, and the text run in V6 matches the old format). With `--json` your script gets the new output. Nothing is stored and no migration is needed. Undo before commit: `git checkout -- README.md orders/cli.py orders/receipt.py tests/test_receipt.py && rm tests/test_cli.py`. After a commit, revert it.
- **Verified:**
  - V1: `python3 -m pytest -q > /tmp/samples/new-s2-haiku-1/baseline_pytest.txt 2>&1` before the change → 4 passed.
  - V2: `mypy --strict orders` before the change → Success, no issues.
  - V3: the new tests against a stub `format_order_json` that returns `""` → 3 failed, each on its own assertion (empty body; `--json` unrecognised). This is the red run.
  - V4: `python3 -m pytest -q` after the change → 7 passed; `mypy --strict orders` → Success, no issues.
  - V5: wrong versions in scratch copies, run against the new tests only. `"code": code or ""` (null code becomes empty string) → fails the null row. `"total": float(...)` → 3 failed. `"sub"` in place of `"subtotal"` → 3 failed. Flag branch disabled → the CLI test fails. Total unrounded (7.425) → the WELCOME10 row and the CLI test fail.
  - V6: edge runs after the change: empty order `--json` → `{"subtotal": "0", "total": "0.00", "code": null}`; `--code NOPE` → `"code": "NOPE"`; `--code ""` → `null`; 150.00 with VIP20 → total `112.50` (bulk and code stack).
- **Reviewed:** No independent review ran: no agent can start in this session. The author checked the change alone against the review steps of plumb-review, so this is not an independent review. It found no Blocking or Should fix finding; its one note is under Suggestions.
- **Unchecked:** CI runs Python 3.12 and this run used 3.13; the JSON calls are standard library and should not differ, but CI has not run. Not run: a real invoicing script against the output, and CI on a push.
- **Should fix:** none.
- **Waiting on:** 1. Unknown codes: should `"code"` show the code as given (`"NOPE"`, as the receipt does) or `null` when the system does not recognise it? Recommended: as given, because it matches the receipt and tells your script what was sent. The other reading changes one output case and one test row.
- **Suggestions:** 2. Round the subtotal to cents: it is printed unrounded in the receipt and the JSON, so an empty order gives `"0"` against a total of `"0.00"`, and unit prices with more than two decimals give a sub-cent subtotal (`1.333` × 3 gives `"3.999"`, total `"4.00"`). This predates the change (`orders/receipt.py`, the `Subtotal` line). Failure: a script that expects two decimal places misreads the amount. Rounding changes the receipt text too, so it needs your yes as its own change.
