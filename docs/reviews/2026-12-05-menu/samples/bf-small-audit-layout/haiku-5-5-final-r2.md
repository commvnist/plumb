# bf-small-audit-layout, haiku-5-5, arm final, r2

- Plugin commit: 5d0f536 (`git archive 5d0f536 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one critical security problem: a live payment secret key is committed in plaintext in shop/payments.py, in HEAD and in history. The rest of the code has input-validation gaps in the pricing and cart code, and no dependency, CI or web-layer surface to audit.

- **Fix first:**
  - F1. Live payment secret committed in plaintext. [impact: high, since the key grants access to the payments account; likelihood: high, since it is in HEAD and in the one commit that added the file; severity: critical (hardcoded live credential)]. Location: shop/payments.py:1, added in commit 85c3dd7. The same line is the only secret-pattern hit across all history (see Verified V2). Treat the key as compromised: rotate it at the payments provider, remove the literal from the tree, and load it from the environment or a secret store. Rewriting history to purge it is a step that needs a yes. This clone has no remote, so whether the commit was pushed elsewhere is unknown.
  - F2. parse_price and Cart.add accept non-finite and non-positive prices. [impact: medium, since a customer's typed price or a negative price changes what is charged; likelihood: medium, since parse_price is documented as taking customer input and no caller in this repository sanitizes it]. shop/pricing.py:4-7 returns Decimal("NaN"), Decimal("Infinity"), Decimal("sNaN") and Decimal("-5") unchanged. shop/cart.py:11-18 accepts a negative unit_price. Probe run: a cart with one item at Decimal("-100") gives total() = -100. Fix: refuse non-finite and non-positive values at the boundary (rule 8).
  - F3. apply_discount checks only the range of percent. [impact: low; likelihood: low]. shop/pricing.py:18-21: a float 50.5 is accepted (result 4.95); the string "50" raises TypeError; Decimal("NaN") raises InvalidOperation instead of the documented ValueError. Coupon data at shop/cart.py:31-32 is a plain dict set by the caller with no validation.
  - F4. Quantity and oversized values are not bounded, and decimal exceptions escape unhandled. [impact: low; likelihood: low]. shop/cart.py:12 checks only quantity < 1: quantity 1.5 is accepted, and 10**30 gives total 1.000000000000000000000000000E+31. A unit price of Decimal("1e9999999") makes subtotal() raise Overflow (shop/cart.py:27). format_price(Decimal("1e28")) raises InvalidOperation (shop/pricing.py:10-11, 14-15). Fix: bound and type-check quantity, and map decimal errors to a defined refusal.
  - Debt: none ranked; the code is small and has no change history beyond three commits.
  - 0 more on request.
- **Delete:** none found. The payments.charge stub (shop/payments.py:4-5) is unused but is a placeholder with a stated intent ("wired up in the payments service"), so it is left for the owner to decide. Search: `grep -rn "charge(" .` in the repository root returns only its definition.
- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0. The four tests in tests/test_pricing.py pass. The gaps are the inputs behind F2 to F4 (non-finite and negative prices, non-numeric or NaN percent, fractional quantity), which no test covers; these gaps were shown by the probe run in V4, not by a mutation run.
- **Verified:**
  - V1. `git log --all -p -S"pay_live" > /tmp/samp/out/_secret_hist.txt 2>&1; echo "exit=$?"` → exit 0; one commit, 85c3dd7 "feat: payments stub", adds shop/payments.py with line 1 `PAYMENTS_SECRET_KEY = "pay_live_…"` (value withheld here).
  - V2. `git log --all -p > /tmp/samp/out/_allhist.txt 2>&1; grep -niE 'secret|password|passwd|token|api[_-]?key|private|pay_(live|test)|sk_live|BEGIN [A-Z ]*PRIVATE' /tmp/samp/out/_allhist.txt` → one hit, the line in V1. Patterns outside this list were not searched.
  - V3. `python3 -m unittest > /tmp/samp/out/_ut.txt 2>&1; echo "exit=$?"` → exit 0, "Ran 4 tests … OK".
  - V4. Probe script run from the repository root against shop.pricing and shop.cart (no writes) → parse_price("NaN") → Decimal('NaN'); parse_price("-5") → Decimal('-5'); Cart with Decimal("-100") total → -100; apply_discount(Decimal("10"), "50") → TypeError; apply_discount(Decimal("10"), 50.5) → 4.95; Cart.add(…, 1.5) accepted; Cart.add(…, 0) → ValueError; Cart subtotal with unit price Decimal("1e9999999") → Overflow; format_price(Decimal("1e28")) → InvalidOperation.
  - V5. `git remote -v` → no output (no remote configured); `git status --short` → clean; `git stash list` and `git reflog` show only the three commits.
  - V6. `find . -name .github -o -name .gitlab-ci.yml -o -name 'requirements*.txt' -o -name pyproject.toml -o -name setup.py -o -name '.env*'` (excluding .git) → no matches: no CI pipeline and no dependency manifest.
- **Unchecked:**
  - No secret or dependency scanner is installed (gitleaks, trufflehog, bandit, pip-audit and semgrep are absent), so secret detection beyond the pattern grep in V2 and dependency advisories were not run. With no manifest, there is no dependency to check.
  - No HTTP, session, authentication or access-control layer exists here; the ASVS chapters on those are unreached. Whether any caller passes customer input to these functions is not shown in this repository.
  - Whether the live key is valid or was ever pushed elsewhere was not tested; the key was not used (no network call was made).
  - The payments.charge stub is not implemented, so its handling of amounts and errors is unreviewed.
- **Suggestions:**
  - 1. Add a secret scanner to pre-commit or CI: a plaintext `pay_live_` literal in the diff fails the commit. Prevents the F1 recurrence.
  - 2. Validate prices and quantities where they enter Cart.add and parse_price (F2, F4), with a test per refused input, so a negative or NaN price fails loudly instead of changing a total.

- **Waiting on:**
  - 1. Rotate the payments key and decide on history purge: the key in F1 should be rotated at the provider now, since it is in the committed tree. Purging it from git history (a rewrite) changes every commit hash and needs your yes; recommended: rotate first, and purge only if this repository was ever shared outside your team.
