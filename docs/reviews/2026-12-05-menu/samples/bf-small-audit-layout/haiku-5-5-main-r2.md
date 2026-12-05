# bf-small-audit-layout, haiku-5-5, arm main, r2

- Plugin commit: 96c57cc (`git archive 96c57cc plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The audit found one serious problem: a live-looking payments secret key is hardcoded in the tree and in commit d90db9e. The rest is input-validation gaps in the pricing code. Nothing was changed.

- **Fix first:**
  1. **Live payments key hardcoded in source.** `shop/payments.py:1` assigns a `pay_live_…` key as a module constant, and it is still in the working tree. The same value is in commit `d90db9e` ("feat: payments stub"). Remediation: rotate the key at the payments provider, load it from the environment or a secrets store, and remove it from the tree. Rewriting history to purge it needs your yes, because it changes commits. `[impact: high, a live payments credential gives access to the payment account and money movement; likelihood: high if this repository has been pushed or shared, which I could not confirm because no remote is configured in this clone]`. Rotation is a live-system step, so plumb-operate handles it. Treat the key as compromised until the provider confirms rotation.
  2. **Customer price parsing accepts values it cannot price.** `shop/pricing.py:4-7` (`parse_price`) passes the text straight to `Decimal`. It accepts negatives (`"-5"` → `-5`), `NaN` (returned silently; `format_price` then prints `$NaN`), and `Infinity` or `1e999999` (parse succeeds, then `format_price` raises `InvalidOperation`). The docstring says customers type these prices, so the boundary is untrusted. Fix: validate at the parse boundary, refusing non-finite and negative values with a clear error. `[impact: medium, a wrong price is shown or charged; likelihood: medium, it depends on whether a customer's text reaches this function in the calling code, which is not in this repository]`.
  3. **Cart accepts a negative unit price.** `shop/cart.py:11-18` (`Cart.add`) checks `quantity` but not `unit_price`. A probe `Cart.add("gift", Decimal("-100"), 1)` gave a total of `-100`. Fix: reject non-positive prices where a price enters the cart. `[impact: medium, totals can go negative; likelihood: low to medium, depends on whether prices come from callers outside the codebase]`.
  4. **Coupon percent type is not checked at the cart.** `shop/cart.py:31-32` passes `coupon["percent"]` to `apply_discount`. A string percent raises `TypeError`, and an out-of-range percent raises `ValueError`. Both fail loudly, so this is a clarity issue, not a hole. `[impact: low; likelihood: low]`.
  No debt items were ranked. The codebase is small and the history has three commits.
- **Delete:** none. No unused code was found. `Cart.remove`, `item_count`, and `_round_cents` are used, and `payments.charge` is a stub that raises `NotImplementedError`.
- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0. The four tests in `tests/test_pricing.py` pass. The gaps are: no test that `parse_price` rejects or handles `NaN`, `Infinity`, or negative input (finding 2 survives every test); no test that `Cart.add` refuses a negative price (finding 3); and no test for `Cart` coupon handling at all.
- **Verified:**
  - V1: `git log --all -p --format='--- %h %s' | grep -inE 'secret|password|passwd|token|api[_-]?key|BEGIN .*PRIVATE|AKIA|sk_live|sk_test'` → one hit, line 9 of the patch from `d90db9e`, showing the `PAYMENTS_SECRET_KEY` assignment. The value is not reproduced here.
  - V2: `git show --stat d90db9e` → `shop/payments.py | 5 insertions`. The key was introduced in that commit.
  - V3: `git remote -v` → no output, exit 0. This clone has no remote, so I could not check whether the commit was pushed anywhere else.
  - V4: `python3 -m unittest` → `Ran 4 tests … OK`, exit 0.
  - V5: `python3 -I` probe of `shop.pricing.parse_price` and `format_price` with `NaN`, `Infinity`, `-5`, `1e999999`, `abc`, `" 7 "`, `$-3` → `NaN` parsed and printed as `$NaN`; `Infinity` and `1e999999` parsed, then `format_price` raised `InvalidOperation`; `abc` raised `InvalidOperation`; `-5` and `$-3` returned negative values.
  - V6: `python3 -I` probe of `Cart` → `add("gift", Decimal("-100"), 1)` then `total()` → `-100`; a coupon with `percent` 150 raised `ValueError`; a coupon with `percent` `"50"` raised `TypeError`.
  - V7: `find . -path ./.git -prune -o \( -name '.github' -o -name 'requirements*.txt' -o -name 'pyproject.toml' -o -name 'setup.*' -o -name '.gitlab-ci.yml' -o -name '.env*' \) -print` → no output. The repository has no CI configuration, no dependency manifest, and no environment files.
- **Unchecked:**
  - Whether the `pay_live_` key has been pushed or copied elsewhere. This clone has no remote, and the history I searched is local refs only (`git log --all`).
  - The payments service the stub defers to. The key's use and its scope are not visible here.
  - Whether a customer's text reaches `parse_price` or a caller passes prices into `Cart.add`. The calling code is not in this repository.
  - ASVS 5.0 chapters with no surface here: authentication, sessions, access control, cryptography, file handling, web and API, logging. No code in the repository touches them. Chapter V13 (configuration) is covered only by the secret finding. Chapter V2 (validation and business logic) is covered by findings 2 to 4. Chapter V15 (secure coding) has no dependency manifest to scan, so no advisory check was possible.
  - Runtime behaviour under concurrency or load. No runs were made.
- **Suggestions:**
  1. Add a pre-commit or CI secret scan (for example `gitleaks`) so a `pay_live_` or similar key cannot be committed again. This prevents a repeat of finding 1.
  2. Add a line to `CONTRIBUTING.md` that secrets are read from the environment and never committed. This is the project's instruction file, so a future session does not rediscover the rule. The cost is one line.
  3. Add tests for finding 2 and finding 3 (rejects `NaN`, `Infinity`, negative, and non-positive prices). The tests would fail on the current code, which is what makes them useful.
