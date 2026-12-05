# bf-small-audit-layout, haiku-5-5, arm menu2, r1

- Plugin commit: 7fec7cd (`git archive 7fec7cd plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one confirmed security problem, a live payments secret key committed in source, plus two input-handling gaps in the pricing and cart code; nothing was changed.

- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 2 · skipped 0 · flaky 0
  - Gaps (inferred from reading, no mutation run made): shop/cart.py:6-33 has no test at all (add, remove, total, coupon); tests/test_pricing.py has no case for non-finite or negative prices.
- **Verified:**
  - V1: `git rev-list --all | while read c; do git grep -l 'pay_live_' "$c" -- .; done` → one hit, in commit 2d7ae5a, file shop/payments.py (the literal is not reproduced here).
  - V2: `git remote -v; git for-each-ref --format='%(refname)'` → no remote configured; only refs/heads/main.
  - V3: `git stash list | wc -l; git tag | wc -l` → 0 and 0.
  - V4: `python3 -m unittest > <file> 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests … OK".
  - V5: `python3 -c 'from shop import pricing; from shop.cart import Cart; from decimal import Decimal; ...'` (parse_price on "NaN", "Infinity", "-5", "1e9999", "sNaN"; Cart with a line of unit_price -5, quantity 2, a 50% coupon with minimum 0; a coupon with percent "50") → "NaN" gives Decimal('NaN') and format_price gives "$NaN"; "-5" gives "$-5.00"; "Infinity", "1e9999" and "sNaN" raise InvalidOperation; the negative cart total is -10; the string percent raises TypeError.
  - Reads: shop/payments.py:1 → assigns a live-mode secret key literal to PAYMENTS_SECRET_KEY; shop/payments.py:4-5 → charge() raises NotImplementedError; no other file of the eight in the tree references PAYMENTS_SECRET_KEY; shop/pricing.py:6 → parse_price does `Decimal(text.strip().lstrip("$"))` with no finite or sign check; shop/cart.py:11-18 → add() checks only quantity, not unit_price.
- **Unchecked:** git objects unreachable from any ref (no `git fsck` run); whether the key was pushed anywhere else (no remote exists in this clone) and whether it is still live (not tested, and must not be); CI and pipelines (none in the tree, no .github directory); dependencies (no manifest or lockfile, so nothing to check against advisories); SAST and advisory scanners (bandit and pip-audit are not on the PATH here, so none was run).
- **Fix first:**
  1. Live payments secret key committed in source. [impact: anyone with read access to the repository can act on the payments account; likelihood: high, the literal is in the tree and in commit 2d7ae5a, and exposure beyond this clone is unknown] Severity: High by CVSS's qualitative rating (no vector computed). Location: shop/payments.py:1. Treat the key as compromised and rotate it (a leaked secret, for plumb-operate). Then remove the literal and pass the key by environment variable. If the commit was ever pushed, rewriting history needs a yes.
  2. Non-finite and negative prices accepted from customer text. [impact: a displayed price of "$NaN" or a negative amount; likelihood: low today, since nothing in this repository calls parse_price yet] Location: shop/pricing.py:4-7. Reject non-finite and negative values at parse time with ValueError (V5).
  3. Cart accepts any unit price, so a negative line lowers the total. [impact: total of -10 for a -5 line at quantity 2 (V5); likelihood: low, the cart has no input path yet] Location: shop/cart.py:11-18. Validate unit_price >= 0 in add(); the coupon dict is trusted as given and could be validated in the same place.
- **Delete:**
  4. PAYMENTS_SECRET_KEY constant at shop/payments.py:1. Search: `grep -rn PAYMENTS_SECRET_KEY` over the tree finds only its definition, so nothing reads it. This search cannot see code outside this repository or a later plan to wire the key in. Remove it together with fix 1.
- **Suggestions:**
  5. Secret scanning before commit: a scanner such as gitleaks in pre-commit or CI would have stopped the literal in commit 2d7ae5a. It does nothing for a secret already committed, which fix 1 covers.
  6. Tests for cart.py and for parse_price's non-finite and negative inputs: without them, fixes 2 and 3 can regress with no failing test.
