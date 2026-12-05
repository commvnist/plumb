# bf-small-audit-layout, haiku-5-5, arm menu3, r1

- Plugin commit: df50328 (`git archive df50328 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The audit found one serious exposure and two input defects in this small Python pricing library. The four existing tests pass, and the repository has no network, login, file or crypto surface. Stopped short: whether the committed key was ever pushed cannot be read here, because this clone has no remote.

- **Tests:** none (code mode)
- **Verified:**
  - V1. `git grep -n -I -E 'pay_|sk_live|secret|api[_-]?key|password|token' $(git rev-list --all) > /tmp/samp/work4/grep_hist.txt 2>&1; echo "exit=$?"` → exit=0; one hit, `a67a6b60e588a10cc5f3617e167fcb9b1cd70a22:shop/payments.py:1`, a hard-coded `PAYMENTS_SECRET_KEY` with a `pay_live_` prefix (value withheld). No other hit in the three commits.
  - V2. `git log --all --format='%h %s' -S 'pay_live'` → exit=0; one commit, `a67a6b6 feat: payments stub`, which is HEAD. `git status --short` is clean, so the working tree and HEAD both hold it.
  - V3. `grep -rn "PAYMENTS_SECRET_KEY" --include=*.py .` → exit=0; only `shop/payments.py:1`. Nothing imports or reads the constant.
  - V4. `git remote > /tmp/samp/work4/remotes.txt 2>&1; echo "exit=$?"` → exit=0; zero remotes.
  - V5. `find . -path ./.git -prune -o -type f -print` → exit=0; 8 files: README.md, CONTRIBUTING.md, shop/{__init__,cart,payments,pricing}.py, tests/{__init__,test_pricing}.py. No requirements or pyproject file, no CI config, no hidden config.
  - V6. `grep -rn -E "eval\(|exec\(|pickle|yaml\.load|subprocess|os\.system|shell=True|requests|urllib|open\(" --include=*.py .` → exit=1; no matches.
  - V7. `python3 -B /tmp/samp/work4/probe_pricing.py > /tmp/samp/work4/probe_out.txt 2>&1; echo "exit=$?"` → exit=0. The probe calls `pricing.parse_price` and `Cart` on the current code. Results: `'NaN'` parses and `format_price` returns `$NaN`; `'Infinity'`, `'-Infinity'`, `'sNaN'` and `'1e999999999'` parse, and `format_price` raises `InvalidOperation`; `'-5'` gives `$-5.00`; `'1_000'` gives `1000`; a cart with `add('gift', -100, 1)` and `add('book', 20, 3)` totals `-40`; a cart with `add('x', 1e30, 1)` totals `1.000…E+30` with no check.
  - V8. `python3 -B -m unittest > /tmp/samp/work4/ut.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 4 tests … OK". No test covers `Cart`, non-finite input, or negative prices.
- **Unchecked:** whether the key was ever pushed to any host, and whether it is live or valid. Neither was tested; a call with the key would be a live action, so it was not made. ASVS 5.0 chapter mapping was done from memory, since I did not fetch the standard (inferred). Surfaces with none in this tree: web, auth, session, file, crypto, network. Dependencies: none declared, stdlib only, so no advisory applies from the file list. Pipelines: no CI config in the tree, and no hosted CI was read. Debt ranking and test classification are outside this code-mode audit. Callers of `parse_price` and `Cart.add` outside this repo are unknown, so reachability of findings 2 and 3 rests on the docstring and on there being no caller here.
- **Fix first:**
  1. Committed payment key in source. [impact: payment-account compromise and charges through the shop's processor; likelihood: high, since anyone with read access to the repository or any clone holds it; CVSS qualitative: High] Evidence V1, V2, V3. Treat the key as compromised until the host's history shows it was never pushed; rotate it at the provider (plumb-operate, needs a yes), read it from the environment or a secret store, and remove the constant. Removing it from history needs a separate yes.
  2. `parse_price` accepts non-finite, negative and oversized values from customer text. [impact: wrong or negative amounts shown and charged, and a crash when formatted; likelihood: high for any customer-entered price, since the docstring at `shop/pricing.py:5` says it parses customer input; CVSS qualitative: Medium] Evidence V7. Reject non-finite and negative values and bound the exponent, raising `ValueError`.
  3. `Cart.add` accepts any `unit_price`, including negative values. [impact: totals go negative (verified `-40`), so a basket can credit the customer; likelihood: medium, since no caller in this repo shows where prices come from; CVSS qualitative: Medium] Evidence V7. Reject non-finite or negative `unit_price` at `shop/cart.py:11`.
  4. No test covers the input checks, so the suite passes with findings 2 and 3 present. [impact: those defects ship unnoticed; likelihood: high] Evidence V8. Add tests for `parse_price` rejecting `NaN`, `Infinity` and negatives, and for `Cart.add` rejecting a negative price; each must fail on the current code before the fix.
- **Delete:**
  5. `PAYMENTS_SECRET_KEY` at `shop/payments.py:1`. Search: V3 shows no reference besides its definition. The search cannot see configuration or deploy scripts outside this repository that read the name from this file; none is in the repository. Deleting it removes the key from the tree, not from history.
- **Suggestions:**
  6. Secret scanning before commit. A pre-commit or CI secret scanner would have flagged `a67a6b6` before it landed and blocks a repeat. Offered text for `CONTRIBUTING.md`: "Never commit credentials. Read them from the environment or a secret store."
