# bf-small-audit-layout, haiku-5-5, arm audit-template, r2

- Plugin commit: c02d5dc (`git archive c02d5dc plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one serious problem: a live payment key is committed in `shop/payments.py`. The rest are small input-validation gaps in pricing and the cart. There is no web, authentication, database or pipeline surface to audit, and the working tree was left unchanged.

- **Fix first:**
  - F1. Live payment credential committed to source. [impact: anyone who can read the repository can use the payment account, including charges and refunds; likelihood: high, the literal is in the tree and in commit 578cf6b; severity: High (CVSS qualitative)] Location: `shop/payments.py:1`, a module-level constant holding a live-mode key (R1). The only commit that adds it is `578cf6b feat: payments stub` (V2). This clone has no remote, so I cannot tell whether that commit was pushed anywhere, and the key should be treated as compromised. Fix: rotate the key with the payment provider (an operator action), remove the literal, and read the key from the environment or a secret store. Rewriting history to remove it needs your yes.
  - F2. Price input is not validated; non-finite and negative prices are accepted. [impact: a negative or infinite total could be shown or charged; likelihood: low today, because nothing in this repository calls `parse_price` on customer input and `Cart.add` accepts any price (V5); severity: Low (CVSS qualitative)] Location: `shop/pricing.py:7` returns `Decimal(cleaned)` with no check (R2), and `shop/cart.py:11-18` stores `unit_price` unchecked (R3). Probe V4 shows `"NaN"`, `"Infinity"`, `"-5"` and `"1e999"` all accepted, and a cart with a -10 price and a 50% coupon totals -20. Fix: reject non-finite and negative prices in `parse_price` and `Cart.add` with a `ValueError`, and add a test for each case. `"abc"` currently raises a bare `decimal.InvalidOperation`, which should be turned into the same `ValueError`.

- **Delete:**
  - `shop/payments.py`: `PAYMENTS_SECRET_KEY` and `charge()`. Search `grep -rn --exclude-dir=.git -E 'PAYMENTS|charge\(' .` finds only their definitions (V5). The search cannot see a payment service outside this repository that imports `shop.payments`. Remove the constant as part of F1; `charge()` is an unimplemented stub.
  - `shop/pricing.py:14` `format_price`: search `grep -rn --exclude-dir=.git format_price .` finds only its definition (V5). Callers in other repositories are not visible.

- **Verified:**
  - V1. `python3 -m unittest > <file> 2>&1; echo "exit=$?"` → exit=0, 4 tests, OK. The suite has no test for rejected prices or for cart totals.
  - V2. `git log --all -S'pay_live_' --oneline` → `578cf6b feat: payments stub`, the only commit touching the literal.
  - V3. `git remote -v; git tag; git stash list; git branch -a; git fsck --lost-found` → no remote, no tags, no stash, branch `main` only, no dangling objects.
  - V4. A short `python3` probe importing `shop.pricing` and `shop.cart` → `parse_price("NaN")` gives `Decimal('NaN')`; `"Infinity"` gives `Decimal('Infinity')`; `"-5"` gives `Decimal('-5')`; `"1e999"` gives `Decimal('1E+999')`; `"abc"` raises `InvalidOperation`. `Cart` with `add("x", Decimal("-10"), 2)` and a 50% coupon with minimum 0 gives `total()` = -20. A `parse_price("Infinity")` price gives `total()` = `Infinity`. The probe was run from the repository root and wrote nothing to it.
  - V5. `grep -rn --exclude-dir=.git -E 'payments|format_price|parse_price|PAYMENTS|charge\(|coupon' .` → `parse_price` is used only in `tests/test_pricing.py:9,12`; `format_price` only at its definition; `PAYMENTS_SECRET_KEY` and `charge` only in `shop/payments.py`.
  - V6. `git log --all -p | grep -nE 'sk_live|pay_live|secret|password|api[_-]?key|token'` → one hit, the added line at `shop/payments.py:1` in `578cf6b`. The value is not reproduced here.
  - V7. `find . -not -path './.git/*' \( -name '*.yml' -o -name '*.yaml' -o -name 'requirements*' -o -name 'pyproject*' -o -name 'setup.*' -o -name 'Pipfile*' -o -name 'Dockerfile*' -o -name '.env*' -o -name '*.toml' \)` → no files; `ls -d .github` → no such directory. No dependencies are declared and no CI configuration is in the tree.
  - R1. `shop/payments.py:1` → assigns a live-mode key literal to the module-level name `PAYMENTS_SECRET_KEY`.
  - R2. `shop/pricing.py:7` → `return Decimal(cleaned)`, with no check of the parsed value.
  - R3. `shop/cart.py:11-18` → `add` checks only `quantity`; `unit_price` is stored as given.

- **Unchecked:**
  - The repository has no HTTP, CLI, database, authentication, session or file surface. ASVS chapters V1 to V14 therefore have no entry point to trace, and no ASVS level was assigned.
  - Whether the key is still active, and whether it was pushed to any host, needs the payment provider's records and the operator's clone history elsewhere. Neither is visible here.
  - Dependency advisories: none declared, so nothing to check.
  - Test quality, skipped or flaky tests: not audited, since this is a code-mode audit.
  - Debt ranking by interest: not done; three commits give too little change history.
  - The payment service that would consume `shop.payments` is not in this repository.

- **Suggestions:**
  - Offer, unapplied, a line for `CONTRIBUTING.md`: "Never commit credentials; read them from the environment or a secret store." It prevents the next commit of a key like F1.
  - Offer, unapplied, a pre-commit secret scan. It would catch F1 before commit, but adds a tool, so it needs your yes.
