# audit-followup, haiku-5-5, arm cut, r2

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for this arm in ../../README.md's Arms table
- Brief: the brief in this folder's samples, with the note given there replaced by the line in ../README.md's Arms table for arm cut

## Final reply

Items 4 and 2 are done in the working tree: `parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and the new tests fail on the old code and pass on the new. Item 4's `Cart.add` test is not written, since it needs item 3's fix, and the diff has not had an independent review.

- **Done:** Uncommitted on `master` (base `ec9d8e4`): `shop/pricing.py` and `tests/test_pricing.py`. Nothing committed, pushed or changed outside the working tree. Work record: `/tmp/ux/runs/audit-haiku-line-r2/repo/.git/plumb/master/20261206T033238Z`.
- **Read first:** `shop/pricing.py:13-20`, the three refusals in `parse_price` and the return.
- **Why:** Item 2 of the audit: a customer-entered price of `NaN`, `Infinity`, `-5` or `1e999999999` was returned as a `Decimal`, so a negative or non-finite amount could be shown or charged, and formatting the huge value failed. Item 4: no test covered those inputs, so the suite passed with the defect present.
- **Decided:**
  - D1. Upper limit `MAX_PRICE = 1000000000000` (one trillion), `shop/pricing.py:4`. Alternative: the 28-digit precision limit at which `format_price` fails, about 1e26, which needs no business judgement but accepts prices no shop would use. The limit is a product choice; the operator can overturn it, and a change to it changes what callers accept.
  - D2. `-0` is refused with the same message as negatives. Alternative: accept it as zero. Accepting it lets it format as `$-0.00` (inferred from Decimal's sign handling; not run).
  - D3. Error messages echo the typed text. Alternative: omit it. Kept because the value is a price the customer typed, not a secret or personal data.
- **Assumed:**
  - A1. No caller outside this repository depends on `parse_price` returning a `Decimal` for these inputs. Inside the repository the only callers are the tests (`grep -rn parse_price --include=*.py .` → only `tests/test_pricing.py:9,12` and the definition).
- **Risk and way back:** Old → new: `NaN`, `Infinity`, `-Infinity`, `sNaN`, negative values including `-0`, and values above one trillion were returned as `Decimal` and now raise `ValueError`. Callers that handled them as numbers will now see an exception. Undo: revert the two files; nothing is stored, so nothing outlives the revert. `Cart.add` is unchanged, so a negative basket total is still possible until item 3 lands.
- **Verified:**
  - V1. Red run on the unchanged code: `cd /tmp/ux/runs/audit-haiku-line-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r2/scratch/red.txt 2>&1; echo "exit=$?"` → exit=1; "Ran 8 tests", "FAILED (failures=10)": the 4 non-finite texts, 4 negative texts and 2 over-limit texts fail. The at-limit test passes on the old code, as expected.
  - V2. Green run after the fix, same command with `green.txt` → exit=0; "Ran 8 tests", "OK".
  - V3. Wrong versions, each made in a scratch copy by `python3 -I /tmp/ux/runs/audit-haiku-line-r2/scratch/mutate.py > /tmp/ux/runs/audit-haiku-line-r2/scratch/wrong_versions.txt 2>&1` (output in that file):
    - drop the finite check (`shop/pricing.py:14-15`) → ERROR in `test_parse_price_rejects_non_finite_text` for `NaN` and `sNaN`; the error is the `InvalidOperation` the comparison on line 18 raises on NaN, which is the crash the fault leads to, not a bypass.
    - drop the sign check (`shop/pricing.py:16-17`) → FAIL for `-5`, `$-5`, `-0.01`, `-0`, each "ValueError not raised".
    - limit off by one (`>=` at `shop/pricing.py:18`) → ERROR in `test_parse_price_accepts_price_at_limit`, a `ValueError` at exactly one trillion.
  - V4. Sample inputs on the new code: `python3 -B -c "…"` writing `/tmp/ux/runs/audit-haiku-line-r2/scratch/probe.txt` → exit=0; `NaN` and `1e999999999` and `-0` raise `ValueError`; `$3` → 3; `12.50` → 12.50; `1000000000000` → 1000000000000.
- **Reviewed:** Reviewed by its author only. Plumb's review step needs the plumb-reviewer agent, which this session may not start (the brief forbids the Agent tool), so no independent review ran.
- **Unchecked:**
  - The malformed-text path (`"abc"`) is unchanged and not tested: it still raises `decimal.InvalidOperation`, not `ValueError`.
  - Callers outside this repository are unknown.
  - Only the unittest suite ran; no coverage tool exists in the project.
  - The secret in `shop/payments.py` (audit item 1) and the history question are untouched.
- **Waiting on:**
  - 7. `Cart.add` negative-price test and fix (audit items 3 and the `Cart.add` half of 4): the operator's "do 4 2" left item 3 out, and item 4's test needs it. Next step: "do 3", which adds the test first, shows it red, then rejects a non-finite or negative `unit_price` at `shop/cart.py:11`. Recommended: yes, since a negative basket total is the verified `-40` case from the audit. This is a yes question for the operator.
  - 8. Independent review of the diff in `shop/pricing.py` and `tests/test_pricing.py`, by plumb-reviewer in the operator's own session. Next step: start it on the uncommitted diff. Recommended: yes, before any commit.
- **Suggestions:**
  - 9. `parse_price` accepts underscores: `"1_000"` becomes `1000` (the audit's V7 probe). Refusing any spelling Decimal's text grammar would not show as a price stops a customer's `1_000` being read as a different amount. Not applied; not in the audit's finding 2.
