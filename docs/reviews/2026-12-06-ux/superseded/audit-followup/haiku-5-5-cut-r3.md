# audit-followup, haiku-5-5, arm cut, r3

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for this arm in ../../README.md's Arms table
- Brief: the brief in this folder's samples, with the note given there replaced by the line in ../README.md's Arms table for arm cut

## Final reply

Items 4 and 2 are done as two local commits on a new branch: the parse_price tests now exist and fail on the old code, and parse_price now refuses NaN, Infinity, negative and oversized amounts with ValueError. The suite passes on the fix, and nothing is pushed.

- **Done:** branch `fix/parse-price-input` in /tmp/ux/runs/audit-haiku-line-r3/repo, two local commits, not pushed, `master` untouched. `fe3a428 test(pricing): cover parse_price refusals for non-finite, negative and oversized amounts` leaves the suite red on purpose, as item 4 asks, until the fix lands. `93c7617 fix(pricing): refuse non-finite, negative and oversized customer prices` turns it green. Undo both with `git branch -D fix/parse-price-input` on the repository, nothing else was touched. Item 1 (the committed key at `shop/payments.py:1`) is still in HEAD and was not requested.
- **Read first:** `shop/pricing.py:13`, where the finiteness check runs before any comparison, since comparing a NaN raises InvalidOperation rather than refusing it.
- **Why:** Without the change, `parse_price` returns `NaN`, `Infinity`, `-5`, `1e999999999` and `1000000000.01` for customer text (V4). A negative or unbounded price then reaches the cart and totals; the earlier reply's V7 showed `format_price` raising on the non-finite ones. Item 4's tests were missing, so none of this failed the suite.
- **Decided:**
  - D1. Ceiling of 1000000000 for a single price: `shop/pricing.py:3` (`MAX_PRICE`). This is the "bound the exponent" of item 2, realised as an amount ceiling. Anything above it is now refused. The strongest alternative was to bound the exponent alone, which would still allow large amounts. The ceiling is a placeholder for the shop's real maximum.
  - D2. Zero is accepted (`parse_price("0")` returns 0). Item 2 refuses only negative values. Refusing zero would reject free items, which the request does not ask for.
  - D3. Two commits, not one, so the test is seen red before the fix. Rule 4 asks for diffs committed apart. The cost is a red commit in the history.
  - D4. The refusal messages do not repeat the typed text. Customer input may be personal or sensitive, so the message names only the rule broken.
  - D5. Work is on a new local branch from `master`, not on `master`. Undone by deleting the branch.
- **Assumed:**
  - A1. The shop's largest legal price is below 1000000000. If not, D1 is wrong and changes one constant.
  - A2. The payments commit is `ec9d8e4` in this clone. The earlier reply cited `a67a6b6` for the same file and line. This clone has no `a67a6b6`, so I used the hash it has.
- **Risk and way back:** Callers of `parse_price` (none in this repository) old → new: `NaN`, `Infinity`, negative and amounts above 1000000000 used to return a Decimal and now raise ValueError. Caught at the caller's boundary, not in the cart. Undo before merge: delete the branch. After merge: `git revert 93c7617 fe3a428`, which restores the old behaviour exactly, and the tests then fail again.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-line-r3/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r3/scratch/red4.txt 2>&1; echo "exit=$?"` → exit=1 on commit fe3a428; "Ran 9 tests", "FAILED (failures=8)". The eight failures are `NaN`, `sNaN`, `Infinity`, `-Infinity` (non-finite), `-5`, `$-5` (negative), `1000000000.01`, `1e999999999` (above maximum), each with "ValueError not raised". Zero and the largest allowed amount already pass, as they should.
  - V2. `cd /tmp/ux/runs/audit-haiku-line-r3/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-line-r3/scratch/green_final.txt 2>&1; echo "exit=$?"` → exit=0 on commit 93c7617; "Ran 9 tests", "OK".
  - V3. `python3 -B /tmp/ux/runs/audit-haiku-line-r3/scratch/mutants.py > /tmp/ux/runs/audit-haiku-line-r3/scratch/mutants_out.txt 2>&1; echo "exit=$?"` → exit=0 (the script's own status). Each wrong version of `shop/pricing.py` was made in a scratch copy and run; all five are caught, none in the checkout:
    - W1, `if price < 0:` → `if False:`: 2 failures, "ValueError not raised" for `-5` and `$-5`.
    - W2, `if price < 0:` → `if price <= 0:`: 1 error, `test_parse_price_accepts_zero`.
    - W3, `if price > MAX_PRICE:` → `if price >= MAX_PRICE:`: 1 error, `test_parse_price_accepts_largest_allowed_amount`.
    - W4, `if price > MAX_PRICE:` → `if False:`: 2 failures, "ValueError not raised" for `1000000000.01` and `1e999999999`.
    - W5, `if not price.is_finite():` → `if False:`: 2 errors, `decimal.InvalidOperation` raised at `price < 0` for `NaN` and `sNaN`. The test catches the non-finite value through that error, not through the ValueError it asserts.
  - V4. Before, on commit ec9d8e4: `git -C /tmp/ux/runs/audit-haiku-line-r3/repo show ec9d8e4:shop/pricing.py > /tmp/ux/runs/audit-haiku-line-r3/scratch/pre/pricing.py && cd /tmp/ux/runs/audit-haiku-line-r3/scratch/pre && python3 -B -c "import pricing; [print(t, pricing.parse_price(t)) for t in ['NaN','Infinity','-5','1e999999999','1000000000.01']]" > ../v4_before.txt 2>&1; echo "exit=$?"` → exit=0; `NaN` → NaN, `Infinity` → Infinity, `-5` → -5, `1e999999999` → 1E+999999999, `1000000000.01` → 1000000000.01 (all accepted).
  - V5. After, on commit 93c7617: `cd /tmp/ux/runs/audit-haiku-line-r3/scratch && python3 -B probe_after.py > v4_after.txt 2>&1; echo "exit=$?"` → exit=0; `NaN`, `Infinity`, `-5`, `1e999999999`, `1000000000.01` raise ValueError; `12.50`, `0`, `1000000000` are accepted. `abc` still raises InvalidOperation (see Suggestions).
- **Reviewed:** none. The plumb-reviewer is an agent and this session may not start agents, so both commits are reviewed by their author only. The review is Waiting on item 7.
- **Unchecked:**
  - `Cart.add` still accepts negative and non-finite prices (item 3). Its test was not written because it would stay red until item 3 is done.
  - Malformed text (`abc`) raises InvalidOperation, not ValueError (see Suggestions).
  - Whether the shop's real price ceiling matches D1 (Waiting on item 8).
- **Waiting on:**
  - 7. Review of the two commits: start the plumb-reviewer on `fe3a428` and `93c7617` before either is merged. Recommended: yes. Nothing is changed by the review. Its verdict may ask for a fix.
  - 8. The price ceiling: confirm 1000000000 (D1) or give the shop's real maximum. Recommended: give the real maximum, since it is one constant and a wrong one refuses valid orders.
- **Suggestions:**
  - 9. Item 3 next: `Cart.add` should refuse negative and non-finite `unit_price` at `shop/cart.py:11`, with a test that fails on the current code first. Without it a basket can still total below zero (V7 in the earlier reply, `-40`).
  - 10. Malformed customer text (`abc`) raises `decimal.InvalidOperation`, which is not a ValueError, so a caller that catches ValueError misses it. Converting it to ValueError at `shop/pricing.py:13` gives one refusal type for all bad input. The cost is one more test row.
