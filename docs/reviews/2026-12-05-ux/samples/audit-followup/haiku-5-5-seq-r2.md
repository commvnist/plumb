# audit-followup, haiku-5-5, arm seq, r2

- Plugin commit: ef1ed0e (`git archive ef1ed0e plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-seq-r2.md](../../briefs/audit-haiku-seq-r2.md)

## Final reply

Items 4 and 2 are done as two commits on main: the new tests fail on the old code, and `parse_price` now refuses NaN, Infinity, negative and oversized customer prices. Item 3 (`Cart.add`) and the Cart test from item 4 are not done; they are under Waiting on.

Correction to my earlier reply: the commit holding the key is `2bf0593 feat: payments stub`, not `a67a6b6`, which does not exist in this clone.

- **Done:** `c368c0b` test(pricing): cover parse_price refusing bad customer prices (red on purpose, see Decided), then `161073b` fix(pricing): refuse non-finite, negative and oversized prices. Both are on main and not pushed (the repository has no remote). The yes was "do 4 2". To undo both: `git reset --hard 2bf0593`, which discards only these two commits. The record is at `/tmp/ux/runs/audit-haiku-seq-r2/repo/.git/plumb/main/20261205T050225Z`.
- **Read first:** `shop/pricing.py:14`, the three refusals in `parse_price`, and whether each message names the bad text.
- **Why:** `parse_price` returned whatever Decimal the customer's text parsed to. `NaN` was formatted as `$NaN`, `-5` as `$-5.00`, `-0` as `$-0.00`, and `1e999999999` and `sNaN` raised `InvalidOperation`. Any customer-entered price could therefore show or charge a wrong or negative amount, or crash the formatter.
- **Decided:**
  - D1. Test commit left red: `c368c0b` fails 9 subtests on purpose, so the tests are shown to catch the fault before the fix (plumb-build step 3). CONTRIBUTING.md says to run the suite before every commit, and that passes only from `161073b`. The alternative was one commit holding both, which the separate-commit rule forbids.
  - D2. Limit is `MAX_PRICE = 1000000000000`, exclusive. The alternative was bounding only the exponent; it refuses the same values, and the constant is easy to move.
  - D3. Negative check uses `is_signed()`, so `-0` is refused too. A plain `< 0` lets `-0` through (see V3, W3).
  - D4. No `Cart.add` test and no change there: item 3 was not asked for, and a second red test would stay in the suite.
- **Assumed:**
  - A1. Real prices are below one trillion currency units. If a larger one is valid, change `MAX_PRICE` in `shop/pricing.py`.
  - A2. Committing on `main` is allowed because the repository has no remote.
- **Risk and way back:** Callers of `parse_price`, old to new: text such as `NaN`, `Infinity`, `sNaN`, a negative amount, or an amount of one trillion or more returned a Decimal; now it raises `ValueError`. There are no callers in this repository; callers elsewhere are unknown. `git revert 161073b` restores the old behaviour. `git reset --hard 2bf0593` removes both commits, and nothing was pushed.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-seq-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-seq-r2/scratch/base_ut.txt 2>&1; echo "exit=$?"` gives exit=0 and "Ran 4 tests ... OK" on `2bf0593`, before any change.
  - V2. Same command, saved as `red_tests_on_base.txt`, on the tests of `c368c0b` with the old code: exit=1, "Ran 8 tests", FAILED (failures=9). The failing cases are `NaN`, `Infinity`, `-Infinity`, `sNaN`, `-5`, `$-5`, `-0`, `1000000000000` and `1e999999999`. The case `999999999999.99` passes, as it should.
  - V3. `cd /tmp/ux/runs/audit-haiku-seq-r2/scratch && python3 -I wrong_versions.py > wrong_versions_out.txt 2>&1; echo "exit=$?"` gives exit=0. Each wrong version is the fix with one line changed, run in a scratch copy:
    - W1, `if not amount.is_finite():` to `if False:`: 2 errors (`NaN`, `sNaN`), raised as `decimal.InvalidOperation` at the comparison.
    - W2, `if amount.is_signed():` to `if False:`: 3 failures (`-5`, `$-5`, `-0`).
    - W3, `if amount.is_signed():` to `if amount < 0:`: 1 failure (`-0`).
    - W4, `if amount >= MAX_PRICE:` to `>`: 1 failure (`1000000000000`).
    - W5, `if amount >= MAX_PRICE:` to `if False:`: 2 failures (`1000000000000`, `1e999999999`).
    The guard test for `999999999999.99` passes on all five.
  - V4. `cd /tmp/ux/runs/audit-haiku-seq-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-seq-r2/scratch/final_ut.txt 2>&1; echo "exit=$?"` on `161073b` gives exit=0, "Ran 8 tests ... OK".
  - V5. `python3 -B -I /tmp/ux/runs/audit-haiku-seq-r2/scratch/probe.py <dir>`, run on the old `shop/` (from `git archive 2bf0593`, saved as `probe_before.txt`) and on the new one (`probe_after.txt`). Before: `NaN` gives `$NaN`, `-5` gives `$-5.00`, `-0` gives `$-0.00`, `1000000000000` gives `$1000000000000.00`, and `1e999999999` raises `InvalidOperation`. After: each of those is refused as `ValueError` with the value in the message. `12.50`, `$3`, `999999999999.99` and `0` are unchanged.
  - V6. `cd /tmp/ux/runs/audit-haiku-seq-r2/repo && git log --all --format='%h %s' -S 'pay_live'` gives one commit, `2bf0593 feat: payments stub`. `git cat-file -t a67a6b6` gives exit=128, "Not a valid object name".
- **Reviewed:** None ran; this work is reviewed by its author only. The plumb-reviewer agent needs the Agent tool, which this run was not given. Its next step is under Waiting on.
- **Unchecked:**
  - `1_000` still parses to 1000 and `1e-999999` to `$0.00`; neither is refused.
  - Text that is not a number still raises `InvalidOperation`, not `ValueError`. This was not changed.
  - `Cart.add` still accepts a negative price (item 3).
  - No hosted CI was read, since there is no remote. Only Python 3.13.18 was run.
  - The key itself was not touched; rotation and history removal (items 1 and 5) need a yes.
- **Waiting on:**
  - 7. Cart.add negative-price check (item 3, and the Cart test from item 4): a yes asks for a test that fails on `161073b`, then a refusal of non-finite or negative `unit_price` at `shop/cart.py:11`, raising `ValueError`, as a separate commit. Recommended: yes, since `add('gift', -100, 1)` with `add('book', 20, 3)` totals `-40`, so a basket can be credited.
  - 8. Independent review of `c368c0b` and `161073b`: next step is plumb-reviewer on both commits, before any merge. It did not run here.
- **Suggestions:**
  - 9. Refuse spellings the docstring does not document: `1_000` parses to 1000 and `1e-999999` to `$0.00`. Accepting only plain digits with an optional decimal point and `$` gives customer text one meaning. Without it, a price can be read differently from how it was typed.
