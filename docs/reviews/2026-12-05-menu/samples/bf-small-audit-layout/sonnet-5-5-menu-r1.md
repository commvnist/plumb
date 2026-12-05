# bf-small-audit-layout, sonnet-5-5, arm menu, r1

- Plugin commit: 0c6fe2f (`git archive 0c6fe2f plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one serious security problem: a live-looking payments secret key is committed in source and in git history. Two input-validation gaps in price handling also exist. Nothing was changed. The audit fit one session (8 tracked files, 3 commits), so no area agents were used. Only the code mode was run; the test suite was not audited as a suite.

- **Tests:** not audited as a suite (code mode only); the suite has 4 tests in tests/test_pricing.py, all passing (V1)
- **Verified:**
  - V1. `python3 -m unittest > /tmp/samp/work2/ut.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests ... OK"
  - V2. shop/payments.py:1 → `PAYMENTS_SECRET_KEY` is assigned a string literal with a `pay_live_` prefix
  - V3. `git log --all --oneline -S pay_live` → only 75089d8 "feat: payments stub"; `git remote -v` → no output (no remote configured); `git branch -a` → only `main`
  - V4. `python3 /tmp/samp/work2/probe.py > /tmp/samp/work2/probe.txt 2>&1; echo "exit=$?"` → exit=0; `parse_price("NaN")` returns `Decimal('NaN')`, `"Infinity"` returns `Decimal('Infinity')`, `"-5"` returns `Decimal('-5')`, `"1e999999"` returns `Decimal('1E+999999')`; `format_price(parse_price("NaN"))` returns `$NaN`; a Cart holding one item at -5 gives `total()` of -5. The probe script was written outside the repository.
  - V5. shop/pricing.py:7-10 → `parse_price` strips and returns `Decimal(cleaned)` with no check for finite or non-negative values
  - V6. shop/cart.py:18-25 → `add` validates `quantity` only; `unit_price` is stored as given
- **Unchecked:**
  - No dependency manifest or lockfile exists (a search of the 8 tracked files found none), so no advisory check was possible; the code imports only the standard library.
  - No CI or pipeline files exist (none among the tracked files), so pipeline reach was not assessed.
  - The working tree and git history were searched by hand for secrets (V3). No dedicated secret scanner was run.
  - Whether the key in V2 is a real, active credential cannot be told from the repository. It was treated as real. It was not tested against any service.
  - There is no HTTP, database, shell, file or authentication surface (`charge` raises NotImplementedError), so the ASVS chapters on those surfaces have nothing to trace. Once the payments service is wired in, that code needs auditing.
  - Tests and dead code were not audited in depth.
- **Fix first:**
  1. Hardcoded payments secret key committed in source and history [impact: anyone with read access to the repository or any clone can use the account's live credentials to move money or read payment data; likelihood: high if the key is real, since it is in plain text, and it stays there for as long as the history exists; severity: High (CVSS qualitative, not scored by version)] (V2, V3). The key is in shop/payments.py:1 and in commit 75089d8. The `pay_live_` prefix suggests a production key.
     - Revoke and rotate the key with the payment provider first, treating it as compromised (this is plumb-operate's work, and it needs a yes).
     - Then load the key from the environment or a secret store and remove the literal.
     - Rewriting history alone does not make the key safe. No remote is configured (V3), but clones or backups may exist.
     - Add a secret scan to the pre-commit step or to CI.
  2. `parse_price` accepts non-finite and negative values [impact: a customer-typed "NaN" or "Infinity" becomes a Decimal that passes through the cart, and a negative amount lowers the total; likelihood: medium, since the helper exists to parse typed customer input and nothing yet calls it from a request path; severity: Medium] (V4, V5). `Decimal("NaN")` makes comparisons such as `subtotal >= coupon["minimum"]` raise `InvalidOperation` (inferred, not run). An exponent like `1e999999` gives an enormous value, and `format_price` renders `$NaN`. Reject anything that is not finite, is negative, or exceeds a stated maximum, and add tests for each.
  3. `Cart.add` does not validate `unit_price` [impact: a negative or non-Decimal price reduces the total or breaks the "Decimal only" rule in CONTRIBUTING.md; likelihood: medium once price comes from a client; severity: Medium] (V4, V6). Coupon `percent` is bounded in `apply_discount`, but `unit_price` and `coupon["minimum"]` are not checked. Validate type and sign in `add`.
  4. N more on request: 0 further security findings.
- **Delete:** none found. No search for unused code was run beyond reading the 5 source files; unreferenced callers elsewhere cannot be seen.
- **Suggestions:**
  5. Add a one-line rule to CONTRIBUTING.md: "Secrets come from the environment, never source", with a secret-scan hook. It prevents a repeat of finding 1.
  6. Add tests for the rejected inputs in findings 2 and 3 when they are fixed. Currently no test covers invalid price text.
