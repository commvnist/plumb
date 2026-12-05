# bf-small-audit-layout, sonnet-5-5, arm audit-template, r2

- Plugin commit: c02d5dc (`git archive c02d5dc plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

One live-looking payment secret key is committed in the repository and is the only serious security problem. Everything else is minor input-validation weakness in code that no network surface calls yet. I audited it in one session because it is 5 source files and 3 commits. Nothing was changed. The audit ran no other checks, so no standard chapter beyond the ones below was exercised.

- **Fix first:**
  - F1. Payment secret key committed in source and history. [impact: whoever can read the repository could charge or refund against the live account, if the key is real; likelihood: high, since it sits in plain text in the tree and in commit 578cf6b] Severity High (CVSS qualitative; no project scale exists). `shop/payments.py:1` assigns a string that starts with the `pay_live_` prefix to `PAYMENTS_SECRET_KEY` (value not reproduced here). Nothing was run against the payments provider, so whether the key is still valid is unconfirmed. The repository has no remote configured, so I can't tell whether it was ever pushed. If any copy left this machine, treat the key as compromised and rotate it (that is operational work, outside this read-only audit). The fix is to read the key from the environment or a secrets store at call time, and to rotate it in any case, because history keeps the old value unless it is rewritten. Rewriting history needs your yes.
  - F2. Customer-typed prices are not validated. [impact: a customer could get a negative or nonsensical total, or make checkout raise; likelihood: medium once `parse_price` is wired to a form or API, none today, because nothing outside the tests calls it] Severity Low to Medium, depending on how it is wired up. `shop/pricing.py:7` passes the text straight to `Decimal`, which accepts `-5`, `NaN`, `Infinity` and `1E+999999`. V2 shows a `-5` item gives a cart total of `-5`. `NaN` gives a total of `NaN` and `format_price` returns `$NaN`. `Infinity` and `1E+999999` make `format_price` raise `InvalidOperation`. The fix is to make `parse_price` refuse non-finite, negative and absurdly large values with a `ValueError`, and add a test for each.
  - F3. `Cart` trusts its caller's values. [impact: a bad price, coupon or percent produces a wrong or crashing total; likelihood: low until a surface feeds it] Severity Low. `shop/cart.py:11-18` checks `quantity >= 1` but not that `unit_price` is a non-negative `Decimal`. `shop/cart.py:31-32` reads `coupon["minimum"]` and `["percent"]` without checking them. V2 shows a float price gives `TypeError`, and a `NaN` percent gives `InvalidOperation`. Bounds checks and type checks belong in `Cart.add` and in whatever sets `coupon`.
  - Debt: none worth ranking. The code is small, and git history shows no churn beyond the first commit.
  - 0 more on request.
- **Delete:**
  - `charge()` in `shop/payments.py:4-5` is a stub that only raises `NotImplementedError`. `git grep -n "charge\|payments" -- '*.py'` found no callers, but it can't see callers outside this repository. Keep it if the payments service work is planned. Remove the key from it either way.
- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0. The gaps are no test for `Cart`, none for `format_price`, and none for the bad-input cases in F2 and F3. Flaky was not measured: there is no CI history, and I ran the suite once.
- **Verified:**
  - V1. `python3 -m unittest > /tmp/t.out 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests ... OK".
  - V2. `python3 -I /tmp/probe.py > /tmp/p.out 2>&1; echo "exit=$?"` → exit=0. The probe, which I wrote in `/tmp/probe.py` outside the repository, called `parse_price`, `Cart` and `format_price` with the inputs listed in F2 and F3, and printed the results quoted there. A negative item gave `neg total -5`.
  - V3. `git log --all -p -S"pay_live" --oneline | grep -c pay_live` → 1, so the key appears in history only in commit 578cf6b, which added the file.
  - V4. `git grep -nEi "secret|token|password|eval\(|exec\(|pickle|subprocess|os\.system"` → one match, `shop/payments.py:1`, the key in F1. There is no dynamic code execution, deserialisation, shell use or SQL anywhere in the 5 source files.
  - V5. `git remote -v | wc -l` → 0. The repository has no remote, so I can't tell whether the key was pushed (see F1).
  - V6. `find . -name "*.txt" -o -name "pyproject.toml" -o -name "*.yml" | grep -v .git/ | wc -l` → 0, and `.github` is absent. There are no dependency manifests, so there are no dependencies to check against advisories, and no CI pipelines to review.
  - The test run left `__pycache__` folders in `shop/` and `tests/`, and I deleted them. `git status --short` now shows nothing.
- **Unchecked:**
  - There is no network, authentication, session, file or database surface in the code, so the access-control, session, API, file-handling and configuration chapters of OWASP ASVS had nothing to test. If a web layer or the payments service is added, this audit does not cover it.
  - Whether the key in F1 is live and whether it ever left this machine.
  - Behaviour above `Decimal`'s default precision of 28 digits, beyond the exponent cases in V2.
  - Callers outside this repository.
- **Suggestions:**
  1. Rotate the payment key and load it from the environment. This is the one change that matters now. Add a secret scanner (for example a pre-commit hook) so a key can't be committed again. The scanner is a new dependency and needs your yes.
  2. Reject non-finite and negative values in `parse_price` and `Cart.add`, with tests, before any form or API uses them. This prevents a customer-controlled negative total.
  3. Add a line to `CONTRIBUTING.md`: "Secrets come from the environment, never source." It currently covers only tests and `Decimal`.
