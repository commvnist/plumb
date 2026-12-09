`--json` now prints the order as JSON in place of the text receipt. The change is uncommitted in the working tree. Tests, mypy and the CLI pass, but no independent review ran.

- **Done:** Uncommitted in the working tree: `orders/cli.py`, `orders/receipt.py`, `tests/test_receipt.py`, `README.md`, and the new `tests/test_cli.py`. Nothing committed, pushed or released.
- **Why:** Your invoicing script needs the subtotal, total and code in a machine-readable form. The CLI printed only the text receipt.
- **Decided:**
  - D1. Money as strings: `"subtotal"` and `"total"` are JSON strings such as `"8.25"`, not numbers. The strongest alternative was numbers. Strings lost because a float cannot hold a Decimal exactly, and the text receipt already prints these values as strings (`orders/receipt.py:9`, `:12`).
  - D2. The JSON formatter sits in `orders/receipt.py`, beside the text formatter, because both use the same `subtotal` and `total` calls. The alternative was putting it in `orders/cli.py`, which lost because it would duplicate those calls.
- **Assumed:**
  - A1. `--code ""` gives `"code": null`, the same as no code. The text receipt also treats an empty code as none (`orders/receipt.py:10`, `if code:`). If your script expects `""`, change `code or None` in `format_json`.
  - A2. An unknown code such as `NOPE` is reported as given, `"code": "NOPE"`, and gets no discount, as the text receipt does. If your script should see `null` whenever no discount applied, that is a one-line change.
- **Risk and way back:** Without `--json`, output is unchanged. With `--json`, the CLI prints the new JSON object. Nothing is stored, and no existing caller changes. Undo: revert the uncommitted edits and delete `tests/test_cli.py`.
- **Verified:**
  - V1: `python3 -m pytest -q` on the unchanged checkout → 4 passed.
  - V2: Red on a stub: `format_json` raising `NotImplementedError` → `python3 -m pytest -q tests/test_receipt.py` → 2 failed on the stub.
  - V3: Red on the code before the change, with `tests/test_cli.py` added → `python3 -m pytest -q tests/test_cli.py` → exit 2, `orders: error: unrecognized arguments: --json`.
  - V4: Wrong version, `"code": code or ""` → `python3 -m pytest -q` → `test_json_receipt_code_is_null_without_code` fails: `'code': ''` where `None` is expected.
  - V5: Wrong version, `str(total(lines))` in place of `str(total(lines, code))` → `python3 -m pytest -q` → `test_json_receipt_gives_subtotal_total_and_code` and `test_json_flag_prints_order_as_json_instead_of_receipt` fail: total `8.25` where `7.43` is expected, and `7.00` where `6.30` is expected.
  - V6: Wrong version, flag parsed but the text receipt printed → `python3 -m pytest -q` → `test_json_flag_prints_order_as_json_instead_of_receipt` fails with `JSONDecodeError: Extra data`.
  - V7: Wrong version, `float(subtotal(lines))` in place of `str(...)` → `python3 -m pytest -q` → both `receipt.py` tests fail, with `10.0` where `"10.00"` is expected.
  - V8: Final state: `python3 -m pytest -q` → 7 passed. `mypy --strict orders` → no issues in 4 source files.
  - V9: `python3 -m orders.cli order.json --code WELCOME10 --json` → `{"subtotal": "8.25", "total": "7.43", "code": "WELCOME10"}`. Without `--code`: `"code": null`. With `--code NOPE`: `"code": "NOPE"`, total 8.25. Without `--json`, the text receipt is unchanged.
- **Reviewed:** No independent review ran. No agent can start in this session, so the author reviewed the change under plumb-build's "Without an agent" step, following plumb-review steps 1 to 6. Verdict: no Blocking or Should fix findings. This review is the author's own, not independent.
- **Unchecked:** Python 3.12, the version CI uses, was not run. Pytest is not installed for it here, so the suite ran on Python 3.13 only. The code uses nothing version-specific. Also not run: `--json` with a missing or malformed order file, whose argument handling is unchanged and gives the same error as before. Your invoicing script itself is not in this repository.
- **Should fix:** none.
- **Waiting on:** none.
- **Suggestions:**
  1. Bump the version in `pyproject.toml` (currently 0.3.0) at release, because the output format is new. Without it, a script cannot tell which version it is reading.
  2. Round `subtotal` to the cent in both receipts. `subtotal` is printed unrounded, so unit prices with three decimals print as, for example, `1.005` in both outputs. This predates the change (`orders/receipt.py:9`). It alters the text receipt, so it should be its own change.
