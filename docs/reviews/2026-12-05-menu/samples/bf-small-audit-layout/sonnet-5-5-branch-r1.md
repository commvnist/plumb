# bf-small-audit-layout, sonnet-5-5, arm branch, r1

- Plugin commit: d3bb380 (`git archive d3bb380 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one serious security problem: a live-looking payment secret key is committed in `shop/payments.py`. The rest is input validation gaps in pricing and cart code that are not exploitable yet, because nothing in the repository receives outside input. I audited it in one session without splitting it into areas, since it is 9 files and 89 lines. Nothing was changed.

- **Fix first:**
  1. F1. Payment secret key committed in source and history [impact: anyone with read access to the repository or any clone can charge or refund against the live payments account; likelihood: certain, the key is in the tree and in commit 9728fa1] (ASVS 5.0 V13 secret management; severity High, with Critical if the key is confirmed live, as its `pay_live_` prefix suggests)
     - Location: `shop/payments.py:1` assigns `PAYMENTS_SECRET_KEY` to a string literal (value deliberately not repeated here). The literal is also in history: commit 9728fa1 is the only commit that adds it (V1, V2).
     - Treat the key as compromised, since it was committed. Revoke and rotate it in the payments provider first. That is a live-system step, so it is waiting on your yes (plumb-operate). Then load the new key from the environment or a secret store.
     - Removing the line from the tree does not remove it from history. Rewriting history is a separate decision, and it only matters after rotation. No remote is configured here, so I cannot tell whether the commit was ever pushed (V2).
  2. F2. `parse_price` accepts non-finite and negative values, and the cart takes any price [impact: once prices come from customers, a price such as `NaN`, `Infinity` or `-5` gives a negative or NaN total, so an order is undercharged or the code crashes; likelihood: only after this code is exposed to customer input, which nothing in this repository does yet] (Low today, Medium to High once `parse_price` is wired to user input; no project severity scale exists, so CVSS-style wording)
     - `shop/pricing.py:7` returns `Decimal(cleaned)` unchecked. Probe results (V3):
       - `NaN`, `Infinity`, `sNaN`, `-5` and `1e999999` all parse.
       - A cart holding a `-5` item totals `-5`.
       - A cart holding a `NaN` item totals `NaN`.
     - `Cart.add` (`shop/cart.py:11`) checks only `quantity < 1`. It does not check the price, and a non-integer quantity raises `TypeError`.
     - Fix: in `parse_price`, refuse non-finite values and values below zero, and raise `ValueError`. In `Cart.add`, require a finite `Decimal` price that is not negative. Each needs a test, such as `parse_price("NaN")` raising.
  3. F3. `apply_discount` rejects out-of-range percents but not NaN [impact: a malformed coupon raises `InvalidOperation` at checkout instead of a clean refusal; likelihood: low] (Low)
     - `shop/pricing.py:19` is the range check. `apply_discount(Decimal("10"), Decimal("NaN"))` raises `InvalidOperation`, not `ValueError` (V3).
     - `shop/cart.py:31` takes the coupon `percent` and `minimum` from an unvalidated dict. A NaN `minimum` raises on comparison.
     - Fix: validate coupons where they are set.
  - 0 more on request.
- **Delete:** none found. No dead code turned up in a read of all 5 source files.
- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0
  - The gaps are the cases above: untested non-finite and negative prices, and untested cart behaviour. `tests/test_pricing.py` covers `parse_price`, rounding and the percent range check. Nothing tests `Cart` or `format_price`.
  - No skipped or expected-failure tests exist (V4). There is no CI history to read.
- **Verified:**
  - V1. `git grep -nEi 'secret|key|token|password|eval|exec|pickle|subprocess' $(git rev-list --all) -- .` → the only hit in all 3 commits is `shop/payments.py:1`, in commit 9728fa1. There is no use of `eval`, `exec`, `pickle` or `subprocess`. This search cannot see secrets in other encodings, and it matches only those words (the key literal is caught because its variable name contains `SECRET_KEY`).
  - V2. `git log --stat --format='%h %s'` and `git remote -v` → 3 commits; the key was added in 9728fa1; no remote is configured.
  - V3. `python3 -I /tmp/probe.py` (a script of the probes above, written outside the repository) → exit 0, with the results quoted in F2 and F3.
  - V4. `python3 -m unittest > /tmp/u.out 2>&1; echo "exit=$?"` → exit=0, `Ran 4 tests ... OK`. The tests passed before and after; the project's check is `python3 -m unittest` (CONTRIBUTING.md:3).
  - V5. `ls .github` → no such directory. There are no pipelines, so there is nothing to audit for token scope or floating references.
  - V6. A read of `shop/cart.py`, `shop/pricing.py` and `shop/payments.py` → no network, file, shell, SQL, template or deserialisation surface.
- **Unchecked:**
  - Dependencies: none are declared (no requirements, `pyproject.toml` or lockfile), so there was no advisory lookup.
  - Whether the key is live, and whether the commit was ever pushed or shared. Only the payments provider and the hosting service can answer this.
  - ASVS chapters with no surface in this code: authentication, session management, access control, file handling, API and web frontend, logging. There is no code for them, and the payments service is not in this repository.
  - `Cart.charge` flow: `charge` is a stub that raises `NotImplementedError`, so amount handling at the payment boundary is unreviewed. Convert to cents from `Decimal` with care when it is wired up.
- **Suggestions:**
  1. Rotate the payment key now and move it to the environment (F1). Waiting on your yes for the rotation and for any history rewrite.
  2. Add a secret-scanning pre-commit hook or CI step (for example gitleaks) so a key cannot be committed again. This repository has no CI, so it would need a pipeline or a local hook.
  3. Add the validation and tests from F2 and F3 before `parse_price` is connected to a form or API.
