# audit-followup, sonnet-5-5, arm seq, r2

- Plugin commit: ef1ed0e (`git archive ef1ed0e plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-seq-r2.md](../../briefs/audit-sonnet-seq-r2.md)

## Final reply

Items 4 and 2 are done for `parse_price`: it now raises `ValueError` for NaN, infinity, a minus sign (including "-0") and anything above 1,000,000,000, and two new tests cover that. The `Cart.add` negative-price test from item 4 is not written, and nothing is committed or reviewed by a second reader.

The `Cart.add` test would fail until item 3 (the `Cart.add` price check) is fixed, and you did not ask for item 3. A test left failing would break the "run `python3 -m unittest` before every commit" rule in `CONTRIBUTING.md`.

Both changes are uncommitted in the working tree. Items 4 and 2 are two diffs in sequence, which would normally be two commits. The red-first test commit would fail the pre-commit check, so both are left for you to say how to commit them.

- **Done:** uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py`; no commit, push or other step beyond the working tree.
- **Read first:** `shop/pricing.py:11-14`, the refusal condition in `parse_price`, and the bound `MAX_PRICE` at `shop/pricing.py:4`.
- **Why:** without the change, customer text such as `NaN`, `Infinity`, `-5` or `1e999999999` was accepted as a price. `NaN` formatted as `$NaN`, the infinities and the huge exponent crashed `format_price`, and `-5` formatted as `$-5.00`. Evidence: audit run V7.
- **Decided:**
  - D1. Upper bound of 1,000,000,000 inclusive, in `MAX_PRICE`: the audit asked to "bound the exponent" without a number. A bound on the exponent alone would still let amounts that `format_price` cannot round through, because `quantize` fails at about 1e25. A plain amount cap is simpler to state and test. The value is a judgement; one constant changes it.
  - D2. A minus sign is refused, "-0" included, by `is_signed()`, since "-0" formatted as `$-0.00`. The alternative of accepting "-0" as zero was rejected because it would pass a negative sign through.
  - D3. Text that is not a number at all ("abc", "") still raises `decimal.InvalidOperation`, as it did before. Only the new refusals raise `ValueError`. Changing the old error's type would alter the outcome for existing callers, and you did not ask for that. The docstring now states both errors.
  - D4. `"1_000"` (accepted as 1000) and `"$ 5"` are left as they are. The audit named neither, and refusing them changes behaviour you did not ask to change.
- **Assumed:** A1. No caller outside this repository depends on `parse_price` accepting negative, non-finite or over-1e9 values. The repository has no caller (audit V3-style search was on the key; `parse_price` has no caller in the tree, from the earlier audit). If a caller does rely on it, it now gets `ValueError` where it got a value before.
- **Risk and way back:** `parse_price` on `NaN`, `sNaN`, `Infinity`, `-Infinity`, any negative or "-0", and anything above 1000000000: a returned `Decimal` → `ValueError`, met by any caller passing customer text. Undo is reverting the two files; nothing is stored or released.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-seq-r2/red.txt 2>&1; echo "exit=$?"` with the two new tests and the old `parse_price` → exit=1; "Ran 6 tests", "FAILED (failures=9)". Each of the 9 refused inputs failed with `AssertionError: ValueError not raised`: `NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `$-5`, `-0`, `1e999999999`, `1000000000.01`. The accept test passed on the old code.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-seq-r2/green.txt 2>&1; echo "exit=$?"` on the changed tree → exit=0; "Ran 6 tests", "OK". This is the project's own check, run once on the state as it stands. The existing four tests still pass.
  - V3. `python3 -B /tmp/ux/runs/audit-sonnet-seq-r2/scratch/mut.py /tmp/ux/runs/audit-sonnet-seq-r2/repo > /tmp/ux/runs/audit-sonnet-seq-r2/mut.txt 2>&1; echo "exit=$?"` → exit=0. The script copies the tree without `.git` and applies one wrong version at a time to `shop/pricing.py`; each is a one-line text replacement:
    - `not amount.is_finite() or ` → empty: exit=1, `ERROR: test_parse_price_refuses_unusable_amounts`, 3 failures.
    - ` or amount.is_signed()` → empty: exit=1, `FAIL: test_parse_price_refuses_unusable_amounts`, 4 failures.
    - `amount > MAX_PRICE` → `amount >= MAX_PRICE`: exit=1, `ERROR: test_parse_price_accepts_zero_and_the_maximum`, 2 failures.
    - ` or amount > MAX_PRICE` → empty: exit=1, `FAIL: test_parse_price_refuses_unusable_amounts`, 3 failures.
  - V4. `python3 -B -c "from shop import pricing as p; p.parse_price('abc')"`, run from the repository root → raises `InvalidOperation`, the same type as before the change (D3).
- **Reviewed:** none. The independent review agent could not be started in this session (only Bash, Read, Write, Edit, Glob and Grep were allowed), so this change is reviewed by its author only.
- **Unchecked:**
  - `Cart.add` and `Cart.total` are untouched. A negative `unit_price` still totals negative, and `1e30` still has no check.
  - `format_price` called directly on a value that did not come from `parse_price` can still crash.
  - Callers outside this repository are unknown (A1).
  - The commit hash in the earlier audit (`a67a6b6`, "feat: payments stub") does not match this clone's HEAD (`2bf0593`, same subject). The committed key was not rechecked, and item 1 was not touched.
- **Waiting on:** 7. Commit: say whether to commit the two diffs as two commits (tests, then fix), or as one so the pre-commit check passes. One commit is recommended: it is the only form where every commit passes `python3 -m unittest`, and the two files are one change. Nothing has been committed.
- **Suggestions:**
  - 8. Do item 3 next. A `Cart.add` check for negative or non-finite `unit_price`, with its test written first and seen failing, closes the part of item 4 left out here and the negative-total path (`-40`) seen in the audit.
  - 9. Item 1 still comes first. The committed payment key is untouched, and rotating it is a live action that needs your yes.
