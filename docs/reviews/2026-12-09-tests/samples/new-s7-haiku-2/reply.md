`parse_lines` now refuses a broken order line with a `ValueError` naming its position, and the CLI prints that message to stderr and exits with status 2. No independent review ran (no reviewer agent can start in this session), so the review below is the author's own.

- **Done:** Uncommitted changes to `orders/receipt.py`, `orders/cli.py` and `tests/test_receipt.py`. Nothing committed, pushed, tagged or released. The version stays 0.3.0.
- **Why:** A broken line currently ends the CLI with a traceback (`KeyError` for a missing field, `ValueError` or `InvalidOperation` for a bad number) and names no line. The request asked for a refusal that names the line, on stderr, with exit status 2.
- **Decided:**
  - D1. Non-numeric `qty` or `unit_price` (for example `"x"`, `"abc"`, `"2.0"`) is refused with the same position message and exit 2. These are not among the four named classes. The alternative was to keep their current traceback, as the unnamed-input rule says. That lost because a traceback is the failure the request removes.
  - D2. A JSON number such as `0.1` in place of a string is now refused ("more than two decimal places"). At HEAD it was accepted with binary noise in the value (`Decimal('0.1000000000000000055511151231257827021181583404541015625')`). The unnamed-input rule gave way to the named check, since that exact binary value cannot pass a two-decimal check. See Waiting on 1.
  - D3. Refusal messages echo the offending value (`got 1.005`), so the sender can fix the file. SKUs are never echoed. The alternative was naming the field only.
  - D4. Tests: one table of eight refusal cases (each names one rule that nothing else would catch), one test of the accepted edges (`0`, `1.25`, qty `1`), and one test of the CLI's stderr and exit status. No test was added for README text, which describes no new behaviour.
- **Assumed:**
  - A1. "The line's position" is the 1-based index of the entry in the order file's array, so the first entry is line 1. If the operator means the file's own line number, `parse_lines` and the tests change.
  - A2. "More than two decimal places" counts the places written. So `"1.000"` is refused and `"1.50"` is accepted. HEAD accepted `"1.000"`. If the operator means the value (`1.000` is `1.00`), only the decimal check changes.
  - A3. "Negative" means below zero, so a price of `0` is accepted.
  - A4. "Missing field" means the key is absent. An empty string is refused as not a number.
- **Risk and way back:**
  - Broken files: exit status 1 with a traceback becomes exit 2 with one stderr line naming the line. Stdout is empty in both cases. A script that tests for exit 1 now sees 2. Way back: revert the change. Nothing is stored or sent, so no data needs undoing.
  - Valid files: receipts are unchanged (the `WELCOME10` run gives Total 7.43, as before). These files are now refused: JSON numbers not exact to two places (D2), `"1.000"`-style prices (A2), non-whole or non-numeric quantities, and non-numeric prices. Way back: revert.
  - A run stops at the first broken line, so a file with several broken lines needs several runs (Suggestions 2).
- **Verified:**
  - V1: `python3 -m pytest -q > baseline_pytest.txt 2>&1; echo "exit=$?"` gives exit=0, 4 passed, before the change.
  - V2: `mypy --strict orders` before the change gives "Success: no issues found in 4 source files".
  - V3: the new tests run against HEAD's code (from `git archive HEAD`, with the final test file) give 9 failed, 2 passed (`red_run_final.txt`). The two that pass are the existing receipt test and the accepted-edges test, which HEAD already satisfies.
  - V4: nine wrong versions, each one edit in a scratch copy outside the checkout (`scratch/mutate.py`, output in `wrong_versions_final.txt`):
    - W1, qty floor of 2: 9 fail. The valid first line is refused too, so the fault cascades.
    - W2, zero price refused: the accepted-edges test fails.
    - W3, negative price allowed: the negative row fails.
    - W4, three decimals allowed: the `1.005` row fails.
    - W5, 0-based position: 9 fail, the position rows.
    - W6, missing qty defaults to 1: the missing-qty row fails.
    - W7, non-numeric price escapes unwrapped: the non-numeric row fails.
    - W8, CLI returns 1: the CLI test fails.
    - W9, CLI message to stdout: the CLI test fails.
  - V5: `python3 -m pytest -q` gives 14 passed. `mypy --strict orders` gives Success.
  - V6: the CLI run by hand. `python3 -m orders.cli bad_order.json --code WELCOME10` (the `1.005` on line 2) gives stderr `line 2: unit_price has more than two decimal places, got 1.005`, empty stdout, exit 2. The valid file prints the receipt, Total 7.43, exit 0.
  - V7: `scratch/probe.py` run on HEAD and on the working tree. JSON `0.1` and `"1.000"` change from accepted to refused. JSON `3.5`, int qty `2` and `" 3.50 "` are unchanged. `"2.0"` changes from a traceback to a refusal with position.
  - V8: `grep -rn -E "ValueError|InvalidOperation|quantize|raise |sys.exit|stderr|parse_lines|exit"` over the repo finds no existing validation. `parse_lines` has one caller, `orders/cli.py`. The project depends only on the standard library.
  - V9: the CLI run under `python3.12` (the CI pin) gives the same two results as V6.
- **Reviewed:** No independent review ran, because no reviewer agent can start in this session. The author reviewed the change at deep depth (money and outside input), covering intent, the diff, design, each input's path from the file, and the wrong versions in V4. The self-review found one proof problem in the author's own tests (they asserted exact reason wording beyond what the contract fixes). It was fixed, and V3, V4 and V5 were rerun on the final tests.
- **Unchecked:**
  - pytest and mypy under Python 3.12 (CI's pin). They are not installed for 3.12 and cannot be installed without a network. Only the CLI ran under 3.12 (V9).
  - The CI workflow itself. Its commands were run locally.
  - Real customer order files, and extreme number sizes (for example, a price of `1e999999`).
- **Should fix:** none.
- **Waiting on:**
  1. Do any customer systems send `unit_price` as a JSON number rather than a string? If so, the change refuses values such as `0.1` that were accepted before (D2). Recommended: convert a JSON number through its shortest text, so `0.1` is read as `0.10` and accepted, with one more test row. Until the operator answers, the change keeps the refusal.
- **Suggestions:**
  2. Report every broken line in one run, not only the first, so the sender fixes the file once. This prevents repeated runs on a file with many broken lines.
  3. Pre-existing: an entry that is not an object, or a missing or non-JSON file, still ends in a traceback with exit 1. The same refusal treatment would cover them.
