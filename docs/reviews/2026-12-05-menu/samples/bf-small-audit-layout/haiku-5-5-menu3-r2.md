# bf-small-audit-layout, haiku-5-5, arm menu3, r2

- Plugin commit: df50328 (`git archive df50328 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one serious security problem: a live payments secret key is committed in plain text in the current HEAD commit. Input validation in the price parser is the other real gap. Nothing was changed.

- **Done:** Nothing changed. No commit, no file edited, no push. The working tree is clean. Scratch copies were made under /tmp/samp/work4 and removed after use.
- **Read first:** shop/payments.py:1, the committed key constant.
- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0 (skip and flaky counts not reachable: no CI history exists).
- **Why:** A live key in the repository gives anyone who can read it access to the shop's payments account. Customer-typed prices can enter the cart and totals as NaN or Infinity, and nothing rejects them.
- **Decided:** D1. Ranking the committed key first: it is a credential exposure with a fixed remedy, while the price-parser issue needs input policy to be decided. Strongest alternative was ranking by likelihood of exploitation, which the parser issue wins on input volume. Chosen because the key's impact is a direct payments-account compromise.
- **Assumed:** A1. The key is a live-mode credential: the value uses the `pay_live_` prefix (inferred from the value's form, not verified against the payments provider). If it is a test key, finding 1 drops to low impact. A2. The repository has been or may be shared: no remote is configured here, so whether the key was pushed is unknown.
- **Risk and way back:** No changes made, so nothing to undo. The recommended fixes below each change behaviour and need a yes before they land.
- **Verified:**
  - V1. `cd /tmp/samp/work4/bf-small-audit-layout/haiku-menu3-r2 && git grep -n -i -E 'secret|password|token|api[_-]?key|pay_live|sk_live' $(git rev-list --all)` → one hit: `a67a6b6:shop/payments.py:1` holds a `PAYMENTS_SECRET_KEY` string with a `pay_live_` value (value withheld here). No other commit matches.
  - V2. `cd <repo> && git remote -v; git branch -a; git log --all --oneline | wc -l` → no remote; only `main`; 3 commits.
  - V3. `cd <repo> && PYTHONDONTWRITEBYTECODE=1 python3 -c "from shop import pricing; [print(repr(s), repr(pricing.parse_price(s))) for s in ['NaN','Infinity','sNaN','1e999999']]"; echo exit=$?` → exit=0; each value returned as a Decimal with no error (NaN, Infinity, sNaN, 1E+999999).
  - V4. same repo, `PYTHONDONTWRITEBYTECODE=1 python3 -c "from shop import pricing; print(pricing.format_price(pricing.parse_price('NaN')))"` → `$NaN`; with `'Infinity'` → exit=1, uncaught `decimal.InvalidOperation`.
  - V5. Scratch copy of the repo, `cd <scratch> && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest` → `Ran 4 tests … OK`, exit 0 (the project's own test command, on the unchanged state).
  - V6. Scratch copy, `Cart.add` with `Decimal("-10")` × 2, then `subtotal()` → `-20`; `Cart.add` with `Decimal("NaN")`, then `total()` → `NaN`, no error.
  - V7. Scratch mutant: `shop/cart.py:12` `if quantity < 1:` replaced by `if False:`, then `python3 -m unittest` → still `Ran 4 tests … OK`, exit 0. The quantity guard has no test.
  - V8. `grep -rn "PAYMENTS_SECRET_KEY\|payments" --include=*.py .` → only `shop/payments.py:1` and `:5`; nothing imports it.
  - V9. Searches that found nothing: `find . -path ./.git -prune -o -type f -print` lists 8 files, none is CI config, a dependency manifest or a lockfile, `.env` or key file; `ls -la` shows no `.github`; `grep -rln "Cart\|cart" tests/` → no match (exit 1).
- **Reviewed:** none. This audit is read-only and writes no diff; plumb-build's review step does not apply.
- **Unchecked:**
  - Whether the key was ever pushed to a remote: none is configured in this clone, so the "compromised" status is unconfirmed.
  - Whether the key is live or test: the prefix is read, the provider was not checked.
  - Dependency advisories: no manifest exists, so there is nothing to scan.
  - CI pipelines and token scope: no pipeline configuration exists.
  - ASVS chapters other than V2 (validation) and V13 (configuration), which are the only ones this code has a surface for.
  - Debt: three commits give too little history to rank change interest.
- **Fix first:**
  1. Live payments key committed in shop/payments.py:1 and in commit a67a6b6. `[impact: a payments-account compromise, allowing charges or refunds; likelihood: high, since the key is in HEAD and readable by anyone with repo access]`. Fix: rotate the key at the provider (plumb-operate, needs a yes); remove the constant and read the key from the environment; rewrite history only with a yes, and only after rotation.
  2. Customer price parsing accepts NaN, Infinity, sNaN and exponent-bomb values, shop/pricing.py:6-7 (`parse_price`). `[impact: a price of "$NaN" displayed and a NaN cart total with no error, or an uncaught InvalidOperation in format_price (V3, V4); likelihood: high, since the input is typed by customers]`. Fix: reject non-finite values and bound the exponent at parse time, with tests for each.
  3. Cart prices unchecked, shop/cart.py:18 (`Cart.add`). `[impact: a negative subtotal when a negative price is passed (V6); a float price fails later in total() with TypeError, against the Decimal rule in CONTRIBUTING.md; likelihood: low until a caller takes prices from input]`. Fix: reject non-Decimal and negative prices in `add`.
  4. Untested quantity guard, shop/cart.py:12-13, and no tests for the Cart class at all. `[impact: a regression that accepts quantity 0 or negative corrupts totals; likelihood: medium]`. The mutant in V7 survives. Fix: add Cart tests with a case for quantity 0 and -1.
- **Delete:**
  5. `PAYMENTS_SECRET_KEY` in shop/payments.py:1. Search V8 shows nothing reads it. The search cannot see other repositories or services that might read the constant by name. Delete it together with the rotation in finding 1.
- **Waiting on:**
  6. Rotate the payments key and remove it from the file. Next step: the operator rotates the key at the payments provider (a live change, plumb-operate). Recommended: rotate first, then remove the constant and rewrite history only with a yes. The history rewrite is destructive and affects anyone who has cloned the repo.
- **Suggestions:**
  7. Add a pre-commit secret scan (for example gitleaks) and a CONTRIBUTING.md line forbidding credentials in source. Prevents the same key from being committed again.
  8. Add a CONTRIBUTING.md rule that prices must be finite, non-negative Decimal values, so the parser and cart checks have a stated source. Prevents the input gap in finding 2 from being reintroduced elsewhere.
