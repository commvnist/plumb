# bf-small-audit-layout, sonnet-5-5, arm menu, r2

- Plugin commit: 0c6fe2f (`git archive 0c6fe2f plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The audit found one confirmed security problem, a live-looking payments secret key committed in source. It also found one input-validation weakness in price handling. The repo is 89 lines, so I audited it in one session without sub-agents, and changed nothing.

- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0
- **Verified:**
  - V1. `python3 -m unittest > /tmp/samp/work2/ut.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests ... OK".
  - V2. `git log -p --all | grep -iE 'key|secret|token|passw'` → one hit, the added line for `PAYMENTS_SECRET_KEY` in commit 75089d8 ("feat: payments stub"). That commit is the only one touching `shop/payments.py`, and `git log --all --stat` shows no other history for it.
  - V3. `shop/payments.py:1` → `PAYMENTS_SECRET_KEY` is a string literal beginning `pay_live_`. It sits in a module with no other use, and `shop/payments.py:4-5` is a stub that raises `NotImplementedError`. I did not test whether the key is valid, and the value is not repeated here.
  - V4. `git remote -v; git branch -a` → no remote, only `main`. I cannot tell from the repo whether it was pushed or shared elsewhere.
  - V5. A probe script (stdin heredoc, `exit=0`) called `parse_price` on `"NaN"`, `"Infinity"`, `"-5"` and `"1e999999"`. It returned `Decimal` values `NaN`, `Infinity`, `-5` and `1E+999999`, with no error for any of them. A `Cart` holding a `Decimal("-5")` item gave `total()` of `-5`. A `Cart` that then also held a `Decimal("NaN")` item gave `total()` of `NaN`.
  - V6. `shop/cart.py:11-18`, `shop/cart.py:31` → `add` validates only `quantity`, not `unit_price`. `total` compares `subtotal >= coupon["minimum"]` with no guard.
  - V7. Searches of the tree for `eval`, `exec`, `subprocess`, `pickle`, `os.system`, `open(`, `sql`, `requests` and `http` found no use. The same search of `.github`, CI files and dependency manifests found none, because none exist.
- **Unchecked:**
  - Whether the key in `shop/payments.py:1` is real or a placeholder, and whether it was ever pushed or shared. I did not contact the provider.
  - ASVS chapters for sessions, authentication, access control, file handling, APIs and deployment have no code surface here, so there is nothing to test against them.
  - Dependencies and pipelines: the repo has no manifest, lockfile or CI, so no advisory scan was possible. The code imports only the standard library.
  - The payments service and any caller of `parse_price` or `Cart` outside this repo. Where untrusted input actually enters is therefore unknown.
  - No scratch-copy break or mutation runs were made. The gaps below rest on reads and the V5 probe.
- **Fix first:**
  1. Hard-coded live payments secret key committed to source at `shop/payments.py:1`, and present in history since 75089d8. [impact: anyone with read access to the repo or any clone can use the account's secret key; likelihood: high if the key is real, since it is in plaintext and in history] Severity by CVSS qualitative rating: High, provisional until the key's validity is known (CWE-798). Treat the key as compromised and have it rotated (a task for plumb-operate), because deleting the line does not remove it from history. Then load the key from the environment or a secret store. Rewriting history only helps once the key is rotated, and it needs your yes.
  2. Unvalidated price input, at `shop/pricing.py:4-7` and `shop/cart.py:11-18`. [impact: a customer-typed price or a `unit_price` can be `NaN`, `Infinity`, negative or huge-exponent, which gives a negative or `NaN` cart total, or an uncaught `decimal.InvalidOperation` on comparison. If total feeds a charge, that is a free or incorrect charge; likelihood: medium, since it depends on a caller passing user text to `parse_price` and the payments path is a stub] Severity: Medium, provisional (CWE-20). Fix: have `parse_price` reject non-finite and negative values and `Cart.add` check that `unit_price` is finite and not negative. Check `charge` inputs when the payments service is wired up.
  3. Test gaps by risk, each shown by the V5 probe. [impact: money logic is untested; likelihood: medium] `Cart.total` and the coupon branch at `shop/cart.py:31` have no test, nor do `format_price` and `Cart.add` merging or its quantity check. `tests/test_pricing.py` covers only `parse_price`, `_round_cents` and one `apply_discount` rejection. There is no test for `percent` of 0 or 100, and none for bad input to `parse_price` (it also does not strip a `,` or reject an empty string, which raises `InvalidOperation`).
  - Debt: none worth ranking. The history is 3 commits and the code is small.
  - N more on request: 0.
- **Delete:**
  4. `PAYMENTS_SECRET_KEY` at `shop/payments.py:1` and its value in history (see item 1). `grep -rn PAYMENTS_SECRET_KEY .` finds no reader, so removing it breaks nothing in this repo. The search cannot see other repos or deployments that import it.
- **Suggestions:**
  5. Add a secret scan (for example a pre-commit hook or a CI step) so a key like this is caught before it is committed. It prevents a repeat of item 1.
  6. Add `CONTRIBUTING.md` text under rule 20: "Never commit credentials; read them from the environment." It saves the next session from rediscovering this.
