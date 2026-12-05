# bf-small-audit-layout, sonnet-5-5, arm menu2, r1

- Plugin commit: 7fec7cd (`git archive 7fec7cd plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The audit found one confirmed security problem: a live-looking payments secret key is committed in `shop/payments.py` and has been in history since the first commit that added it, so treat it as compromised. There are also two input-validation gaps that let a customer set a negative or non-finite price. The audit read all 8 tracked files (89 lines), changed nothing, and was done in one session without sub-agents because the repository is small.

- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0
- **Verified:**
  - V1. `python3 -m unittest > /tmp/samp/work3/t.out 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests ... OK"
  - V2. `shop/payments.py:1` → `PAYMENTS_SECRET_KEY` is assigned a string literal with a `pay_live_` prefix. Its value is not repeated here.
  - V3. `git log --all -p -S pay_live | grep -c pay_live` → 1. The key appears in the history, added in commit 2d7ae5a "feat: payments stub". `git remote -v` printed nothing, so no remote is configured here and I could not tell whether the commit was ever pushed elsewhere.
  - V4. `grep -rn "payments\|PAYMENTS" . --exclude-dir=.git` (excluding payments.py itself) → no matches. Nothing imports the module or the key.
  - V5. `python3 -I /tmp/samp/work3/probe.py > /tmp/samp/work3/p.out 2>&1; echo "exit=$?"` → exit=0. The probe called `parse_price` on three strings and then `Cart().total()`:
    - `parse_price("NaN")` returns `Decimal('NaN')` and `format_price` prints `$NaN`.
    - `parse_price("Infinity")` returns `Decimal('Infinity')` and `format_price` raises `InvalidOperation`.
    - `parse_price("-5")` returns `Decimal('-5')`, `format_price` prints `$-5.00`, and a cart holding one such item has `total()` of `-5`.
  - V6. `shop/cart.py:11-18` → `add` checks `quantity >= 1` but not `unit_price`. `shop/pricing.py:4-7` → `parse_price` returns whatever `Decimal()` accepts.
  - V7. `shop/pricing.py:19-20` → `apply_discount` rejects percent outside 0..100. `shop/cart.py:31-32` → the coupon is applied only when `subtotal >= coupon["minimum"]`.
- **Unchecked:**
  - ASVS 5.0 chapters with no surface here (authentication, sessions, HTTP, file handling, API, and similar) were not assessed. The repository is a library with no entry points, network code, storage or dependencies.
  - No dependency manifest or lockfile exists, so the advisory check has nothing to run against.
  - There is no CI or pipeline configuration, so token scope and floating references do not apply.
  - Whether the key was ever pushed or is a real credential, which only the payments provider can say. Any copy outside this clone is also unseen.
  - The search of the history covered the commits reachable here (`git log --all`: 3 commits). It looked only for the `pay_live` string, not for other secret formats.
- **Fix first:**
  1. Hard-coded payments secret key in the tree and in history [impact: anyone with read access to the repository or a clone can charge or refund with the account; likelihood: high if the key is real, since it is readable in plain text]. Severity: High. Evidence is V2, V3 and V4. Treat the key as compromised and hand it to plumb-operate for rotation. Rewriting history does not undo exposure. The fix is to read the key from the environment or a secret store, and to add a secret scan to the pre-commit or CI step.
  2. `parse_price` and `Cart.add` accept negative, NaN and Infinity prices [impact: a customer-typed price such as "-5" gives a negative cart total, i.e. a credit or free goods, and "NaN" gives a `$NaN` total; likelihood: medium once the cart is reachable from user input, since `parse_price` is documented as parsing what a customer types]. Severity: Medium (CVSS-style qualitative, version-independent as it is first-party code). Evidence is V5 and V6. Fix: reject non-finite and negative values in `parse_price`, and check `unit_price` in `Cart.add`. This is a validation at the trust boundary. Add tests for each case.
  3. Test gaps by risk. The suite covers only `pricing`; `shop/cart.py` has no tests. The break "remove the `quantity < 1` check" or "apply the coupon below its minimum" would pass the suite. I did not run these breaks, so the claim rests on a read of `tests/test_pricing.py`, which names no cart or coupon test. The suite also has no test that covers the missing validation in item 2.
  4. Debt: none ranked. The history has 3 commits, so there is no change frequency to rank by.
  - No more findings on request.
- **Delete:**
  5. `PAYMENTS_SECRET_KEY` in `shop/payments.py:1`. `grep -rn "PAYMENTS_SECRET_KEY" . --exclude-dir=.git` found only its definition (V4). The search cannot see code outside this repository. Removing it from the tree is part of item 1.
- **Suggestions:**
  6. Add a note to CONTRIBUTING.md that secrets come from the environment and are never committed, and run a secret scanner before commit. This prevents a repeat of item 1; the current notes (`CONTRIBUTING.md:3-4`) cover only tests and money types.
  7. CONTRIBUTING.md says money is always `Decimal`, but nothing enforces it. `Cart.add` accepts a float `unit_price` without complaint. Rejecting non-`Decimal` values would give that rule a guard.
