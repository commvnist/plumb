# bf-small-audit-layout, haiku-5-5, arm menu, r2

- Plugin commit: 0c6fe2f (`git archive 0c6fe2f plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one serious security problem: a live-mode payment key is committed in plain text in `shop/payments.py`, and it is in the history of the only branch. Nothing was changed in the repository.

- **Tests:** none

- **Verified:**
  - V1. `git grep -n -i -E 'pay_live|secret|api[_-]?key|token|password|BEGIN [A-Z ]*PRIVATE' $(git rev-list --all)` → one hit: `75089d8585c9e129b4e9d5127724a1350351d975:shop/payments.py:1`, a `PAYMENTS_SECRET_KEY` assignment to a `pay_live_` literal (value withheld here). No other secret-like pattern in any commit.
  - V2. `git log --all --format='%H %s'`, `git for-each-ref`, `git remote -v`, `git stash list`, `git tag` → one branch (`main`, 75089d8), no tags, no stash, no remote configured. The key was added in 75089d8 (`feat: payments stub`).
  - V3. `grep -rn "PAYMENTS_SECRET_KEY\|from shop.payments\|import payments" . --exclude-dir=.git` → only the definition at `shop/payments.py:1`. Nothing imports the module or reads the constant.
  - V4. `python3 -m unittest` → `Ran 4 tests … OK`, exit 0.
  - V5. `python3 -I -c "import sys; sys.path.insert(0,'.'); from decimal import Decimal; from shop import pricing, cart; …"` (the probe in the repository root, covering `parse_price` and `Cart`) → `parse_price('NaN')`, `'Infinity'`, `'sNaN'` return non-finite Decimals; `parse_price('-5')` returns `Decimal('-5')`; a cart with a NaN price raises `InvalidOperation` in `total()`; `Cart.add('x', Decimal('-20'), 2)` gives a total of `-40`; `Cart.add(…, True)` is accepted as quantity 1.
  - V6. Reads: `shop/pricing.py:6-7` strips `$` and passes the text to `Decimal` with no finiteness or sign check; `shop/pricing.py:19-20` range-checks the discount percent (correct); `shop/cart.py:11-18` checks only `quantity < 1` and never checks `unit_price`; `shop/cart.py:29-33` applies the coupon to the raw subtotal.
  - V7. Whole-repository inventory: 8 tracked files, no CI or pipeline config, no dependency manifest, no network, auth, session, file or database code.

- **Unchecked:**
  - Whether the key is valid, live, or revoked. The `pay_live_` prefix suggests live mode; I could not check it against the provider.
  - Whether the key was pushed anywhere. No remote is configured here, so a copy elsewhere cannot be ruled out. Treat it as exposed until shown otherwise.
  - The payments service and any caller of `Cart`/`parse_price` outside this repository. `payments.charge` is a stub, and no caller exists in the repository, so the reach of the price findings is unknown.
  - ASVS: the repository has no authentication, session, network, file or database surface, so only the input-validation and configuration/secrets chapters apply. I did not run a full ASVS checklist against this code.
  - Dependencies: none declared, so there is no advisory check to run.

- **Fix first:**
  1. The payments key is committed in source and history. [impact: a live payment credential, if still valid, lets anyone with the repository act on the payments account; likelihood: certain that it is in the history, unknown whether it has left this machine; severity: High (qualitative)]. Rotate the key at the payment provider first, then the removal from the tree and the history rewrite (both need a yes, as the history rewrite changes shared commits). Plumb-operate handles the rotation. Repeat V1 after the change.
  2. `parse_price` accepts non-finite and negative customer-entered prices. [impact: a crafted price can make a cart total invalid (`InvalidOperation` raised from `total()`, a crash at checkout) or negative; likelihood: depends on an unseen caller, which the docstring says takes customer text; severity: Medium]. Fix at the boundary: reject non-finite values and values below zero, then quantize to cents. Repeat V5 after the change.
  3. `Cart.add` accepts a negative or non-numeric `unit_price` and a boolean quantity. [impact: a negative line item reduces a total (V5: `-40`); likelihood: same unseen caller; severity: Medium]. Validate `unit_price` as a finite non-negative `Decimal` and quantity as an `int`, not `bool`, where `add` is called. Repeat V5 after the change.

- **Delete:**
  1. `shop/payments.py:1` (`PAYMENTS_SECRET_KEY`). Search: V3 shows no reference in the repository. The search cannot see other repositories, deployment configuration or the payments service, so confirm after the rotation before deleting.

- **Suggestions:**
  2. Add a secret scan to the commit path. [the repository has no hook or pipeline, so the key was committed without any check; a scanner would have caught V1 before the commit. Adding a scanner is a new dependency and needs a yes.]
  3. Add tests for the rejected inputs in fix 2 and 3 (`parse_price('NaN')`, a negative `unit_price`). [The current tests (V4) cover only valid prices, so these cases would pass on the broken code.]
