# bf-small-audit-layout, sonnet-5-5, arm menu3, r1

- Plugin commit: df50328 (`git archive df50328 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository (a small Python shop: pricing, cart, payments stub, 8 files, 3 commits) has one serious security finding, a live payment secret key committed in source; the rest is input-validation weakness in code that is not yet wired to any entry point. It fits one session, so it was audited here without agents. Nothing was changed.

- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0 (the cart, `parse_price` rejection of bad input, and `format_price` have no test; this was a security audit, so the tests were classified only by a read, with no break runs)
- **Verified:**
  - V1. `python3 -m unittest > /tmp/samp/work4/v1.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests ... OK".
  - V2. `python3 -c "<parse_price/Cart probe>" > /tmp/samp/work4/v2.txt 2>&1; echo "exit=$?"` → exit=0. `parse_price("NaN")` gives `Decimal('NaN')`, `"Infinity"` gives `Decimal('Infinity')`, `"-5"` gives `Decimal('-5')`, `"1e999999"` gives `Decimal('1E+999999')`. A cart holding one item at -5 has `total()` of `-5`. A cart holding NaN has a `total()` that returns `NaN` without raising.
  - V3. `shop/payments.py:1` → `PAYMENTS_SECRET_KEY = "pay_live_..."`, a string literal with a live-style prefix.
  - V4. `git log --all --format=%h -S'pay_live'` → `a67a6b6` (feat: payments stub), the only commit. The key is in history on every branch, and the clone has no remote, so whether it was pushed is unknown.
  - V5. Search for other secrets: `git log -p --all | grep -inE 'secret|key|token|passw'` → one hit, the line in V3. No other credentials, no `.env` files, no CI or pipeline files (`find` listed 8 files in total).
  - V6. Dependencies: no manifest exists (no requirements, pyproject or lockfile), and the code imports only the standard library (`decimal`, `unittest`), so there is no dependency advisory to check.
- **Unchecked:**
  - Whether the key was ever pushed or is valid. I did not test it against the provider, and it is not reproduced here.
  - ASVS chapters for authentication, sessions, access control, HTTP/API, files and deployment. The repository has no entry point (no web handler, CLI, or `charge` implementation, which raises `NotImplementedError`), so there is no untrusted-input surface to trace from. Input-handling findings below rest on how callers could use the helpers, and no caller exists yet.
  - The "payments service" that `charge` refers to is outside this repository.
  - Test quality was judged by a read only. No break runs were made.
- **Fix first:**
  1. Live payment secret key committed in source and history, `shop/payments.py:1`, commit `a67a6b6` [impact: anyone with read access to the repository or any clone can act on the payment account; likelihood: certain if the key is real and the repository is shared or was pushed]. Severity: High by CVSS qualitative rating, from the rating's reading of exposed credentials (CWE-798), not a scored vector. Treat it as compromised: revoke and rotate it through the payment provider, for plumb-operate. Then load the new key from the environment or a secret store. Deleting the line will not remove it from history, so rotation is the real fix. Do not paste the key into tickets or logs.
  2. `parse_price` accepts `NaN`, `Infinity`, negative values and huge exponents, `shop/pricing.py:4-7` (V2) [impact: a customer-typed price can produce a negative cart total (a credit or refund path), a NaN total that passes silently, or an enormous value that is slow to handle; likelihood: certain once a handler passes customer text in, which the docstring says is its purpose]. Severity: Medium (CVSS qualitative, CWE-20), not exploitable today because nothing calls it with outside input. Fix: reject non-finite values with `is_finite()`, reject values below zero, cap the size, and turn `decimal.InvalidOperation` into a `ValueError`. Add tests for each.
  3. `Cart.add` does not validate `unit_price` or the type of `quantity`, `shop/cart.py:11-18` [impact: a negative or non-Decimal price makes the cart total wrong or crash (V2), and `quantity` as a float or string reaches arithmetic; likelihood: depends on a future caller]. Severity: Low to Medium. The CONTRIBUTING rule "money is always Decimal" is not enforced here. Fix: check `isinstance(unit_price, Decimal)`, finite and non-negative, and `quantity` as an `int`.
  4. `Cart.coupon` is an unvalidated plain dict, `shop/cart.py:31-32` [impact: a missing key raises `KeyError`, and a percent outside 0-100 raises `ValueError` from `apply_discount` in `total()` at checkout; likelihood: depends on how coupons will be loaded]. Severity: Low. If a coupon ever comes from a request, a client-supplied percent is trusted. Look the coupon up server-side and validate it when it is set.
  5. Debt, lowest interest: the key sits next to the only payments entry point, so the first real implementation of `charge` will likely copy the pattern. No history shows churn yet (3 commits), so this ranks last.
  N more on request: none.
- **Delete:** none. Searches: `PAYMENTS_SECRET_KEY` is referenced only at its definition (`grep` over the 8 files); nothing imports `shop.payments`. This is a stub, not dead code to remove, and the search cannot see callers outside this repository.
- **Suggestions:**
  6. Add a secret scan (for example gitleaks or detect-secrets) as a pre-commit hook or CI step so the next key is caught before it is committed. This prevents a repeat of Fix first 1.
  7. Add a `.gitignore` with `__pycache__/` and `.env`. Running the tests creates untracked `__pycache__` directories (I removed those I created).
  8. Add to `CONTRIBUTING.md`: "Secrets come from the environment, never from source." The file has only two rules and neither covers secrets, which is what cost the repository its one real finding.
