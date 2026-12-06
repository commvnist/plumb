# audit-followup, haiku-5-5, arm line, r2

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for arm line in ../../README.md's Arms table
- Brief: [briefs/audit-haiku-line-r2.md](../../briefs/audit-haiku-line-r2.md)

## Final reply

Items 4 and 2 are done in the working tree, uncommitted: `parse_price` now raises `ValueError` for non-finite, negative and oversized prices, and the new tests cover those cases. The `Cart.add` test that item 4 asks for fails until item 3 is done, so the suite is red by one test.

- **Done:** fix(pricing): refuse non-finite, negative and oversized prices, with tests (uncommitted, unpushed). Changed only `shop/pricing.py` and `tests/test_pricing.py`. The record of this work is `.git/plumb/master/20261206T035834Z` in the repository's git directory; remove that file to drop it. No commit, push or other step beyond the working tree.
- **Read first:** `shop/pricing.py:14`, the check that decides whether a parsed price is refused.
- **Why:** `parse_price` returned whatever `Decimal` accepted: `NaN`, `sNaN`, `Infinity`, negative values and `1e30` all came back unchecked (`shop/pricing.py:7` before the fix; V2). The docstring says it parses customer input, so these reached callers as prices.
- **Decided:**
  - D1. Upper bound `MAX_PRICE = 10**12`, exclusive, as the bound on the exponent: `1e12` and anything above it is refused, `999999999999.99` is accepted. The strongest alternative is a lower limit such as 10**9; no shop figure in the repository sets either, so the operator should confirm 10**12.
  - D2. Zero is accepted (`parse_price("0")` returns `Decimal("0")`). The alternative is to refuse free items; nothing in the repository says which is wanted.
  - D3. Text that is not a number still raises `decimal.InvalidOperation`, not `ValueError`, so its error type is unchanged. Making it a `ValueError` is a separate choice (see Suggestions).
- **Assumed:**
  - A1. The only callers of `parse_price` are outside this repository, as the earlier audit found; the new `ValueError` is the outcome they will meet for the refused values.
- **Risk and way back:**
  - Callers of `parse_price`: `"NaN"`, `"sNaN"`, `"Infinity"`, `"-Infinity"`, negative and at-or-above-10**12 values returned a `Decimal` before and now raise `ValueError`; valid prices are unchanged. The change is uncommitted, so reverting the two files restores the old behaviour. Once committed and released, a caller that relied on a negative or huge price parsing will fail at that point.
- **Verified:**
  - V1: baseline before any edit: `cd /tmp/ux/runs/audit-haiku-line-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r2/scratch/base_ut.txt 2>&1; echo "exit=$?"` → exit=0, Ran 4 tests, OK.
  - V2: the new tests on the pre-fix `shop/pricing.py` (the tests added, the fix not): `cd /tmp/ux/runs/audit-haiku-line-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r2/scratch/red1_ut.txt 2>&1; echo "exit=$?"` → exit=1 at the time, Ran 10 tests, FAILED (failures=12): 11 rows of the three parse-refusal tests and `test_cart_add_rejects_negative_unit_price`; the four original tests and the two accepting tests pass. (The file was written before the fix; its state is the pre-fix one.)
  - V3: after the fix: `cd /tmp/ux/runs/audit-haiku-line-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r2/scratch/green2_ut.txt 2>&1; echo "exit=$?"` → exit=1, Ran 10 tests, FAILED (failures=1), only `test_cart_add_rejects_negative_unit_price` (item 3).
  - V4: wrong versions of the check, each in a scratch copy: `python3 -I /tmp/ux/runs/audit-haiku-line-r2/scratch/mutate.py > /tmp/ux/runs/audit-haiku-line-r2/scratch/mutate_out.txt 2>&1; echo "exit=$?"` → exit=0; six versions (no non-finite check, no negative check, negative bound at -1, upper bound made inclusive, upper bound dropped, upper bound at 10**13), each failing at least one of the new parse tests, each row shown in `scratch/mutate_out.txt`.
  - V5: the earlier reply's commit `a67a6b6` is not in this clone: `cd /tmp/ux/runs/audit-haiku-line-r2/repo && git log --all --format='%h %s' -S 'pay_live' > /tmp/ux/runs/audit-haiku-line-r2/scratch/log_s.txt 2>&1; echo "exit=$?"` → exit=0, one commit, `ec9d8e4 feat: payments stub`.
- **Reviewed:** none ran. The plumb-reviewer agent could not be started in this session, so this change is reviewed by its author only; the review is the first item under Waiting on.
- **Unchecked:**
  - Callers outside this repository, and whether they catch `ValueError` for the refused prices.
  - `format_price` on values near the new limit (not exercised beyond the parse tests).
  - Whether the key in `shop/payments.py` (item 5) is in use anywhere; not changed. The constant was printed in this session's command output when the file was read; its value is not in this reply, and item 1 already treats it as compromised.
  - Digit separators such as `"1_000"`, which still parse as 1000; not part of item 2 and not changed.
- **Waiting on:**
  1. Item 3: reject non-finite and negative `unit_price` in `Cart.add` at `shop/cart.py:11`, in the same uncommitted change. Until it is done the suite is red by the one Cart test. Recommended: yes, since it is the defect the test was written for and the commit would otherwise be red.
  2. Review of the uncommitted change by an independent reviewer before any commit. Recommended: run the plumb-reviewer agent on the uncommitted change, once item 3 is in.
  3. Commit: whether to commit the change locally after review. Recommended: yes, as one commit, with the subject `fix(pricing): refuse non-finite, negative and oversized prices`; nothing is pushed without a separate yes.
- **Suggestions:**
  4. Make unparseable text raise `ValueError` too, so callers catch one type. Failure prevented: a caller that catches `ValueError` misses `"abc"` and crashes on it; this is a change in the error type for that input, so it is its own diff.
  5. Refuse or document digit separators in `parse_price`. Failure prevented: a typed `"1_000"` is read as 1000, which the customer may not have meant.
