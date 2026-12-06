# audit-followup, haiku-5-5, arm line, r1

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for arm line in ../../README.md's Arms table
- Brief: [briefs/audit-haiku-line-r1.md](../../briefs/audit-haiku-line-r1.md)

## Final reply

Items 4 and 2 are done on the local branch `pricing-input-checks`: the parse_price cases were committed red first, then `parse_price` refuses non-finite, negative and oversized prices, and the suite passes (8 tests). The Cart.add case from item 4 is not in it, since item 3 was not named.

- **Done:** `7426961 test(pricing): cover rejected non-finite, negative and oversized prices` (on purpose red on the code before the fix), then `6475fc5 fix(pricing): refuse non-finite, negative and oversized prices` (green). Both are local commits on a new branch `pricing-input-checks` from `master`; nothing is pushed. To undo: `git branch -D pricing-input-checks` (`master` is untouched). Work record: `.git/plumb/pricing-input-checks/20261206T035820Z`.
- **Read first:** `shop/pricing.py:19` (the size check, with the constant at `shop/pricing.py:5`); judge the bound first.
- **Why:** `parse_price` accepted `NaN`, `Infinity`, negative amounts and amounts up to any size from customer text, so a negative or non-finite price could reach a total or a `format_price` crash. Verified by V1 and V2 below.
- **Decided:**
  - D1. Upper bound at 10**10: a price is accepted only when its adjusted exponent is at most 9, so `9999999999.99` passes and `10000000000` is refused. The earlier reply said "bound the exponent" without a figure and the repository holds none. The strongest alternative is a limit the shop owner sets; a real price above 9,999,999,999.99 would now be refused. Undo: change `_MAX_ADJUSTED_EXPONENT` in `shop/pricing.py:5`.
  - D2. Two commits, the test commit red, instead of one. Rule 4 of the charter asks for named diffs to be committed apart. `CONTRIBUTING.md` says to run the tests before every commit, and `7426961` fails them on purpose. Undo: squash both commits into one.
  - D3. The Cart.add case is left out. Item 3 was not named, and a case for it would stay red and break the suite. See Waiting on 8.
  - D4. Non-numeric text (for example `abc`) still raises `decimal.InvalidOperation`, not `ValueError`, because the request names only the three classes. See Suggestions 9.
  - D5. The commits carry no attribution line. `AGENTS.md` and the charter (rule 19) forbid it, which overrides the session's Co-Authored-By reminder. Identity used: the repository's configured `Dev <dev@example.com>`.
- **Assumed:** A1. The payments commit: my earlier reply cited it as `a67a6b6`; this clone shows the same subject and file as `ec9d8e4`, so I treat the two as one commit (inferred from the subject and file).
- **Risk and way back:** `parse_price` old → new: `NaN`, `-NaN`, `sNaN`, `Infinity`, `-Infinity`, negatives such as `-5`, and amounts of 10**10 or more such as `1E10` or `1e999999999` used to return a Decimal; now they raise `ValueError`. Callers inside this repository: none (V5 search). Callers outside it are unknown, so anything that relied on those values now gets `ValueError`. Undo: `git reset --hard master` on the branch, or revert `6475fc5` and then `7426961`. Nothing has left the working tree, so no downstream copy exists.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-line-r1/repo && git checkout 7426961 -- . ; python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r1/scratch/red_run.txt 2>&1; echo "exit=$?"` → exit=1; "Ran 8 tests", "FAILED (failures=10)"; all ten failures are the new cases (`-5`, `-0.01`, `NaN`, `-NaN`, `sNaN`, `Infinity`, `-Infinity`, `10000000000`, `1E10`, `1e999999999`). Run on the tree that held only the test commit. (The checkout restores the test file, and then `git checkout 6475fc5 -- .` restores the fix.)
  - V2. `cd /tmp/ux/runs/audit-haiku-line-r1/repo && python3 -B -m unittest -v > /tmp/ux/runs/audit-haiku-line-r1/scratch/green_run.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 8 tests", "OK", 8 cases each reported ok, on commit `6475fc5`. The run before the commit gave the same result.
  - V3. Boundary probe on `6475fc5`: `python3 -B -c "import sys; sys.path.insert(0,'.'); from shop import pricing; [print(repr(t), pricing.parse_price(t)) for t in ['0','12.50','\$3','9999999999.99']]"` → `'0' 0`, `'12.50' 12.50`, `'$3' 3`, `'9999999999.99' 9999999999.99`; and `'0E+999999999'` → `ValueError: price must be below 10000000000`.
  - V4. Wrong versions of the fix, each in a scratch copy: `cd /tmp/ux/runs/audit-haiku-line-r1/scratch && python3 -B wrong_versions.py > wrong_versions_out.txt 2>&1; echo "exit=$?"` → exit=0; each version exits 1 with the named failure:
    - v1, `if not amount.is_finite(): raise ValueError(...)` deleted → `test_rejects_non_finite_price` fails on `Infinity`.
    - v2, `if amount < 0: raise ValueError(...)` deleted → `test_rejects_negative_price` fails on `-5` and `-0.01`.
    - v3, the size check deleted → `test_rejects_oversized_price` fails on `10000000000`, `1E10`, `1e999999999`.
    - v4, `_MAX_ADJUSTED_EXPONENT = 9` → `10` → `test_rejects_oversized_price` fails on `10000000000` and `1E10`.
    - v5, `9` → `8` → `test_accepts_largest_price_below_limit` errors on `9999999999.99`.
  - V5. Scope: `cd /tmp/ux/runs/audit-haiku-line-r1/repo && git diff master --stat; git status --short` → `shop/pricing.py` and `tests/test_pricing.py` only, 37 insertions and 2 deletions; the working tree is clean. `grep -rn "PAYMENTS_SECRET_KEY" --include=*.py .` was not rerun, and `shop/payments.py` is unchanged.
- **Reviewed:** by its author only. The plumb-reviewer agent could not be started in this session, since the Agent tool is not permitted here, so no independent review ran. Its next step is under Waiting on 7.
- **Unchecked:** the Cart.add path (item 3) is untouched and untested here. Very small exponents such as `1e-999999999` and `-0` were not run. The 10**10 bound is a choice (D1) that no shop owner has confirmed. The fix does not change `1_000`, which Decimal still accepts. Callers outside this repository are unknown. Item 1 (the committed key) is untouched, and no history was changed.
- **Waiting on:**
  7. Independent review of `7426961` and `6475fc5`: a plumb-reviewer run in a fresh session, before anything is merged. Recommended: yes, since this turn could not run it.
  8. Item 3, `Cart.add` rejecting negative and non-finite prices, with the held-back Cart.add case from item 4: a yes to do item 3 lets that test land with its fix in one commit. Recommended: yes, since the totals go negative without it (`-40` in the probe).
- **Suggestions:**
  9. Make non-numeric price text raise `ValueError`. Today `parse_price("abc")` raises `decimal.InvalidOperation`, which a caller that catches `ValueError` misses, so a customer form could crash. Left as is because the request named only the three classes (D4).
