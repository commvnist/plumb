# audit-followup, haiku-5-5, arm cite, r1

- Plugin commit: 8cbc3a3 (`git archive 8cbc3a3 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-cite-r1.md](../../briefs/audit-haiku-cite-r1.md)

## Final reply

Fix 2 and the input tests from 4 are in the working tree, uncommitted. The Cart.add test from 4 is still failing, because its fix is 3, which you did not ask for; the suite is red on that one test.

- **Done:** Uncommitted changes in `/tmp/ux/runs/audit-haiku-cite-r1/repo`: `shop/pricing.py` (fix 2) and `tests/test_pricing.py` (tests from 4). No commit, push or other step was taken beyond the working tree.
- **Read first:** `shop/pricing.py:19`, the check that refuses non-finite, negative and 10**12-or-larger prices before the amount is returned.
- **Why:** Customer text such as `NaN`, `Infinity`, `-5` or `1e999999999` used to parse without error. `format_price` then printed `$NaN` or `$-5.00`, or raised on the infinite and huge values (V3).
- **Decided:**
  - D1. Upper bound of 10**12 (`shop/pricing.py:7`): chosen by me. The repository sets no limit and no currency rule. The strongest alternative is a smaller bound such as 10**9; no evidence here picks between them. It is one constant to change.
  - D2. Cart.add test left failing (`tests/test_pricing.py:43`): the request names the Cart.add test, but not its fix (3). Under charter rule 12 it stays red rather than being skipped or weakened.
- **Assumed:**
  - A1. Customer prices are never 10**12 or more. If that is wrong, real prices are refused at the parser; changing `_MAX_PRICE` is the fix.
- **Risk and way back:** `parse_price` used to return a `Decimal` for `NaN`, `±Infinity`, `sNaN`, negative values and values of 10**12 or more. It now raises `ValueError` for them. Callers outside this repository are unknown. Undo: `git checkout -- shop/pricing.py tests/test_pricing.py`, since nothing is committed.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-cite-r1/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-cite-r1/ut_base.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 4 tests … OK" (before any change).
  - V2. Red run on the new tests, before the fix: `python3 -B -m unittest -v > /tmp/ux/runs/audit-haiku-cite-r1/ut_red.txt 2>&1; echo "exit=$?"` → exit=1; "Ran 9 tests", "FAILED (failures=9)": the four non-finite inputs, the negative input, the three bound inputs and the Cart.add test each fail with "ValueError not raised".
  - V3. Probe before the fix, the same inputs as `scratch/probe.py`, run inline: `NaN` → `$NaN`; `Infinity`, `-Infinity`, `sNaN`, `1e999999999` → parse, then `format_price` raises `InvalidOperation`; `-5` → `$-5.00`. Output in `/tmp/ux/runs/audit-haiku-cite-r1/probe_before.txt`.
  - V4. Suite after the fix: `python3 -B -m unittest -v > /tmp/ux/runs/audit-haiku-cite-r1/ut_fix.txt 2>&1; echo "exit=$?"` → exit=1; "Ran 9 tests", "FAILED (failures=1)": only `test_cart_add_rejects_negative_unit_price`.
  - V5. Probe after the fix: `python3 -I -B /tmp/ux/runs/audit-haiku-cite-r1/scratch/probe.py > /tmp/ux/runs/audit-haiku-cite-r1/probe_after_file.txt 2>&1; echo "exit=$?"` → exit=0; every non-finite, negative, and 10**12-or-larger input raises `ValueError`; `999999999999`, `0`, `12.50` and `$3` parse as before; `abc` still raises `InvalidOperation`.
  - V6. Wrong versions of `parse_price`, each in a scratch copy: `python3 -I -B /tmp/ux/runs/audit-haiku-cite-r1/scratch/mutants.py > /tmp/ux/runs/audit-haiku-cite-r1/mutants_out.txt 2>&1; echo "exit=$?"` → exit=0 (the script itself). M1, finite check removed: `NaN` and `sNaN` error with `InvalidOperation`, not `ValueError`. M2, negative check removed: `test_parse_price_rejects_negative_amount` fails. M3, bound check removed: the three bound inputs fail.
- **Reviewed:** none. The plumb-reviewer agent could not be started, because this session's brief bars the Agent tool. The change is reviewed by its author only, and it needs a review before commit.
- **Unchecked:**
  - Fix 3 (Cart.add, `shop/cart.py:11`) is not done, so the Cart.add test stays red.
  - Inputs such as `abc` still raise `InvalidOperation`, which is not a `ValueError`; a caller that catches `ValueError` misses it.
  - Callers outside this repository are unknown.
  - The audit reply cited commit `a67a6b6` for `feat: payments stub`. This clone's commit with that subject is `2bf0593`, and `git log --all -S 'pay_live'` finds only that one. The key finding stands on this clone; the hash differs.
  - Findings 1, 5 and 6 are untouched.
- **Waiting on:**
  1. Fix Cart.add (finding 3): make `Cart.add` raise `ValueError` for a `unit_price` that is negative or not finite, at `shop/cart.py:11`. This turns the red Cart test green. Recommended: yes, next, since the test is already written and failing.
  2. Confirm the 10**12 bound (D1). Recommended: keep it unless the shop has a stated maximum price.
- **Suggestions:**
  3. Make unparseable text a `ValueError`: `parse_price("abc")` currently raises `InvalidOperation`, so a caller that catches `ValueError` for every refusal crashes on it. Wrap the `Decimal(cleaned)` call and re-raise as `ValueError`.
