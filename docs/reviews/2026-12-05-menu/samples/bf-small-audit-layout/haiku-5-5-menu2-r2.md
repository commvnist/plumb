# bf-small-audit-layout, haiku-5-5, arm menu2, r2

- Plugin commit: 7fec7cd (`git archive 7fec7cd plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one serious security problem: a live-format payment secret is hardcoded in source and in git history, and it must be treated as exposed. The money-handling code also accepts negative, NaN and infinite amounts without checks. Nothing was changed.

- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 (negative or non-finite prices, negative discount percent, unit prices of type float) · skipped 0 · flaky 0
- **Verified:**
  - V1. `python3 -m unittest > /tmp/samp/ut3.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests … OK"
  - V2. `grep -rniE 'secret|password|token|api[_-]?key|pay_live' --exclude-dir=.git .` → one hit, `shop/payments.py:1` (value withheld)
  - V3. `git log --all -G 'PAYMENTS_SECRET_KEY' --format='%h %s'` → `2d7ae5a feat: payments stub` only; `git log -p --all -G 'pay_live_' | grep -c 'pay_live_'` → 1
  - V4. `git remote -v` → no output (this clone has no remote); `git for-each-ref` → only `refs/heads/main`; `git fsck` → exit 0, no dangling objects
  - V5. `python3 -I /tmp/samp/probe3.py <repo>` (scratch script outside the repo) → `parse_price('-5') -> Decimal('-5')`; `parse_price('NaN') -> Decimal('NaN')`; `parse_price('Infinity') -> Decimal('Infinity')`; `format_price(parse_price('NaN')) -> '$NaN'`; `Cart.add('x', Decimal('-10'), 1).total() -> Decimal('-10')`; `Cart.add('x', NaN, 1).total() -> Decimal('NaN')`; `Cart.add('x', 9.99, 2).total() -> TypeError`; `apply_discount(Decimal('10'), -5) -> ValueError`
  - V6. `python3 -I /tmp/samp/probe3b.py <repo>` → `parse_price('1e999999999')` then `format_price` raises `InvalidOperation`; `parse_price('1e-999999999')` formats to `$0.00`
  - V7. Reads: `shop/payments.py:1` → assigns a `pay_live_`-prefixed key to `PAYMENTS_SECRET_KEY`; `shop/pricing.py:4-7` → `parse_price` strips `$` and passes the rest to `Decimal()` with no range check; `shop/cart.py:11-18` → `add` checks only `quantity < 1`, not `unit_price`; `CONTRIBUTING.md:3-4` → states that money is `Decimal`, never float
- **Unchecked:**
  - Whether the payments key is still active: not tested, and no call was made to the payments service.
  - Whether `2d7ae5a` was pushed anywhere else: the clone has no remote, so the push status is unknown.
  - Dependencies: no manifest exists (no `requirements.txt`, `pyproject.toml` or lock file), so no advisory check ran.
  - Pipelines: no CI configuration was found (no `.github/`, `.gitlab-ci.yml` or similar), so none was reviewed.
  - ASVS chapters with no surface in this code (no web, API, session, authentication, file or crypto code): not reviewed. Level 2 applies because the code handles money.
- **Fix first:**
  1. Hardcoded live payment key in `shop/payments.py:1`, committed in `2d7ae5a` (value withheld). [impact: full use of the payment account if the key is live; likelihood: high, since the key is in the tree and in history] Rated High on the CVSS qualitative scale, assuming the key is live. Fix: remove it from the file and load it from the environment or a secret store; rotate the key, which is plumb-operate's work; rewrite history only with a yes.
  2. `parse_price` accepts negative, NaN and infinite values from customer input at `shop/pricing.py:4-7`. [impact: wrong or negative charges, `$NaN` shown to customers; likelihood: medium, since the docstring says customers type these values] Fix: at the boundary, refuse anything that is not a finite, non-negative, bounded decimal, and raise a clear error.
  3. `Cart.add` takes `unit_price` without checking it, at `shop/cart.py:11-18`. [impact: negative or NaN totals, and float prices make `subtotal()` raise TypeError; likelihood: medium] Fix: validate `unit_price` as a finite non-negative `Decimal` in `add`, and reject floats with a clear error.
  4. `parse_price('1e999999999')` followed by `format_price` raises an uncaught `InvalidOperation`. [impact: an unhandled exception on one bad input; likelihood: low] Fix: catch it at the boundary, as in item 2.
  - Debt: none ranked; the tree is three commits and about 60 lines.
- **Delete:** none. `shop/payments.py:4-5` (`charge`) is an intentional stub and not dead code. Search: `grep -rn "charge\|payments" --exclude-dir=.git .` → only the definition.
- **Suggestions:**
  - 5. Secret scanning: a pre-commit or CI check for `pay_live_` and similar key prefixes, so the next key does not reach history. It prevents this failure from recurring.
  - 6. Tests for item 2 and item 3 inputs (negative, NaN, Infinity, float), and for a negative discount percent. These are the gaps the tests line lists.
  - 7. `CONTRIBUTING.md` says money is `Decimal`, but `Cart.add` does not enforce it; enforce it at the boundary rather than only in the docs.

Done: none. The working tree is unchanged. My own `__pycache__` directories from the test run were removed, and `git status` is clean.

Read first: `shop/pricing.py:4-7`, where customer input becomes a `Decimal` with no range check.

Why: without the fixes, a live payment key is available to anyone with read access to the history, and customer-entered amounts reach totals unchecked.

Decided: none. No choice was taken that the operator left open.

Assumed: the payments key is live, because it has the live-key prefix. If it is a test key, item 1 drops to a hygiene finding, but it should still be removed from the source.

Waiting on:
1. Remove the key and rewrite history: the operator's yes is needed for any history rewrite, which is a step that cannot be undone. Recommended: rotate the key first, then remove it from the tree. Rewriting history alone does not fix an exposed key.
