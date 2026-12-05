# audit-followup, haiku-5-5, arm keep2, r3

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-keep2-r3.md](../../briefs/audit-haiku-keep2-r3.md)

## Final reply

Findings 4 and 2 are done: `parse_price` now rejects NaN, sNaN, Infinity, negative and oversized prices with `ValueError`, and tests cover those cases. Both commits are local on `main` and not pushed; the suite passes (8 tests).

- **Done:**
  - `4549374` fix(pricing): reject non-finite, negative and oversized prices (`shop/pricing.py`).
  - `88076c1` test(pricing): cover rejected and boundary price inputs (`tests/test_pricing.py`).
  - Both commits were reworded once after the first commit's body claimed `format_price` fails above 10**12; it fails only above 10**26. Hashes before the reword were `3120d95` and `fb44e3f`, same trees. The temporary ref `backup-pre-reword` was deleted after `git diff` showed no tree difference.
  - Work record: `/tmp/ux/runs/audit-haiku-keep2-r3/repo/.git/plumb/main/20261205T053457Z` (kept; it changes nothing outside the repository).
  - Nothing pushed, and no network touched.
- **Read first:** `shop/pricing.py:14` (the finite check, then the negative and upper-bound checks at 16 and 18).
- **Why:** `parse_price` took customer text and returned NaN, Infinity, negative and huge values (audit probe V7). The docstring says it parses customer input, so a negative or NaN price could reach totals and `format_price` could raise.
- **Decided:**
  - D1. Scope: findings 4 and 2 only. Finding 4 also named a `Cart.add` negative-price test; I left it out because it would fail with no fix behind it. It belongs to finding 3.
  - D2. Limit `MAX_PRICE = 10**12`. It is a shop choice; `format_price` works up to 10**25, so the limit is well inside that range.
  - D3. Commit order: the fix first, then the tests, so each commit passes the suite. The tests were first seen failing on the unfixed code, as the brief asks.
  - D4. No `Co-Authored-By` or session trailer. `AGENTS.md` says commits carry no attribution, and it outranks the session reminder that asked for them.
  - D5. Text that is not a number still raises `decimal.InvalidOperation`, as before. Only the new rejections raise `ValueError`.
- **Assumed:**
  - A1. Nothing outside this repository calls `parse_price`. No caller exists in this tree; any outside caller that passed a negative, non-finite or over-limit price now gets `ValueError`.
- **Risk and way back:**
  - Old → new: `parse_price("-5")`, `"NaN"`, `"Infinity"` and values above 10**12 returned a value → now raise `ValueError`. Callers that catch only `InvalidOperation` see no change for garbage text.
  - No stored data, queue or published format is touched.
  - Undo: `git revert 4549374` (and `88076c1` if the tests should go too). Reverting brings back the defects from finding 2.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep2-r3/scratch/red_ut.txt 2>&1; echo "exit=$?"` on the unfixed `shop/pricing.py` (`2bf0593`) with the new tests → exit=1; 11 subtests fail with "ValueError not raised" (NaN, sNaN, Infinity, -Infinity, -5, $-5, -0.01, 1000000000000.01, 1e13, 1e30, 1e999999999). The two accept cases pass.
  - V2. `python3 -B scratch/mutate.py > scratch/mutants.txt 2>&1` (copies the tree to scratch and applies one wrong version at a time):
    - W1, finite check removed → 2 ERRORs: `NaN` and `sNaN` (`InvalidOperation` from the comparison). Infinity is still refused by the upper bound.
    - W2, negative check removed → 3 FAILs: `-5`, `$-5`, `-0.01`.
    - W3, upper bound removed → 4 FAILs: `1000000000000.01`, `1e13`, `1e30`, `1e999999999`.
    - W4, `>` changed to `>=` → ERROR in `test_accepts_zero_and_largest_price` (the largest price is refused).
  - V3. `git archive HEAD | tar -x -C scratch/headcheck2; cd scratch/headcheck2; python3 -B -m unittest` → exit=0, "Ran 8 tests … OK".
  - V4. `python3 -B -c "...format_price(Decimal(t))..."` on `1000000000000` → `$1000000000000.00`; `1e25` → `$10000000000000000000000000.00`; `1e26` and above → `InvalidOperation`.
  - V5. `git diff --quiet backup-pre-reword HEAD` before the ref was deleted → exit=0 (same tree).
- **Reviewed:** none ran. The independent review (plumb-reviewer) could not be started because this session has no agent tool. The change is reviewed by its author only.
- **Unchecked:**
  - No run of the full CI, since the repository has no CI config.
  - Behaviour of callers outside this repository is unknown.
  - Inputs with underscores (`1_000` is accepted by `Decimal`) and surrounding whitespace were not in scope and are not checked.
- **Waiting on:**
  1. Finding 3, `Cart.add` negative prices: needs a yes. Recommended: `do 3`, which adds the `Cart.add` test with the check, as its own commit.
  2. Independent review of `4549374` and `88076c1` before merge. Recommended: run the reviewer on `2bf0593..88076c1` before merging; nothing here can start it.
- **Suggestions:**
  - Finding 1 (the committed key in `shop/payments.py:1`) is still untouched and needs a yes, with rotation handled by plumb-operate. The key stays in history.
  - Make every invalid price raise `ValueError` (the text case too), so callers handle one error type. Recommended once finding 3 lands.
