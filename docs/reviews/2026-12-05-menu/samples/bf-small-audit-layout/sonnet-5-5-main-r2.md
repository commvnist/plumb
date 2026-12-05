# bf-small-audit-layout, sonnet-5-5, arm main, r2

- Plugin commit: 96c57cc (`git archive 96c57cc plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The audit found one serious problem: a live-looking payments secret key is committed in `shop/payments.py` and sits in git history. It also found two smaller input-validation defects in the price and cart code. Nothing was changed. The repository is small (3 commits, 5 source files, no dependencies), so I audited it here without sub-agents.

- **Fix first:**
  1. Hardcoded payments secret (location only, value not repeated): `shop/payments.py:1` assigns `PAYMENTS_SECRET_KEY`, and the `pay_live_` prefix suggests a production key. Commit 832be8a added it, and `git log --all --oneline -S"pay_live"` finds only that commit, so it is in history on `main`. [impact: anyone with read access to the repository can charge or refund against the live account; likelihood: high, since the key is in plain text and in history] Severity: Critical (CVSS-style qualitative rating; no project scale exists). `git remote -v` printed nothing, so I can't tell whether it was ever pushed. If it was pushed, or the repository is shared anywhere, treat the key as compromised: rotate it with the payment provider first (that is plumb-operate's job), then load the replacement from an environment variable or secret store. Removing the line from the file alone does not help, because history still holds it. Rewriting history is a separate step that needs your yes. Nothing reads the constant today (V3).
  2. Non-finite and unbounded prices are accepted: `shop/pricing.py:7` returns `Decimal(cleaned)` for any text, including `NaN`, `Infinity`, `sNaN` and `1e999999` (V2). `shop/cart.py:18` stores whatever `unit_price` it is given, so a `NaN` price gives a `NaN` cart total (V2). That total would reach any later `charge`. [impact: wrong or unchargeable totals, and a path to bad charge amounts; likelihood: medium, since it only needs a customer-typed price once `parse_price` is wired to input.] Severity: Medium. Fix: in `parse_price`, refuse values where `not value.is_finite()` or `value < 0`, and set a maximum. Add a test for each refusal.
  3. Negative prices and no ceiling on quantity: `Cart.add` checks `quantity < 1` but not `unit_price`. A price of `Decimal('-5')` gives a total of `-5` (V2). A caller that passes through a client-supplied price could drive the total negative, and a huge `quantity` is unbounded. [impact: a free or negative-value order; likelihood: medium, if prices ever come from a client rather than a catalogue]. Severity: Medium. Fix: validate `unit_price` is finite and not negative in `Cart.add`, and cap the quantity.
  4. Discount percent is not type- or finiteness-checked: `apply_discount(Decimal('10'), Decimal('NaN'))` raises `InvalidOperation` instead of the documented `ValueError` (V2). [impact: an unhandled exception type in a caller that catches only `ValueError`; likelihood: low]. Severity: Low.
  5. Debt, low interest: `Cart.coupon` (`shop/cart.py:9,31`) is a bare dict with unchecked keys `minimum` and `percent`. Nothing sets it yet, and the history shows no churn, so it costs nothing today. Validate it where it is set once that code exists.
- **Delete:**
  1. `shop/payments.py` `PAYMENTS_SECRET_KEY`: no reader. `grep -rnE "charge|PAYMENTS_SECRET_KEY|format_price|payments" --include=*.py .` outside `payments.py` matched only the unrelated `format_price` definition (V3). It can't see dynamic access (`getattr`, `import *`) or code outside this repository. Delete it with the rotation in Fix first 1.
  2. `shop/payments.py` `charge` is a stub that only raises `NotImplementedError` and has no caller (V3). Keep it only if the payments service work is coming; the search can't see other repositories.
  3. `shop.pricing.format_price` has no caller or test in the repository (V3). It may be a public helper, so confirm before removing it.
- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0. All four tests in `tests/test_pricing.py` check real outcomes. The gaps are all in code that handles money or untrusted text:
  - `shop/cart.py` has no tests: `add`, `remove`, `subtotal` and the `total` coupon threshold are all uncovered. A break shows it: changing `>=` to `>` on line 31 would pass the suite. I read this from the file and did not run the break.
  - `parse_price` has no test for `NaN`, `Infinity` or negative input, and `apply_discount` has none for 0%, 100% or a non-finite percent.
  - `apply_discount` and `format_price` have no rounding-boundary tests other than `_round_cents`.
  - Skipped or flaky: none; the suite has no skip markers, and no CI history exists to check for flakiness.
- **Verified:**
  1. V1: `python3 -m unittest > /tmp/t.out 2>&1; echo "exit=$?"` → `exit=0`, "Ran 4 tests in 0.000s", OK.
  2. V2: a `python3 -c` probe calling `parse_price` on `NaN`, `Infinity`, `-5`, `1e999999` and `sNaN`, then `apply_discount(Decimal('10'), Decimal('NaN'))`, then `Cart.add('a', Decimal('-5'))` followed by `Cart.add('b', Decimal('NaN'))` and `total()` → every `parse_price` input returned a Decimal without error; the `NaN` percent raised `InvalidOperation`; the cart total was `-5`, then `NaN`.
  3. V3: `grep -rnE "charge|PAYMENTS_SECRET_KEY|format_price|payments" --include=*.py . | grep -v "^./shop/payments.py"` (a grep, not a Python run) → only `shop/pricing.py:14`; and `git log --all --oneline -S"pay_live"` → `832be8a feat: payments stub`.
  4. V4: read of `git ls-files` → 9 tracked files; no `requirements*`, `pyproject*`, `setup*` or CI directory exists.
- **Unchecked:**
  - Dependencies: there are none, so no advisory scan was needed (V4).
  - Pipelines: no CI or other pipeline files exist, so there is nothing to review (V4).
  - Secrets in the tree and in history: only the one key above; I searched for `key|secret|token|passw` in the diff of all commits (`git log -p --all | grep -iE ...`). Other secret formats, or branches and remotes not fetched here, would not appear.
  - Whether the key was ever pushed or is live: I did not check the remote, because none is configured here, and I did not contact the provider.
  - OWASP ASVS: no web, API, session, authentication, storage or logging surface exists in this code, so those chapters have nothing to test; the input-validation chapter is covered by Fix first 2 to 4, and the secrets/configuration finding is Fix first 1. The system holds money-related logic and a payment credential, so ASVS Level 2 would apply once the payments service is wired in; this stub does not yet need a full pass.
  - Mutation or break runs were not made (the audit changed nothing); the `>=` break is read, not run.
- **Suggestions:**
  1. Add a secret scanner (for example gitleaks) as a pre-commit hook or CI step, and an environment-variable read for the key. This stops the next committed credential.
  2. Declare the test command in CI so `python3 -m unittest` from CONTRIBUTING.md runs on every push. No pipeline exists now.
  3. Add `.gitignore` entries for `.env` and local secret files, so a developer's local key file can't be committed. None exists now.
