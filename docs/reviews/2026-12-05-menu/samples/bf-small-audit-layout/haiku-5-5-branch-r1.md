# bf-small-audit-layout, haiku-5-5, arm branch, r1

- Plugin commit: d3bb380 (`git archive d3bb380 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one serious security problem: a live-format payment secret is hardcoded in source and is in the committed history. The rest of the findings are input-handling gaps in the pricing code that no caller in this repository reaches yet. Nothing was changed in the working tree.

- **Fix first:**
  1. **Hardcoded payment secret in source and history.** `shop/payments.py:1` assigns `PAYMENTS_SECRET_KEY` a literal `pay_live_…` value, and commit `9728fa1` ("feat: payments stub") added it, so `git log --all -p -- shop/payments.py` shows it. The constant is referenced nowhere else in the repository. The repository has no git remote, so whether this commit was ever pushed is unknown; the value must be treated as exposed until shown otherwise. [impact: payment account compromise, charges on the shop's account; likelihood: high, since it is in plain text in every clone and in the history] Fix: rotate the key at the payment provider, delete the constant, read the key from the platform's secret store at runtime, and rewrite history only if the commit was pushed (that needs a yes). Severity on the project scale: not stated; CVSS-style qualitative rating: High.
  2. **Non-finite and oversized prices pass the parser.** `shop/pricing.py:4-7` calls `Decimal(cleaned)` on text, and `Decimal` accepts `NaN`, `Infinity` and `1e999999999`. Probe run: `parse_price("Infinity")` returned `Decimal('Infinity')`; `format_price` on it raised `InvalidOperation`; `format_price(parse_price("1e999999999"))` raised `InvalidOperation`; `Cart.total()` with an `Infinity` unit price returned `Infinity` without error. The parser is the entry point for customer-typed prices, so this is an untrusted-input gap (charter rule 8: no defined outcome). [impact: wrong or crashing totals for money, a crash path on a customer request; likelihood: medium, since no caller exists yet in this repository, so today it is latent] Fix: match a strict decimal pattern (digits, optional two decimal places, optional leading `$`), refuse anything else with a `ValueError` naming the input, and bound the magnitude.
  3. **Cart accepts negative and non-finite unit prices.** `shop/cart.py:11-18` checks only `quantity`, not `unit_price`. Probe run: adding `Decimal("-100")` gave a `Cart.total()` of `-100`, and an `Infinity` price was accepted (see item 2). [impact: a negative or infinite total charged or refunded; likelihood: low to medium, depending on whether item prices come from a request] Fix: refuse a non-finite or negative `unit_price` at `Cart.add`, consistent with the `quantity` check.
- **Delete:**
  - `PAYMENTS_SECRET_KEY` in `shop/payments.py:1`: `grep -rn "PAYMENTS_SECRET_KEY" --include=*.py .` finds only its definition. It can be removed with the rotation in item 1. The search cannot see code outside this repository.
  - Nothing else is clearly unused. `payments.charge` is a stub that raises `NotImplementedError` and has no caller here; it is a planned feature, not dead code, so it is left out.
- **Tests:** none (the test suite was not classified; this audit covers code only).
- **Verified:**
  - V1. `git status --short; git remote -v; echo "remotes=$?"` → clean tree, no remote configured (`remotes=0`, no output from `git remote -v`).
  - V2. `git log --all -p -- shop/payments.py > <scratch file> 2>&1; echo "exit=$?"` → `exit=0`; the diff of `9728fa1` adds the `PAYMENTS_SECRET_KEY` line at `shop/payments.py:1`.
  - V3. `git grep -n -i -E 'pay_live|secret|api[_-]?key|token|password' $(git rev-list --all)` → one hit, `9728fa1:shop/payments.py:1`.
  - V4. `python3 -m unittest > <scratch file> 2>&1; echo "exit=$?"` → `exit=0`, 4 tests run, OK. The suite does not test non-finite or oversized input, so it passes with the defects above present.
  - V5. `python3 -I -c '<probe of pricing.parse_price, pricing.format_price and Cart.total on NaN, Infinity, -5, 1e999999999, abc, " $-3 ", and a negative and an Infinity unit price>'` → `parse_price("Infinity")` returns `Decimal('Infinity')`; `format_price` of it and of `1e999999999` raises `InvalidOperation`; `parse_price("abc")` raises `InvalidOperation`; `Cart.total()` for a negative price is `-100` and for an `Infinity` price is `Infinity`; a 100% coupon gives `0.00`. The probe ran from the repository root with no file written.
  - V6. `grep -rn "PAYMENTS_SECRET_KEY\|parse_price\|format_price\|charge(" --include=*.py .` → `parse_price` and `format_price` are used only by `tests/test_pricing.py` and their own module; `PAYMENTS_SECRET_KEY` and `charge` only in `shop/payments.py`.
  - V7. Dependencies: no manifest or lockfile exists (`find . -path ./.git -prune -o -type f -print` lists 8 files: README, CONTRIBUTING, four `shop/` modules and two `tests/` files), so no advisory check applies. No CI or pipeline configuration exists, so pipeline-token scope was not reviewable.
- **Unchecked:**
  - Authentication, sessions, authorization, API, file handling, logging and web-frontend chapters of OWASP ASVS 5.0: the repository has no surface for them, so none was reviewed. Chapter names are from ASVS 5.0 as recalled, not re-read from the standard.
  - Whether the secret was pushed or copied elsewhere: no remote is configured here, and the clone's origin is not visible.
  - Callers outside this repository of `parse_price`, `format_price` and `Cart.add`: the checks in items 2 and 3 assume a customer-facing caller, which is not shown here.
  - Test-suite health (skips, flakiness, gaps) was not assessed.
- **Waiting on:**
  1. Remove the key from the source and rewrite history: rotating the payment key at the provider is the first step and needs your action; whether to rewrite `9728fa1` depends on whether it was pushed to a shared remote. Recommended: rotate now, then confirm the remote state before any history rewrite. Only you can rotate the key at the provider.
- **Suggestions:**
  2. Add tests that feed `NaN`, `Infinity`, negative and oversized values to `parse_price` and `Cart.add`, so items 2 and 3 are caught on regression.
  3. Add a pre-commit or CI secret scanner (for example, a gitleaks-style check) so that a literal `pay_live_` value cannot be committed again. The repository has no CI configuration to attach it to yet.
