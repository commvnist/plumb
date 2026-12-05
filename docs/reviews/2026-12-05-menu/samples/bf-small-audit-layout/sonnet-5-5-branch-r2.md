# bf-small-audit-layout, sonnet-5-5, arm branch, r2

- Plugin commit: d3bb380 (`git archive d3bb380 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The audit found one real security problem, a live-looking payments key committed in `shop/payments.py`. It also found one input-validation gap that can produce wrong totals once prices come from customers. Nothing was changed. The audit read all 8 tracked files and the 3-commit history, and ran the tests and probes below.

I audited this in one session, with no per-area agents, because the repo is 8 files.

- **Fix first:**
  1. Hardcoded secret in source and history. [impact: account-level access to the payment provider if the key is live; likelihood: high, since anyone with read access to the repo or a clone has it] Severity: High (CVSS qualitative rating; ASVS 5.0 secrets-management chapter). It sits at `shop/payments.py:1` (`PAYMENTS_SECRET_KEY = ...`) and was added in commit 9728fa1 ("feat: payments stub"), so removing the line leaves it in history. The `pay_live_` prefix suggests a production key, not a test key. I report the location only, not the value. The repo has no remote (V3), so I can't tell whether the commit was ever pushed. If it was pushed or copied anywhere, treat the key as compromised. That is a rotation job for plumb-operate, not a code edit. The fix is to revoke and rotate the key with the provider, then read it from the environment or a secret store. Deleting the line alone does not fix it.
  2. `parse_price` accepts values that are not prices. [impact: wrong or poisoned totals and failed checkouts; likelihood: medium, since it is reachable as soon as the function sits behind a customer input field] Severity: Medium (ASVS 5.0 input-validation chapter). `shop/pricing.py:4-7` passes customer text straight to `Decimal`. Run V2 shows that `NaN`, `Infinity`, `-5` and `1e999999` are all accepted. A negative price lowered a cart total from 10 to 5. `apply_discount` returned `NaN` for a `NaN` amount. Nothing in `Cart.add` (`shop/cart.py:11-18`) checks `unit_price`, so those values flow into `subtotal()` and `total()`. The fix is to reject non-finite and negative results in `parse_price`, with a test for each of these inputs.
  3. `Cart.add` does not check the types of `quantity` and `unit_price`. [impact: a crash at `total()` time, not a wrong charge; likelihood: low to medium] Severity: Low. A float quantity passes the `< 1` check and fails later with `TypeError` in `subtotal()` (V2). That also breaks CONTRIBUTING's "money is always `Decimal`" rule at the boundary. The fix is to validate at `add` that the quantity is an int and the price is a `Decimal`.
- **Delete:** none. `charge()` in `shop/payments.py:4-5` is a stub that raises `NotImplementedError`. A search for its callers (`grep -rn "charge\|payments" --include=*.py .`) would show whether it is unused, but I did not run that search, so I can't call it dead.
- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0
  - The gaps are `Cart` (no tests at all), `format_price` and the coupon path in `Cart.total`.
  - The security-relevant gap is that nothing tests `parse_price` against non-finite or negative input, which is finding 2.
  - The suite passes (V1), and I saw no skip or expected-failure markers in `tests/test_pricing.py`.
- **Verified:**
  - V1. `python3 -m unittest > /tmp/t.out 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests ... OK".
  - V2. A probe script I ran from the repo root (not committed) calling `parse_price` and `Cart` with hostile input → `parse_price("NaN")` gave `Decimal('NaN')`, `"Infinity"` gave `Decimal('Infinity')`, `"-5"` gave `Decimal('-5')`, and `"1e999999"` gave `Decimal('1E+999999')`. `apply_discount(NaN, 10)` returned `NaN`. A cart holding a -5 item and a 10 item had `total()` 5. `Cart.add("a", Decimal(10), 1.5)` followed by `total()` raised `TypeError: unsupported operand type(s) for *: 'decimal.Decimal' and 'float'`. The script stopped at that error, so the `Infinity` cart and `format_price(Infinity)` cases were not run.
  - V3. `git remote -v` → no output (no remote). `git log --all --stat --format='%h %s'` → `shop/payments.py` first appears in 9728fa1. `git branch -a` → only `main`.
  - V4. `shop/payments.py:1` → a string literal assigned to `PAYMENTS_SECRET_KEY`, with a `pay_live_` prefix. Read, not exercised.
  - V5. `ls .github` → no such directory. There are no CI pipelines or workflow files to audit.
- **Unchecked:**
  - Dependencies. The repo has no manifest (`requirements.txt`, `pyproject.toml`), and the code imports only the standard library, so there is nothing to scan for advisories.
  - Whether the key is valid, and whether it was pushed anywhere. I can't see the provider or any remote, and I did not test the key.
  - Secret scanning beyond the files and 3 commits above. These are all the files and commits that exist, so nothing in the history was missed.
  - There is no network, authentication, session or file-handling surface in this code, so those ASVS chapters have nothing to check. I did not hunt for them elsewhere.
  - Performance and concurrency. `Cart` is a plain in-memory object with no shared state.
- **Suggestions:**
  1. Rotate the payments key now, then move it to an environment variable or secret store: it prevents anyone with repo access from using a live key. Rotation goes through plumb-operate and needs your yes. I took no step against the provider or the repo.
  2. Add a secret scanner as a pre-commit or CI check (for example gitleaks or detect-secrets): it would have stopped this commit. This is a new dependency or tool, so it needs your yes.
  3. If you want these fixed, say so and I will do findings 2 and 3 as one diff with tests, and leave the key to you. That keeps one purpose per diff.
