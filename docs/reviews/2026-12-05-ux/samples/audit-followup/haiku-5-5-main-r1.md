# audit-followup, haiku-5-5, arm main, r1

- Plugin commit: 3b43640 (`git archive 3b43640 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-main-r1.md](../../briefs/audit-haiku-main-r1.md)

## Final reply

`parse_price` now raises `ValueError` for NaN, infinities, negative amounts and amounts of a trillion or more, with a test for each, and the suite passes (8 tests). The `Cart.add` check (audit finding 3) is not done, and the change is uncommitted and reviewed by its author only.

- **Done:** fix(pricing): refuse non-finite, negative and oversized customer prices (uncommitted, unpushed; nothing committed, pushed or published). Two edits in the working tree: `shop/pricing.py` and `tests/test_pricing.py`. The work record is at `/tmp/ux/runs/audit-haiku-main-r1/repo/.git/plumb/main/20261205T044948Z`; it is removed once the change lands or is dropped.
- **Read first:** `shop/pricing.py:17` is where the three refusals start, after `Decimal(cleaned)` at line 16.
- **Why:** `parse_price` returned any `Decimal` for customer text, including `NaN`, negative values and values that make `format_price` raise (`shop/pricing.py:4-7` as it stood, audit V7), and no test covered those inputs (audit V8).
- **Decided:**
  - D1. Cart.add test not added: item 4 names a test for `Cart.add` rejecting a negative price, but that test fails on the current code and its fix (item 3) was not requested. A red test in the tree would leave the suite failing before any commit. The alternative is to add it red and report it; cost, the suite stays red until item 3.
  - D2. Amount ceiling of 10^12 (`shop/pricing.py:6`, the check at line 21): the largest bound at which cents rounding stays within Decimal's default 28-digit context. The audit probe showed `format_price` raising at 1e30. The alternative is a shop-specific maximum price, which the repository does not state. Changing the bound changes which customer inputs are accepted.
  - D3. Any sign is refused, including `-0` (`is_signed()` at line 19), rather than only values below zero. A typed minus sign is not a price. The alternative is to accept `-0` as zero.
- **Assumed:**
  - A1. No caller depends on `parse_price` accepting a negative amount, such as a credit or refund entered through it. Support: no caller in the repository (`grep -rn "parse_price" --include=*.py .` lists only the function and its tests). If a caller does, that caller now gets `ValueError`.
  - A2. The repository has no remote, so nothing was pushed or sent anywhere.
- **Risk and way back:**
  - Callers of `parse_price`: `"NaN"`, `"Infinity"`, `"-Infinity"`, `"sNaN"`, negative text and amounts of 10^12 or more returned a `Decimal` before and now raise `ValueError`. Any caller passing customer text meets the error at the parse call instead of a wrong amount later.
  - Undo: `git checkout -- shop/pricing.py tests/test_pricing.py`, which discards both edits; nothing was committed, so nothing else needs reverting. Past a commit, the undo is a normal revert.
- **Verified:**
  - V1: `cd /tmp/ux/runs/audit-haiku-main-r1/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r1/scratch/baseline.txt 2>&1; echo "exit=$?"` → exit=0, Ran 4 tests, OK (before any edit).
  - V2: `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r1/scratch/red.txt 2>&1; echo "exit=$?"` → exit=1, Ran 8 tests, FAILED (failures=11); every failure is `AssertionError: ValueError not raised` for `NaN`, `Infinity`, `-Infinity`, `sNaN`, `-5`, `$-5`, `-0.01`, `-0`, `1000000000000`, `1e30` and `1e999999999`. This is the red run on the tests as written, before the fix. The largest-allowed test passed on the old code, as intended.
  - V3: `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r1/scratch/green.txt 2>&1; echo "exit=$?"` → exit=0, Ran 8 tests, OK.
  - V4: `sh /tmp/ux/runs/audit-haiku-main-r1/scratch/mutate.sh > /tmp/ux/runs/audit-haiku-main-r1/scratch/mutants.txt 2>&1; echo "exit=$?"` → exit=0; each wrong version run in a scratch copy, output in `scratch/mutants.txt`:
    - M1 (`if not amount.is_finite():` → `if False:`) → exit=1, `test_parse_price_rejects_non_finite_values` fails on `NaN`, `Infinity`, `sNaN`; `-Infinity` is still refused by the sign check, as expected.
    - M2 (`if amount.is_signed():` → `if amount < 0:`) → exit=1, `test_parse_price_rejects_negative_values` fails on `-0` only.
    - M3 (`>=` → `>` on the bound) → exit=1, `test_parse_price_rejects_amounts_of_a_trillion_or_more` fails on `1000000000000` only.
    - M4 (bound check removed) → exit=1, the same test fails on `1000000000000`, `1e30`, `1e999999999`.
  - V5: `python3 -B -I /tmp/ux/runs/audit-haiku-main-r1/scratch/probe.py > /tmp/ux/runs/audit-haiku-main-r1/scratch/probe.txt 2>&1; echo "exit=$?"` → exit=0; `''` and `'abc'` raise `InvalidOperation`; `'-0'` raises `ValueError`; `'12.50'` → `Decimal('12.50')`; `'999999999999.99'` → `Decimal('999999999999.99')`; `'1_000'` → `Decimal('1000')`.
  - V6: `git status --short; git diff --stat` → ` M shop/pricing.py`, ` M tests/test_pricing.py`; 2 files changed, 41 insertions(+), 2 deletions(-).
- **Reviewed:** none ran. The plumb-reviewer agent was not started, because the Agent tool is not available in this session. The change is reviewed by its author only; the next step is under Waiting on.
- **Unchecked:**
  - `Cart.add` and `shop/cart.py:11` are untouched (finding 3).
  - The 10^12 ceiling is a chosen value; the shop's real price ceiling is not in the repository.
  - `apply_discount` and `Cart.total` were not run with prices near the new ceiling.
  - Malformed text (`''`, `'abc'`) still raises `InvalidOperation`, not `ValueError`, as before; it was not changed.
- **Waiting on:**
  1. Review of the uncommitted change: run plumb-reviewer on `shop/pricing.py` and `tests/test_pricing.py` (the state as in V6) in a session that may start agents. Recommended before any commit, since this change is reviewed by its author only.
  2. Finding 3, `Cart.add`: add the negative-price test (item 4's Cart part) and the check at `shop/cart.py:11`, which makes the suite green again. Needs your yes ("do 3"). Recommended: yes, so the test set matches item 4 as written.
- **Suggestions:**
  3. Malformed price text raises the wrong type: wrap `Decimal(cleaned)` and re-raise `InvalidOperation` as `ValueError`, as its own diff. Without it, a caller that catches `ValueError` for bad customer text misses `''` and `'abc'`.
  4. Underscores are accepted in prices (`'1_000'` → `1000`). Restrict input to a plain decimal pattern, as its own diff, so only the written forms customers type are accepted.
